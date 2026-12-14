/** Seconds of silence added after punctuation, only when a word really ends there. */
const pauses: Record<string, number> = { ',': .15, ';': .23, ':': .23, '.': .38, '!': .38, '?': .38, '…': .42 };

export interface TypewriterEvents {
  onChar?: (char: string) => void;
  onDone?: () => void;
}

/**
 * Every character is laid out before the animation starts (hidden but occupying space),
 * so lines never re-wrap or shift while the text is being written.
 */
export class Typewriter {
  private chars: HTMLElement[] = [];
  private text = '';
  private index = 0;
  private wait = 0;
  private last = 0;
  private frame = 0;
  typing = false;

  constructor(private host: HTMLElement, private events: TypewriterEvents = {}, public cps = 35) {}

  show(text: string, progressive: boolean) {
    this.stop();
    this.text = text;
    this.host.replaceChildren();
    this.chars = [];
    for (const char of text) {
      if (char === '\n') { this.host.append(document.createElement('br')); continue; }
      const span = document.createElement('span');
      span.className = char === '6' ? 'ch d6' : char === '5' ? 'ch d5' : 'ch';
      span.dataset.ch = char;
      if (char !== '6' && char !== '5') span.textContent = char;
      this.host.append(span);
      this.chars.push(span);
    }
    this.index = 0;
    if (!progressive || !this.chars.length) { this.complete(); return; }
    this.typing = true;
    this.wait = 0;
    this.last = performance.now();
    this.frame = requestAnimationFrame(this.step);
  }

  /** Reveals the remaining characters at once. */
  complete() {
    cancelAnimationFrame(this.frame);
    for (const span of this.chars) span.classList.add('on');
    this.index = this.chars.length;
    this.typing = false;
    this.events.onDone?.();
  }

  stop() {
    cancelAnimationFrame(this.frame);
    this.typing = false;
  }

  /** Freezes writing mid-sentence and resumes from the same letter. */
  hold(held: boolean) {
    if (!this.typing) return;
    cancelAnimationFrame(this.frame);
    if (!held) { this.last = performance.now(); this.frame = requestAnimationFrame(this.step); }
  }

  get overflowing() { return this.host.scrollHeight > this.host.clientHeight + 1; }

  private step = (now: number) => {
    if (!this.typing) return;
    let budget = Math.min(.25, (now - this.last) / 1000);
    this.last = now;
    while (budget > 0 && this.index < this.chars.length) {
      if (this.wait > budget) { this.wait -= budget; budget = 0; break; }
      budget -= this.wait;
      const span = this.chars[this.index++];
      span.classList.add('on');
      const char = span.dataset.ch ?? '';
      this.events.onChar?.(char);
      const next = this.chars[this.index]?.dataset.ch ?? ' ';
      this.wait = 1 / this.cps + (/\s/.test(next) || this.index === this.chars.length ? pauses[char] ?? 0 : 0);
    }
    if (this.index >= this.chars.length) { this.complete(); return; }
    this.frame = requestAnimationFrame(this.step);
  };
}
