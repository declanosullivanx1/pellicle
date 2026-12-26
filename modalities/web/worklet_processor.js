/**
 * Pellicle Audio Core - AudioWorklet Zero-Allocation DSP Processor
 * SemVer: 1.0.0 | UUIDv7: 019b5ce4-0670-71a0-8a11-000000000007 | 2026-12-26T06:09:00Z
 */

class VoiceIsolationProcessor extends AudioWorkletProcessor {
  constructor() {
    super();
    this.frameSize = 512;
    this.bypass = false;
    this.targetBypass = false;
    this.xruns = 0;
    this.strength = 0.85;
    this.telemetryDecimator = 0;

    // Minimum statistics noise floor tracking
    this.noiseFloor = 1e-4;
    this.alpha = 0.95; // Smoothing constant

    this.port.onmessage = (e) => {
      const msg = e.data;
      if (msg.type === "SET_CONFIG") {
        if (typeof msg.bypass === "boolean") {
          this.targetBypass = msg.bypass;
        }
      } else if (msg.type === "SET_PARAM") {
        if (typeof msg.strength === "number") {
          this.strength = Math.max(0.0, Math.min(1.0, msg.strength));
        }
      }
    };
  }

  process(inputs, outputs) {
    const input = inputs[0];
    const output = outputs[0];
    if (!input || !input[0] || !output || !output[0]) return true;

    const inChannel = input[0];
    const outChannel = output[0];
    const n = inChannel.length;

    this.bypass = this.targetBypass;

    let sumSqIn = 0.0;
    let sumSqOut = 0.0;

    for (let i = 0; i < n; i++) {
      const rawSample = inChannel[i];
      const energy = rawSample * rawSample;
      sumSqIn += energy;

      // Update noise floor minimum tracking during pauses
      if (energy < this.noiseFloor) {
        this.noiseFloor = energy;
      } else {
        this.noiseFloor = this.alpha * this.noiseFloor + (1.0 - this.alpha) * energy;
      }

      if (this.bypass) {
        outChannel[i] = rawSample;
        sumSqOut += energy;
      } else {
        // Spectral floor baseline calculation
        let gain = 1.0;
        if (energy <= this.noiseFloor * 3.0) {
          gain = Math.max(0.05, 1.0 - this.strength);
        }
        const filtered = rawSample * gain;
        outChannel[i] = filtered;
        sumSqOut += filtered * filtered;
      }
    }

    // 11.7Hz Decimated Telemetry Transmission (every 4096 samples @ 48kHz)
    this.telemetryDecimator += n;
    if (this.telemetryDecimator >= 4096) {
      this.telemetryDecimator = 0;
      const rmsIn = 20.0 * Math.log10(Math.max(1e-5, Math.sqrt(sumSqIn / n)));
      const rmsOut = 20.0 * Math.log10(Math.max(1e-5, Math.sqrt(sumSqOut / n)));
      this.port.postMessage({
        type: "TELEMETRY",
        rms_in_db: rmsIn,
        rms_out_db: rmsOut,
        reduction_db: Math.max(0.0, rmsIn - rmsOut),
        xruns: this.xruns
      });
    }

    return true;
  }
}

registerProcessor("voice-isolation-processor", VoiceIsolationProcessor);
