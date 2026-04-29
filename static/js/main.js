// Secure-Focus Frontend JavaScript
class SecureFocusUI {
    constructor() {
        this.isRunning = false;
        this.pollInterval = null;
        this.currentSettings = {
            confidence: 0.4,
            show_unknown: true
        };
        
        this.initializeElements();
        this.bindEvents();
        this.updateUI();
    }

    initializeElements() {
        // Status elements
        this.statusDot = document.getElementById('status-dot');
        this.statusText = document.getElementById('status-text');
        
        // Video elements
        this.videoFeed = document.getElementById('video-feed');
        this.videoPlaceholder = document.getElementById('video-placeholder');
        this.videoContainer = document.getElementById('video-container');
        this.fullscreenBtn = document.getElementById('fullscreen-btn');
        
        // Control elements
        this.startBtn = document.getElementById('start-btn');
        this.stopBtn = document.getElementById('stop-btn');
        this.confidenceSlider = document.getElementById('confidence-slider');
        this.confidenceValue = document.getElementById('confidence-value');
        this.confidenceDisplay = document.getElementById('confidence-display');
        this.showUnknownToggle = document.getElementById('show-unknown');
        
        // Analytics elements
        this.totalCount = document.getElementById('total-count');
        this.unknownCount = document.getElementById('unknown-count');
        
        // Detections list
        this.detectionsList = document.getElementById('detections-list');
    }

    bindEvents() {
        // Button events
        if (this.startBtn) this.startBtn.addEventListener('click', () => this.startDetection());
        if (this.stopBtn) this.stopBtn.addEventListener('click', () => this.stopDetection());
        if (this.fullscreenBtn) this.fullscreenBtn.addEventListener('click', () => this.toggleFullscreen());
        
        // Settings events
        if (this.confidenceSlider) this.confidenceSlider.addEventListener('input', (e) => this.updateConfidence(e));
        if (this.showUnknownToggle) this.showUnknownToggle.addEventListener('change', (e) => this.updateShowUnknown(e));
    }

    async startDetection() {
        try {
            if (this.startBtn) {
                this.startBtn.disabled = true;
                this.startBtn.textContent = 'STARTING...';
            }
            
            const response = await fetch('/start', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                }
            });
            
            if (!response.ok) {
                throw new Error('Failed to start detection');
            }
            
