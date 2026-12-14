import { assetUrl } from '../engine/story';

const strokeCount = 8;

/**
 * Nothing is created before the first user gesture (`unlock`). The pencil is a set of short
 * graphite-on-paper grains, triggered by the written letters with irregular gaps and levels.
 */
export class Sound {
  private ctx?: AudioContext;
  private master?: GainNode;
  private pencilBus?: GainNode;
  private strokes: AudioBuffer[] = [];
  private nextStroke = 0;
  private live = new Set<AudioBufferSourceNode>();
  private ambient = new Map<string, { source: AudioBufferSourceNode; gain: GainNode }>();
  private buffers = new Map<string, Promise<AudioBuffer | null>>();
  private level = .7;

  get unlocked() { return !!this.ctx; }

  unlock() {
    if (!this.ctx) {
      this.ctx = new AudioContext();
      this.master = this.ctx.createGain();
      this.master.connect(this.ctx.destination);
      this.pencilBus = this.ctx.createGain();
      this.pencilBus.gain.value = .55;
      this.pencilBus.connect(this.master);
      this.strokes = Array.from({ length: strokeCount }, (_, i) => this.graphite(i));
      this.applyLevel();
    }
    void this.ctx.resume();
  }

  setLevel(volume: number, muted: boolean) {
    this.level = muted ? 0 : volume;
    this.applyLevel();
  }

  private applyLevel() {
    if (this.ctx && this.master) this.master.gain.setTargetAtTime(this.level, this.ctx.currentTime, .03);
  }

  /** One grain of graphite: band-limited noise with the uneven tooth of the paper. */
  private graphite(seed: number) {
    const ctx = this.ctx!;
    const length = Math.round(ctx.sampleRate * (.045 + (seed % 4) * .016));
    const buffer = ctx.createBuffer(1, length, ctx.sampleRate);
    const data = buffer.getChannelData(0);
    let low = 0, tooth = 0, previous = 0;
    for (let i = 0; i < length; i++) {
      const t = i / length;
      const white = Math.random() * 2 - 1;
      low += (white - low) * .35;
      const bright = low - previous;
      previous = low;
      if (i % 90 === 0) tooth = .45 + Math.random() * .55;
      const envelope = Math.min(1, t / .12) * Math.pow(1 - t, 1.6);
      data[i] = (bright * .8 + low * .35) * tooth * envelope;
    }
    return buffer;
  }

  /** Called for each written character; spaces lift the pencil. */
  pencil(char: string) {
    if (!this.ctx || !this.pencilBus || /\s/.test(char)) return;
    const now = this.ctx.currentTime;
    if (now < this.nextStroke) return;
    const source = this.ctx.createBufferSource();
    source.buffer = this.strokes[Math.floor(Math.random() * this.strokes.length)];
    source.playbackRate.value = .85 + Math.random() * .3;
    const tone = this.ctx.createBiquadFilter();
    tone.type = 'bandpass';
    tone.frequency.value = 2300 + Math.random() * 2200;
    tone.Q.value = .6 + Math.random() * .5;
    const gain = this.ctx.createGain();
    gain.gain.value = .12 + Math.random() * .16;
    source.connect(tone).connect(gain).connect(this.pencilBus);
    source.onended = () => this.live.delete(source);
    this.live.add(source);
    source.start(now);
    this.nextStroke = now + .05 + Math.random() * .07;
  }

  /** Stops the pencil at once: text completed, paused or scene changed. */
  lift() {
    for (const source of this.live) { try { source.stop(); } catch { /* already ended */ } }
    this.live.clear();
  }

  private load(file: string) {
    if (!this.buffers.has(file)) {
      this.buffers.set(file, fetch(assetUrl(file))
        .then(r => r.ok ? r.arrayBuffer() : Promise.reject(new Error(String(r.status))))
        .then(data => this.ctx!.decodeAudioData(data))
        .catch(() => { console.warn(`Àudio pendent o absent: ${file}`); return null; }));
    }
    return this.buffers.get(file)!;
  }

  async play(file: string, loop = false, volume = .5) {
    if (!this.ctx || !this.master) return;
    this.stop(file);
    const buffer = await this.load(file);
    if (!buffer || !this.ctx) return;
    const source = this.ctx.createBufferSource();
    source.buffer = buffer;
    source.loop = loop;
    const gain = this.ctx.createGain();
    gain.gain.value = 0;
    gain.gain.setTargetAtTime(volume, this.ctx.currentTime, .4);
    source.connect(gain).connect(this.master);
    source.start();
    if (loop) this.ambient.set(file, { source, gain });
  }

  stop(file: string) {
    const entry = this.ambient.get(file);
    if (!entry || !this.ctx) return;
    entry.gain.gain.setTargetAtTime(0, this.ctx.currentTime, .25);
    entry.source.stop(this.ctx.currentTime + 1.2);
    this.ambient.delete(file);
  }

  stopAll() {
    this.lift();
    for (const file of [...this.ambient.keys()]) this.stop(file);
  }

  suspend(paused: boolean) {
    if (!this.ctx) return;
    if (paused) { this.lift(); void this.ctx.suspend(); } else void this.ctx.resume();
  }
}
