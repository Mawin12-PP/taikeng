/**
 * Trivia Music DSP Engine (100% Free - Zero Server Cost)
 * Powers:
 *   1. Mode 1: Audio Snippet (Intro Heardle / Random Drop 3-5s)
 *   2. Mode 2: Distorted Playback (Speed Up 1.5x, Slow Down 0.65x, Reverse Backwards)
 *   3. Mode 9: Stem Track Isolation (Bass/Kick, Vocals, Drums/Cymbals)
 * 
 * Works directly in Next.js / React with the Web Audio API and HTML5 Audio.
 * No AI server needed, no paid API tokens, instant client-side playback.
 */

export type StemMode = 'full' | 'bass' | 'vocals' | 'drums' | 'instrumental';
export type DistortMode = 'normal' | 'speed_up' | 'slow_down' | 'reverse';

export interface StemPlayerState {
  isPlaying: boolean;
  currentTime: number;
  duration: number;
  stemMode: StemMode;
  distortMode: DistortMode;
  isLoading: boolean;
  error: string | null;
}

export class TriviaAudioEngine {
  private audioCtx: AudioContext | null = null;
  private rawAudioBuffer: AudioBuffer | null = null;
  private reversedAudioBuffer: AudioBuffer | null = null;
  private currentSource: AudioBufferSourceNode | null = null;

  // Filter Nodes for Stem Separation
  private lowpassFilter: BiquadFilterNode | null = null;
  private highpassFilter: BiquadFilterNode | null = null;
  private bandpassFilter: BiquadFilterNode | null = null;
  private bassGain: GainNode | null = null;
  private vocalGain: GainNode | null = null;
  private drumGain: GainNode | null = null;
  private masterGain: GainNode | null = null;

  private startTime: number = 0;
  private pauseOffset: number = 0;
  private isPlaying: boolean = false;
  private currentStem: StemMode = 'full';
  private currentDistort: DistortMode = 'normal';

  constructor() {
    // Lazy initialized on user click to comply with browser Autoplay Policy
  }

  private initContext() {
    if (!this.audioCtx) {
      const AudioCtxClass = window.AudioContext || (window as unknown as { webkitAudioContext: typeof AudioContext }).webkitAudioContext;
      this.audioCtx = new AudioCtxClass();
    }
    if (this.audioCtx.state === 'suspended') {
      this.audioCtx.resume();
    }
  }

  /**
   * Load and decode an Apple iTunes preview URL (.m4a)
   */
  async loadTrack(previewUrl: string): Promise<number> {
    this.stop();
    this.initContext();

    const response = await fetch(previewUrl);
    if (!response.ok) {
      throw new Error(`Failed to load audio: ${response.statusText}`);
    }
    const arrayBuffer = await response.arrayBuffer();
    this.rawAudioBuffer = await this.audioCtx!.decodeAudioData(arrayBuffer);

    // Create pre-rendered reverse buffer for instant Mode 2 reverse playback
    this.reversedAudioBuffer = this.createReversedBuffer(this.rawAudioBuffer);
    this.pauseOffset = 0;

    return this.rawAudioBuffer.duration;
  }

  /**
   * Generates a reversed buffer for backwards playback trivia
   */
  private createReversedBuffer(source: AudioBuffer): AudioBuffer {
    const reversed = this.audioCtx!.createBuffer(
      source.numberOfChannels,
      source.length,
      source.sampleRate
    );
    for (let channel = 0; channel < source.numberOfChannels; channel++) {
      const srcData = source.getChannelData(channel);
      const destData = reversed.getChannelData(channel);
      for (let i = 0; i < source.length; i++) {
        destData[i] = srcData[source.length - 1 - i];
      }
    }
    return reversed;
  }

