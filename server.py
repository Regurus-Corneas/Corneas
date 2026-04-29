# server.py
# Secure-Focus — Flask Backend

from flask import Flask, Response, render_template, jsonify, request
from utils.detector import SecureFocusDetector, WHITELIST
import cv2
import threading
import time

app = Flask(__name__)

# ── Global State ──
detector     = SecureFocusDetector(model_path="yolov8x.pt", confidence=0.40)
camera       = None
is_running   = False
current_detections = []
session_stats = {"total": 0, "unknown": 0}
settings     = {"confidence": 0.40, "show_unknown": True}
lock         = threading.Lock()


def get_camera():
    global camera
    if camera is None or not camera.isOpened():
        camera = cv2.VideoCapture(0)
    return camera


def release_camera():
    global camera
    if camera is not None:
        camera.release()
        camera = None


def generate_frames():
    global is_running, current_detections, session_stats
    cam = get_camera()

    if not cam.isOpened():
        return

    frame_count = 0
    while is_running:
        ret, frame = cam.read()
        if not ret:
            time.sleep(0.05)
            continue

        detector.set_confidence(settings["confidence"])
        annotated, detections = detector.process_frame(
            frame, show_unknown=settings["show_unknown"]
        )

        frame_count += 1
        if frame_count % 10 == 0:
            with lock:
                session_stats["total"]   += len(detections)
                session_stats["unknown"] += sum(1 for d in detections if d["unknown"])

        with lock:
            current_detections = detections

        _, buffer = cv2.imencode('.jpg', annotated, [cv2.IMWRITE_JPEG_QUALITY, 80])
        frame_bytes = buffer.tobytes()

        yield (
            b'--frame\r\n'
            b'Content-Type: image/jpeg\r\n\r\n' + frame_bytes + b'\r\n'
        )

    release_camera()


# ── Routes ──

@app.route('/')
def index():
    return render_template('index.html', whitelist=WHITELIST)


@app.route('/video_feed')
def video_feed():
    return Response(
        generate_frames(),
        mimetype='multipart/x-mixed-replace; boundary=frame'
    )


@app.route('/start', methods=['POST'])
def start():
    global is_running, session_stats
    if not is_running:
        is_running = True
        session_stats = {"total": 0, "unknown": 0}
        thread = threading.Thread(target=lambda: list(generate_frames()), daemon=True)
    return jsonify({"status": "started"})


@app.route('/stop', methods=['POST'])
def stop():
    global is_running
    is_running = False
    time.sleep(0.3)
    release_camera()
    return jsonify({"status": "stopped"})


@app.route('/stats')
def stats():
    with lock:
        return jsonify({
            "total":      session_stats["total"],
            "unknown":    session_stats["unknown"],
            "confidence": int(settings["confidence"] * 100),
            "running":    is_running,
            "detections": [
                {"label": d["label"], "confidence": d["confidence"], "unknown": d["unknown"]}
                for d in current_detections[:10]
            ]
        })


@app.route('/settings', methods=['POST'])
def update_settings():
    data = request.get_json()
    if "confidence" in data:
        settings["confidence"] = float(data["confidence"])
        detector.set_confidence(settings["confidence"])
    if "show_unknown" in data:
        settings["show_unknown"] = bool(data["show_unknown"])
    return jsonify({"status": "ok"})


if __name__ == '__main__':
    app.run(debug=False, threaded=True, host='0.0.0.0', port=5000)