import type { Sound } from '../audio/sound';
import { Typewriter } from '../narrative/typewriter';
import { hint, settings } from './settings';

/** The black box under the picture. Text stays HTML so it remains sharp, selectable and readable aloud. */
export class TextBox {
  private typewriter: Typewriter;
  private textEl: HTMLElement;
  private more: HTMLElement;
  private hintEl: HTMLElement;
  private spoken: HTMLElement;

  constructor(readonly root: HTMLElement, private sound: Sound) {
    this.textEl = root.querySelector('#text')!;
    this.more = root.querySelector('#more')!;
    this.hintEl = root.querySelector('#hint')!;
    this.spoken = root.querySelector('#spoken')!;
    this.typewriter = new Typewriter(this.textEl, {
      onChar: char => sound.pencil(char),
      onDone: () => { sound.lift(); this.setReady(true); },
    });
  }

  get typing() { return this.typewriter.typing; }

  show(text: string, { pending = false, instant = false } = {}) {
    this.sound.lift();
    this.root.hidden = false;
    this.root.classList.toggle('pending', pending);
    this.setReady(false);
    this.spoken.textContent = text;
    this.typewriter.show(text, settings.typewriter && !instant && !pending);
    if (!hint.seen) this.hintEl.hidden = false;
  }

  complete() { if (this.typing) this.typewriter.complete(); }

  /** The first advance marks the hint as learnt; it never comes back. */
  acknowledge() {
    if (this.hintEl.hidden) return;
    this.hintEl.hidden = true;
    hint.markSeen();
  }

  clear() {
    this.typewriter.stop();
    this.sound.lift();
    this.textEl.replaceChildren();
    this.spoken.textContent = '';
    this.setReady(false);
    this.root.hidden = true;
  }

  hold(held: boolean) {
    if (held) this.sound.lift();
    this.typewriter.hold(held);
  }

  private setReady(ready: boolean) {
    this.more.hidden = !ready;
    this.root.dataset.ready = String(ready);
  }
}
