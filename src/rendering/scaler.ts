/**
 * Fits the whole frame (picture + text box) at the largest whole-number scale.
 * Everything inside is sized in frame units through the CSS variable `--u`.
 */
export function fitFrame(frame: HTMLElement, width: number, height: number) {
  const apply = () => {
    const scale = Math.max(1, Math.floor(Math.min(innerWidth / width, innerHeight / height)));
    frame.style.setProperty('--u', `${scale}px`);
    frame.dataset.scale = String(scale);
  };
  apply();
  addEventListener('resize', apply);
  document.addEventListener('fullscreenchange', apply);
}