  /**
   * Play audio with designated Stem and Distortion mode
   * @param offset start playback offset in seconds (e.g. 10.0 for Random Drop)
   * @param duration clip duration in seconds (e.g. 1.0, 3.0, 5.0 for Heardle snippet)
   */
  play(stem: StemMode = this.currentStem, distort: DistortMode = this.currentDistort, offset = 0, duration?: number) {
    if (!this.rawAudioBuffer || !this.audioCtx) return;

    this.stop();
    this.initContext();

    this.currentStem = stem;
    this.currentDistort = distort;

    const useReversed = distort === 'reverse';
    const activeBuffer = useReversed ? this.reversedAudioBuffer! : this.rawAudioBuffer;

    this.currentSource = this.audioCtx.createBufferSource();
    this.currentSource.buffer = activeBuffer;

    // Distortion: Playback Rate
    if (distort === 'speed_up') {
      this.currentSource.playbackRate.value = 1.5;
    } else if (distort === 'slow_down') {
      this.currentSource.playbackRate.value = 0.65;
    } else {
      this.currentSource.playbackRate.value = 1.0;
    }

    // Stem Track DSP Network
    this.masterGain = this.audioCtx.createGain();
    this.masterGain.gain.value = 1.0;

    if (stem === 'bass') {
      // Isolates Bassline & Kick (< 220 Hz)
      const lp = this.audioCtx.createBiquadFilter();
      lp.type = 'lowpass';
      lp.frequency.value = 220;
      lp.Q.value = 2.0;

      const boost = this.audioCtx.createBiquadFilter();
      boost.type = 'peaking';
      boost.frequency.value = 80;
      boost.gain.value = 6; // +6dB kick punch

      this.currentSource.connect(lp);
      lp.connect(boost);
      boost.connect(this.masterGain);
    } else if (stem === 'vocals') {
      // Isolates Vocals (Telephone/Bandpass filter ~300Hz - 3400Hz)
      const hp = this.audioCtx.createBiquadFilter();
      hp.type = 'highpass';
      hp.frequency.value = 320;

      const lp = this.audioCtx.createBiquadFilter();
      lp.type = 'lowpass';
      lp.frequency.value = 3400;

      const presence = this.audioCtx.createBiquadFilter();
      presence.type = 'peaking';
      presence.frequency.value = 1500;
      presence.gain.value = 4; // Vocal presence boost

      this.currentSource.connect(hp);
      hp.connect(lp);
      lp.connect(presence);
      presence.connect(this.masterGain);
    } else if (stem === 'drums') {
      // Isolates High-frequencies / Cymbals / Snare snap (> 3500 Hz)
      const hp = this.audioCtx.createBiquadFilter();
      hp.type = 'highpass';
      hp.frequency.value = 3800;
      hp.Q.value = 1.5;

      const topAir = this.audioCtx.createBiquadFilter();
      topAir.type = 'peaking';
      topAir.frequency.value = 8000;
      topAir.gain.value = 5;

      this.currentSource.connect(hp);
      hp.connect(topAir);
      topAir.connect(this.masterGain);
    } else if (stem === 'instrumental') {
      // Karaoke Mode: Center-channel vocal reduction via L-R phase cancellation
      // Cancels dead-center vocals while preserving wide stereo accompaniment
      try {
        const splitter = this.audioCtx.createChannelSplitter(2);
        const merger = this.audioCtx.createChannelMerger(2);
        const inverter = this.audioCtx.createGain();
        inverter.gain.value = -1.0;

        this.currentSource.connect(splitter);
        splitter.connect(merger, 0, 0);
        splitter.connect(merger, 0, 1);
        splitter.connect(inverter, 1);
        inverter.connect(merger, 0, 0);
        inverter.connect(merger, 0, 1);

        merger.connect(this.masterGain);
      } catch {
        // Fallback to normal mix if mono
        this.currentSource.connect(this.masterGain);
      }
    } else {
      // Full Mix (No Filter)
      this.currentSource.connect(this.masterGain);
    }

    this.masterGain.connect(this.audioCtx.destination);

    this.startTime = this.audioCtx.currentTime;
    if (duration && duration > 0) {
      this.currentSource.start(0, offset, duration);
    } else {
      this.currentSource.start(0, offset);
    }

    this.isPlaying = true;
    this.currentSource.onended = () => {
      this.isPlaying = false;
    };
  }

  stop() {
    if (this.currentSource) {
      try {
        this.currentSource.stop();
        this.currentSource.disconnect();
      } catch {
        // Source might already have ended
      }
      this.currentSource = null;
    }
    this.isPlaying = false;
  }

  /**
   * Mode 1: Heardle Intro Mode (e.g. 1s, 2s, 4s, 7s, 11s, 16s)
   */
  playHeardleStep(stepSeconds: number) {
    this.play(this.currentStem, this.currentDistort, 0, stepSeconds);
  }

  /**
   * Mode 1: Random Drop Mode (picks random 3.5s snippet from middle of track)
   */
  playRandomDrop(clipDuration = 3.5) {
    if (!this.rawAudioBuffer) return;
    const totalDuration = this.rawAudioBuffer.duration;
    // Pick offset between 5s and (total - 5s)
    const minOffset = 5.0;
    const maxOffset = Math.max(minOffset, totalDuration - clipDuration - 2);
    const randomOffset = minOffset + Math.random() * (maxOffset - minOffset);
    this.play(this.currentStem, this.currentDistort, randomOffset, clipDuration);
  }
}
