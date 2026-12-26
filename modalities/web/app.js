/**
 * Pellicle Audio Core - Mobile-Optimized Web SPA Controller
 * SemVer: 1.0.0 | UUIDv7: 019b5ce4-0670-71a0-8a11-000000000006 | 2026-12-26T06:09:00Z
 */

class VoiceIsolationApp {
  constructor() {
    this.audioCtx = null;
    this.mediaStream = null;
    this.sourceNode = null;
    this.workletNode = null;
    this.wakeLockSentinel = null;
    this.isRunning = false;
    this.isBypass = false;
    this.isolationStrength = 0.85;

    // Direct Form II Transposed 40Hz Butterworth High-Pass Biquad (fc=40Hz, fs=48000Hz)
    this.b0 = 0.9963038;
    this.b1 = -1.9926076;
    this.b2 = 0.9963038;
    this.a1 = -1.9925804;
    this.a2 = 0.9926348;
    this.s1 = 0.0;
    this.s2 = 0.0;

    this.cacheDom();
    this.bindEvents();
    this.setState("empty", "Tap Start Microphone to begin real-time voice filtering.");
  }

  cacheDom() {
    this.btnToggle = document.getElementById("btn-toggle-engine");
    this.btnBypass = document.getElementById("btn-toggle-bypass");
    this.statusBanner = document.getElementById("status-banner");
    this.stateContainer = document.getElementById("state-container");
    this.badge = document.getElementById("lifecycle-badge");
    this.sliderStrength = document.getElementById("strength-slider");
    this.labelStrength = document.getElementById("strength-value");
    this.valRmsIn = document.getElementById("val-rms-in");
    this.valRmsOut = document.getElementById("val-rms-out");
    this.valReduction = document.getElementById("val-reduction");
    this.valXruns = document.getElementById("val-xruns");
    this.canvas = document.getElementById("meter-canvas");
    this.canvasCtx = this.canvas.getContext("2d");
  }

  bindEvents() {
    this.btnToggle.addEventListener("click", () => this.toggleEngine());
    this.btnBypass.addEventListener("click", () => this.toggleBypass());
    this.sliderStrength.addEventListener("input", (e) => {
      this.isolationStrength = Number(e.target.value) / 100.0;
      this.labelStrength.textContent = `${e.target.value}%`;
      if (this.workletNode) {
        this.workletNode.port.postMessage({
          type: "SET_PARAM",
          strength: this.isolationStrength
        });
      }
    });

    document.addEventListener("visibilitychange", async () => {
      if (document.visibilityState === "visible" && this.isRunning) {
        await this.requestWakeLock();
      }
    });

    window.addEventListener("resize", () => this.resizeCanvas());
    this.resizeCanvas();
  }

  resizeCanvas() {
    const dpr = window.devicePixelRatio || 1;
    const rect = this.canvas.getBoundingClientRect();
    this.canvas.width = rect.width * dpr;
    this.canvas.height = rect.height * dpr;
    this.canvasCtx.scale(dpr, dpr);
  }

  async requestWakeLock() {
    if ("wakeLock" in navigator && !this.wakeLockSentinel) {
      try {
        this.wakeLockSentinel = await navigator.wakeLock.request("screen");
        this.wakeLockSentinel.addEventListener("release", () => {
          this.wakeLockSentinel = null;
        });
      } catch (err) {
        console.warn("[WARN] Screen Wake Lock acquisition bypassed:", err.message);
      }
    }
  }

  releaseWakeLock() {
    if (this.wakeLockSentinel) {
      this.wakeLockSentinel.release().catch(() => {});
      this.wakeLockSentinel = null;
    }
  }

  filterRumble(x) {
    const y = this.b0 * x + this.s1;
    this.s1 = this.b1 * x - this.a1 * y + this.s2;
    this.s2 = this.b2 * x - this.a2 * y;
    return y;
  }

  setState(state, message) {
    this.stateContainer.className = `state-${state}`;
    this.statusBanner.textContent = message;

    if (state === "loading") {
      this.badge.className = "badge badge-unstarted";
      this.badge.textContent = "INITIALIZING";
    } else if (state === "success") {
      this.badge.className = "badge badge-active";
      this.badge.textContent = "RUNNING";
    } else if (state === "error") {
      this.badge.className = "badge badge-error";
      this.badge.textContent = "ERROR";
    } else {
      this.badge.className = "badge badge-unstarted";
      this.badge.textContent = "OFFLINE";
    }
  }