            const result = await response.json();
            if (result.status === 'started') {
                this.isRunning = true;
                this.startVideoFeed();
                this.startPolling();
                this.updateUI();
            }
        } catch (error) {
            console.error('Error starting detection:', error);
            if (this.startBtn) {
                this.startBtn.disabled = false;
                this.startBtn.textContent = 'START';
            }
            alert('Failed to start detection. Please check camera access.');
        }
    }

    async stopDetection() {
        try {
            this.stopBtn.disabled = true;
            this.stopBtn.textContent = 'STOPPING...';
            
            const response = await fetch('/stop', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                }
            });
            
            if (!response.ok) {
                throw new Error('Failed to stop detection');
            }
            
            const result = await response.json();
            if (result.status === 'stopped') {
                this.isRunning = false;
                this.stopVideoFeed();
                this.stopPolling();
                this.updateUI();
                this.resetAnalytics();
            }
        } catch (error) {
            console.error('Error stopping detection:', error);
            this.stopBtn.disabled = false;
            this.stopBtn.textContent = 'STOP';
        }
    }

    startVideoFeed() {
        this.videoFeed.src = '/video_feed';
        this.videoFeed.style.display = 'block';
        this.videoPlaceholder.style.display = 'none';
    }

    stopVideoFeed() {
        this.videoFeed.src = '';
        this.videoFeed.style.display = 'none';
        this.videoPlaceholder.style.display = 'flex';
    }

    startPolling() {
        this.pollInterval = setInterval(() => {
            this.fetchStats();
        }, 1000);
        // Initial fetch
        this.fetchStats();
    }

    stopPolling() {
        if (this.pollInterval) {
            clearInterval(this.pollInterval);
            this.pollInterval = null;
        }
    }

    async fetchStats() {
        try {
            const response = await fetch('/stats');
            if (!response.ok) return;
            
            const stats = await response.json();
            this.updateAnalytics(stats);
            this.updateDetections(stats.detections);
        } catch (error) {
            console.error('Error fetching stats:', error);
        }
    }

    updateAnalytics(stats) {
        this.totalCount.textContent = stats.total || 0;
        this.unknownCount.textContent = stats.unknown || 0;
        this.confidenceDisplay.textContent = `${stats.confidence || 40}%`;
    }

    updateDetections(detections) {
        if (!detections || detections.length === 0) {
            this.detectionsList.innerHTML = '<div class="detection-placeholder">No detections yet</div>';
            return;
        }

        const detectionItems = detections.map(detection => {
            const isUnknown = detection.unknown;
            const confidencePercent = Math.round(detection.confidence * 100);
            const cssClass = isUnknown ? 'unknown' : 'known';
            
            return `
                <div class="detection-item ${cssClass}">
                    <span class="detection-label">${detection.label}</span>
                    <span class="detection-confidence">${confidencePercent}%</span>
                </div>
            `;
        }).join('');

        this.detectionsList.innerHTML = detectionItems;
    }

    async updateConfidence(event) {
        const value = parseInt(event.target.value);
        const confidence = value / 100;
        
        this.confidenceValue.textContent = `${value}%`;
        this.currentSettings.confidence = confidence;
        
        await this.updateSettings();
    }

    async updateShowUnknown(event) {
        const showUnknown = event.target.checked;
        this.currentSettings.show_unknown = showUnknown;
        
        await this.updateSettings();
    }

    async updateSettings() {
        try {
            const response = await fetch('/settings', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({
                    confidence: this.currentSettings.confidence,
                    show_unknown: this.currentSettings.show_unknown
                })
            });
            
            if (!response.ok) {
                throw new Error('Failed to update settings');
            }
        } catch (error) {
            console.error('Error updating settings:', error);
        }
    }

    updateUI() {
        if (this.isRunning) {
            this.statusDot.classList.add('running');
            this.statusText.classList.add('running');
            this.statusText.textContent = 'LIVE';
            this.startBtn.disabled = true;
            this.startBtn.textContent = 'START';
            this.stopBtn.disabled = false;
            this.stopBtn.textContent = 'STOP';
        } else {
            this.statusDot.classList.remove('running');
            this.statusText.classList.remove('running');
            this.statusText.textContent = 'STANDBY';
            this.startBtn.disabled = false;
            this.startBtn.textContent = 'START';
            this.stopBtn.disabled = true;
            this.stopBtn.textContent = 'STOP';
        }
    }

    resetAnalytics() {
        this.totalCount.textContent = '0';
        this.unknownCount.textContent = '0';
        this.detectionsList.innerHTML = '<div class="detection-placeholder">No detections yet</div>';
    }

    toggleFullscreen() {
        if (!document.fullscreenElement) {
            // Enter fullscreen
            if (this.videoContainer.requestFullscreen) {
                this.videoContainer.requestFullscreen();
            } else if (this.videoContainer.webkitRequestFullscreen) {
                this.videoContainer.webkitRequestFullscreen();
            } else if (this.videoContainer.msRequestFullscreen) {
                this.videoContainer.msRequestFullscreen();
            }
        } else {
            // Exit fullscreen
            if (document.exitFullscreen) {
                document.exitFullscreen();
            } else if (document.webkitExitFullscreen) {
                document.webkitExitFullscreen();
            } else if (document.msExitFullscreen) {
                document.msExitFullscreen();
            }
        }
    }

    // Handle page visibility changes to pause/resume polling
    handleVisibilityChange() {
        if (document.hidden) {
            this.stopPolling();
        } else if (this.isRunning) {
            this.startPolling();
        }
    }

    // Cleanup on page unload
    cleanup() {
        this.stopPolling();
        if (this.isRunning) {
            fetch('/stop', { method: 'POST' }).catch(() => {});
        }
    }
}

// Initialize the application when DOM is ready
document.addEventListener('DOMContentLoaded', () => {
    const app = new SecureFocusUI();
    
    // Handle page visibility
    document.addEventListener('visibilitychange', () => {
        app.handleVisibilityChange();
    });
    
    // Handle page unload
    window.addEventListener('beforeunload', () => {
        app.cleanup();
    });
    
    // Handle video feed errors
    const videoFeed = document.getElementById('video-feed');
    videoFeed.addEventListener('error', () => {
        console.error('Video feed error');
        if (app.isRunning) {
            app.stopDetection();
            alert('Video feed lost. Please check camera connection.');
        }
    });
    
    // Add keyboard shortcuts
    document.addEventListener('keydown', (e) => {
        // Space bar to start/stop
        if (e.code === 'Space' && e.target.tagName !== 'INPUT') {
            e.preventDefault();
            if (app.isRunning) {
                app.stopDetection();
            } else {
                app.startDetection();
            }
        }
        // Escape to stop
        if (e.code === 'Escape' && app.isRunning) {
            app.stopDetection();
        }
    });
});