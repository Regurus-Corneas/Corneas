# 🔒 Corneas — Real-Time Object Detection System

A professional real-time object detection system built with YOLOv8x and Flask. Secure-Focus uses a Zero-Trust Whitelist Architecture to monitor environments for specific objects, flagging anything unrecognised as an "Unknown Object" rather than silently ignoring it.

Built as a university AI project — designed to look and function like a real enterprise surveillance tool.

---

## Live Demo
> Clone the repo, install requirements, and run locally. See setup below.

---

## Features
- Real-time object detection via webcam
- 9-object whitelist (university classroom focused)
- Zero-Trust filtering — unrecognised objects flagged as Unknown
- Clean professional web dashboard (Flask + HTML/CSS/JS)
- Adjustable confidence threshold slider
- Toggle unknown object visibility
- Live detection list with confidence scores
- Session analytics (total detections, unknown count)

---

## Detected Objects (Whitelist)
| Object | COCO Class |
|---|---|
| Person | person |
| Cell Phone | cell phone |
| Laptop | laptop |
| Chair | chair |
| Bottle | bottle |
| Backpack | backpack |
| Book | book |
| Handbag | handbag |
| Scissors | scissors |

---

## System Requirements

**Minimum** (will run, reduced performance):
- CPU: Intel i7 8th Gen / AMD Ryzen 5 5600
- RAM: 8GB
- GPU: NVIDIA GTX 1660 6GB VRAM
- Storage: 2GB free
- Python: 3.8+
- OS: Windows 10/11 or Ubuntu 20.04+

**Recommended** (smooth 24+ FPS):
- CPU: Intel i7 10th Gen or higher / AMD Ryzen 7 5800X
- RAM: 16GB
- GPU: NVIDIA RTX 2060 or higher (6GB+ VRAM)
- Storage: 2GB free
- Python: 3.8+
- OS: Windows 10/11 or Ubuntu 20.04+
- CUDA: 11.8 or higher

**Optimal** (60+ FPS):
- CPU: Intel i9 / AMD Ryzen 9
- RAM: 32GB
- GPU: NVIDIA RTX 3080 or higher (10GB+ VRAM)
- CUDA: 12.0 or higher

> NOTE: An NVIDIA GPU with CUDA is strongly recommended. Running on CPU only will result in significantly reduced performance.

---

## Installation & Setup

### 1. Clone the repository
```bash
git clone https://github.com/YOUR_USERNAME/secure-focus.git
cd secure-focus
```

### 2. Create and activate virtual environment
**Windows:**
```bash
python -m venv venv
venv\Scripts\activate
```
**Linux/Mac:**
```bash
python -m venv venv
source venv/bin/activate
```

### 3. Install dependencies
```bash
pip install -r requirements.txt
```

### 4. Run the application
```bash
python server.py
```

### 5. Open in browser
> The YOLOv8x model (~130MB) will auto-download on first run. Make sure you have a stable internet connection.

---

## Project Structure
secure-focus/
├── utils/
│   └── detector.py       # Core detection engine + whitelist filter
├── templates/
│   └── index.html        # Web dashboard
├── static/
│   ├── css/style.css     # Styling
│   └── js/main.js        # Frontend logic
├── server.py             # Flask backend
├── requirements.txt      # Python dependencies
└── README.md

--

---

## Tech Stack
- YOLOv8x — state of the art object detection
- Flask — Python web framework
- OpenCV — webcam capture and frame processing
- HTML / CSS / JS — frontend dashboard

---

## Architecture
The system uses a Zero-Trust Whitelist Filter. Every object detected by the neural network is checked against the whitelist. Objects on the list are labelled and tracked. Objects not on the list are never silently ignored — they are flagged as Unknown Object in red. This mirrors enterprise security principles where unverified entities are always surfaced.

---

## Adding New Objects
Open `utils/detector.py` and add the COCO class name to the WHITELIST list and a colour to WHITELIST_COLORS. That is the only change required.

---

## Author
Built by Yousaf Salar — University AI Project 2026