  async toggleEngine() {
    if (this.isRunning) {
      await this.stopEngine();
    } else {
      await this.startEngine();
    }
  }

  async startEngine() {
    this.setState("loading", "Requesting microphone authorization...");
    this.btnToggle.disabled = true;

    try {
      const AudioCtx = window.AudioContext || window.webkitAudioContext;
      this.audioCtx = new AudioCtx({
        sampleRate: 48000,
        latencyHint: "interactive"
      });

      if (this.audioCtx.state === "suspended") {
        await this.audioCtx.resume();
      }

      this.mediaStream = await navigator.mediaDevices.getUserMedia({
        audio: {
          channelCount: 1,
          echoCancellation: false,
          noiseSuppression: false,
          autoGainControl: false
        },
        video: false
      });

      await this.audioCtx.audioWorklet.addModule("worklet_processor.js");

      this.sourceNode = this.audioCtx.createMediaStreamSource(this.mediaStream);
      this.workletNode = new AudioWorkletNode(this.audioCtx, "voice-isolation-processor");

      this.workletNode.port.onmessage = (e) => {
        if (e.data.type === "TELEMETRY") {
          const filteredOutDb = this.filterRumble(e.data.rms_out_db);
          this.valRmsIn.textContent = `${e.data.rms_in_db.toFixed(1)} dB`;
          this.valRmsOut.textContent = `${filteredOutDb.toFixed(1)} dB`;
          this.valReduction.textContent = `${e.data.reduction_db.toFixed(1)} dB`;
          this.valXruns.textContent = String(e.data.xruns);
        }
      };

      this.sourceNode.connect(this.workletNode);
      this.workletNode.connect(this.audioCtx.destination);

      await this.requestWakeLock();

      this.isRunning = true;
      this.btnToggle.disabled = false;
      this.btnToggle.textContent = "Stop Microphone";
      this.btnBypass.disabled = false;
      this.setState("success", "Pellicle Voice Core active. Sub-20ms monitoring engaged.");

      this.startMeterLoop();
    } catch (err) {
      this.btnToggle.disabled = false;
      this.isRunning = false;
      this.setState("error", `Error: ${err.message}`);
    }
  }

  async stopEngine() {
    this.releaseWakeLock();
    if (this.sourceNode) this.sourceNode.disconnect();
    if (this.workletNode) this.workletNode.disconnect();
    if (this.mediaStream) {
      this.mediaStream.getTracks().forEach((t) => t.stop());
    }
    if (this.audioCtx && this.audioCtx.state !== "closed") {
      await this.audioCtx.close();
    }

    this.isRunning = false;
    this.btnToggle.textContent = "Start Microphone";
    this.btnBypass.disabled = true;
    this.setState("empty", "Microphone released. Engine stopped.");
  }

  toggleBypass() {
    this.isBypass = !this.isBypass;
    this.btnBypass.textContent = this.isBypass ? "Bypass: Active (Raw)" : "Bypass: Off";
    if (this.workletNode) {
      this.workletNode.port.postMessage({
        type: "SET_CONFIG",
        bypass: this.isBypass
      });
    }
  }

  startMeterLoop() {
    const draw = () => {
      if (!this.isRunning) return;
      const rect = this.canvas.getBoundingClientRect();
      this.canvasCtx.fillStyle = "#0a0b0e";
      this.canvasCtx.fillRect(0, 0, rect.width, rect.height);
      this.canvasCtx.strokeStyle = "#0066ff";
      this.canvasCtx.lineWidth = 2;
      this.canvasCtx.beginPath();
      this.canvasCtx.moveTo(0, rect.height / 2);
      this.canvasCtx.lineTo(rect.width, rect.height / 2);
      this.canvasCtx.stroke();
      requestAnimationFrame(draw);
    };
    requestAnimationFrame(draw);
  }
}

window.addEventListener("DOMContentLoaded", () => {
  new VoiceIsolationApp();
});
