export interface Controls {
  advance(): void;
  back(): void;
  pause(): void;
  start(): void;
  state(): 'loading' | 'cover' | 'playing' | 'end' | 'paused';
}

/** One press, one step: held keys (auto-repeat) never advance more than once. */
export function bindInput(frame: HTMLElement, controls: Controls) {
  addEventListener('keydown', event => {
    const state = controls.state();
    if (event.repeat || event.altKey || event.ctrlKey || event.metaKey || state === 'paused' || state === 'loading') return;
    const onButton = event.target instanceof Element && !!event.target.closest('button, input');
    if (state === 'cover') {
      if (!onButton && (event.code === 'Space' || event.code === 'Enter' || event.code === 'ArrowRight')) { event.preventDefault(); controls.start(); }
      return;
    }
    if (event.code === 'Escape') { event.preventDefault(); controls.pause(); }
    else if (onButton) return;
    else if (event.code === 'Space' || event.code === 'ArrowDown' || event.code === 'ArrowRight' || event.code === 'Enter') { event.preventDefault(); controls.advance(); }
    else if (event.code === 'ArrowLeft') { event.preventDefault(); controls.back(); }
  });

  frame.addEventListener('pointerdown', event => {
    if (event.button !== 0 || event.target instanceof Element && event.target.closest('button, input, dialog')) return;
    const state = controls.state();
    if (state === 'playing' || state === 'end') { event.preventDefault(); controls.advance(); }
  });
}
