import type { VisualAsset } from '../engine/types';

/** Frame-by-frame playback of a horizontal strip; no tweening, frames change on whole steps. */
export class Layer {
  frame = 0;
  playing: boolean;
  visible: boolean;
  private elapsed = 0;

  constructor(readonly asset: VisualAsset, readonly image: HTMLImageElement | null) {
    this.playing = !!asset.autoplay && this.frames > 1;
    this.visible = !asset.hiddenUntilCue;
  }

  get frames() { return Math.max(1, this.asset.frames ?? 1); }
  get width() { return this.asset.frameWidth ?? this.image?.naturalWidth ?? 0; }

  play() { this.visible = true; this.playing = this.frames > 1; this.frame = 0; this.elapsed = 0; }
  stop() { this.playing = false; }
  /** For backwards navigation: a one-shot animation shows its final pose without replaying. */
  settle() { this.visible = true; this.playing = !!this.asset.loop && this.frames > 1; if (!this.asset.loop) this.frame = this.frames - 1; }

  tick(dt: number) {
    if (!this.playing) return;
    this.elapsed += dt;
    const period = 1 / Math.min(12, Math.max(1, this.asset.fps ?? 6));
    while (this.elapsed >= period) {
      this.elapsed -= period;
      if (this.frame + 1 < this.frames) this.frame++;
      else if (this.asset.loop) this.frame = 0;
      else { this.playing = false; break; }
    }
  }

  draw(ctx: CanvasRenderingContext2D) {
    if (!this.visible || !this.image) return;
    const w = this.width, h = this.image.naturalHeight;
    ctx.drawImage(this.image, this.frame * w, 0, w, h, Math.round(this.asset.x ?? 0), Math.round(this.asset.y ?? 0), w, h);
  }
}
