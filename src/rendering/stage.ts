import { Layer } from '../animation/sprite';
import { assetUrl } from '../engine/story';
import type { Scene, Transition, VisualAsset } from '../engine/types';

const BAYER = [0, 8, 2, 10, 12, 4, 14, 6, 3, 11, 1, 9, 15, 7, 13, 5];
const INK = [16, 16, 21];
const durations = { cut: 0, fade: 1.1, dissolve: .8 };

/**
 * The picture area: layers drawn at whole pixels into a fixed low-resolution canvas.
 * Transitions are ordered-dither masks, so even fades stay pixelated.
 */
export class Stage {
  readonly ctx: CanvasRenderingContext2D;
  private frame = document.createElement('canvas');
  private frameCtx: CanvasRenderingContext2D;
  private images = new Map<string, Promise<HTMLImageElement | null>>();
  private layers: Layer[] = [];
  private previous: ImageData | null = null;
  private transition: { type: 'fade' | 'dissolve'; t: number; duration: number } | null = null;
  private last = performance.now();
  private request = 0;

  constructor(readonly canvas: HTMLCanvasElement, private pendingNote: HTMLElement, readonly width: number, readonly height: number) {
    canvas.width = this.frame.width = width;
    canvas.height = this.frame.height = height;
    this.ctx = canvas.getContext('2d', { alpha: false })!;
    this.frameCtx = this.frame.getContext('2d', { alpha: false })!;
    for (const c of [this.ctx, this.frameCtx]) c.imageSmoothingEnabled = false;
    this.clear();
    requestAnimationFrame(this.loop);
  }

  private load(asset: VisualAsset) {
    if (asset.status === 'pending') return Promise.resolve(null);
    if (!this.images.has(asset.file)) {
      this.images.set(asset.file, new Promise(resolve => {
        const image = new Image();
        image.onload = () => resolve(image);
        image.onerror = () => { console.warn(`Imatge absent: ${asset.file}`); resolve(null); };
        image.src = assetUrl(asset.file);
      }));
    }
    return this.images.get(asset.file)!;
  }

  /** Starts loading a scene's pictures in the background. */
  preload(scene?: Scene) { scene?.visualAssets.forEach(asset => void this.load(asset)); }

  /** Resolves once the most recently requested shot is on its layers. */
  ready: Promise<void> = Promise.resolve();

  show(scene: Scene, shot: string | undefined, transition: Transition) {
    this.ready = this.loadShot(scene, shot, transition);
    return this.ready;
  }

  private async loadShot(scene: Scene, shot: string | undefined, transition: Transition) {
    const ticket = ++this.request;
    const assets = scene.visualAssets.filter(a => !a.shot || a.shot === shot)
      .sort((a, b) => (a.layer ?? 0) - (b.layer ?? 0));
    const images = await Promise.all(assets.map(a => this.load(a)));
    if (ticket !== this.request) return;
    if (transition.type !== 'cut') this.previous = this.ctx.getImageData(0, 0, this.width, this.height);
    this.layers = assets.map((asset, i) => new Layer(asset, images[i]));
    const missing = assets.filter((asset, i) => !images[i]);
    this.note(missing, assets.length === 0, assets.some(a => a.status === 'proposal'));
    this.transition = transition.type === 'cut' ? null :
      { type: transition.type, t: 0, duration: transition.duration ?? durations[transition.type] };
  }

  /** Clearly marks a picture that is still a request or a proposal, never passing it off as final artwork. */
  private note(missing: VisualAsset[], empty: boolean, proposal: boolean) {
    const pending = missing.length > 0 || empty;
    this.pendingNote.hidden = !pending && !proposal;
    this.pendingNote.classList.toggle('proposal', !pending && proposal);
    if (this.pendingNote.hidden) return;
    const list = missing.map(a => `${a.id}${a.request ? ` · ${a.request}` : ''}`).join('\n');
    this.pendingNote.textContent = pending
      ? `RECURS GRÀFIC PENDENT\n${list || 'sense recursos definits'}`
      : 'Proposta per validar';
  }

  cue(id: string, action: 'play' | 'stop' | 'show' | 'hide', settled = false) {
    const layer = this.layers.find(l => l.asset.id === id);
    if (!layer) return;
    if (action === 'play') settled ? layer.settle() : layer.play();
    else if (action === 'stop') layer.stop();
    else layer.visible = action === 'show';
  }

  blank(transition: Transition) {
    this.request++;
    if (transition.type !== 'cut') this.previous = this.ctx.getImageData(0, 0, this.width, this.height);
    this.layers = [];
    this.pendingNote.hidden = true;
    this.transition = transition.type === 'cut' ? null : { type: 'fade', t: 0, duration: transition.duration ?? durations.fade };
  }

  get busy() { return !!this.transition; }

  private clear(ctx = this.frameCtx) {
    ctx.fillStyle = `rgb(${INK})`;
    ctx.fillRect(0, 0, this.width, this.height);
  }

  private loop = (now: number) => {
    const dt = Math.min(.1, (now - this.last) / 1000);
    this.last = now;
    this.clear();
    for (const layer of this.layers) { layer.tick(dt); layer.draw(this.frameCtx); }
    if (!this.transition || !this.previous) {
      this.transition = null;
      this.ctx.drawImage(this.frame, 0, 0);
    } else this.compose(dt);
    requestAnimationFrame(this.loop);
  };

  private compose(dt: number) {
    const tr = this.transition!;
    tr.t = Math.min(1, tr.t + dt / tr.duration);
    const next = this.frameCtx.getImageData(0, 0, this.width, this.height);
    const prev = this.previous!.data, cur = next.data;
    for (let y = 0; y < this.height; y++) {
      for (let x = 0; x < this.width; x++) {
        const threshold = (BAYER[(y & 3) * 4 + (x & 3)] + .5) / 16;
        const i = (y * this.width + x) * 4;
        let source = cur;
        let dark = false;
        if (tr.type === 'dissolve') source = threshold < tr.t ? cur : prev;
        else {
          const level = tr.t < .5 ? tr.t * 2 : (1 - tr.t) * 2;
          source = tr.t < .5 ? prev : cur;
          dark = threshold < level;
        }
        cur[i] = dark ? INK[0] : source[i];
        cur[i + 1] = dark ? INK[1] : source[i + 1];
        cur[i + 2] = dark ? INK[2] : source[i + 2];
      }
    }
    this.ctx.putImageData(next, 0, 0);
    if (tr.t >= 1) { this.transition = null; this.previous = null; }
  }
}
