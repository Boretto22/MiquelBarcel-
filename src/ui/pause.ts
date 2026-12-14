import type { Sound } from '../audio/sound';
import { saveSettings, settings } from './settings';

export class PauseMenu {
  private dialog = document.querySelector<HTMLDialogElement>('#pause')!;
  private main = this.dialog.querySelector<HTMLElement>('#pause-main')!;
  private confirm = this.dialog.querySelector<HTMLElement>('#pause-confirm')!;
  private volume = this.dialog.querySelector<HTMLInputElement>('#volume')!;
  private mute = this.dialog.querySelector<HTMLInputElement>('#mute')!;
  private typewriter = this.dialog.querySelector<HTMLInputElement>('#typewriter')!;

  constructor(private sound: Sound, private on: { pause(held: boolean): void; restart(): void }) {
    this.volume.value = String(Math.round(settings.volume * 100));
    this.mute.checked = settings.muted;
    this.typewriter.checked = settings.typewriter;
    sound.setLevel(settings.volume, settings.muted);

    this.volume.addEventListener('input', () => { settings.volume = Number(this.volume.value) / 100; this.persist(); });
    this.mute.addEventListener('change', () => { settings.muted = this.mute.checked; this.persist(); });
    this.typewriter.addEventListener('change', () => { settings.typewriter = this.typewriter.checked; this.persist(); });
    this.dialog.addEventListener('close', () => { this.showConfirm(false); this.on.pause(false); });
    this.dialog.addEventListener('click', event => {
      const action = (event.target as HTMLElement).closest<HTMLElement>('[data-action]')?.dataset.action;
      if (action === 'resume') this.close();
      else if (action === 'fullscreen') void this.toggleFullscreen();
      else if (action === 'restart') this.showConfirm(true);
      else if (action === 'cancel-restart') this.showConfirm(false);
      else if (action === 'confirm-restart') { this.close(); this.on.restart(); }
    });
  }

  get isOpen() { return this.dialog.open; }

  open() {
    if (this.dialog.open) return;
    this.on.pause(true);
    this.dialog.showModal();
    this.main.querySelector('button')?.focus();
  }

  close() { if (this.dialog.open) this.dialog.close(); }

  private persist() {
    this.sound.setLevel(settings.volume, settings.muted);
    saveSettings();
  }

  private showConfirm(show: boolean) {
    this.main.hidden = show;
    this.confirm.hidden = !show;
    (show ? this.confirm : this.main).querySelector('button')?.focus();
  }

  private async toggleFullscreen() {
    try {
      if (document.fullscreenElement) await document.exitFullscreen();
      else await document.documentElement.requestFullscreen();
    } catch { /* not allowed inside some embeds */ }
  }
}
