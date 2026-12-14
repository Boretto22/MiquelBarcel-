import './styles/main.css';
import { Sound } from './audio/sound';
import { Director } from './engine/director';
import { loadStory } from './engine/story';
import { fitFrame } from './rendering/scaler';
import { Stage } from './rendering/stage';
import { bindInput } from './ui/input';
import { PauseMenu } from './ui/pause';
import { TextBox } from './ui/textbox';

const frame = document.querySelector<HTMLElement>('#frame')!;
const cover = document.querySelector<HTMLElement>('#cover')!;
const errorBox = document.querySelector<HTMLElement>('#error')!;

async function boot() {
  const story = await loadStory();
  const { width, height } = story.view;
  frame.style.setProperty('--w', String(width));
  frame.style.setProperty('--h', String(height));
  fitFrame(frame, width, height + Math.round(height / 3));

  const sound = new Sound();
  const stage = new Stage(document.querySelector('#scene')!, document.querySelector('#pending')!, width, height);
  const text = new TextBox(document.querySelector('#textbox')!, sound);
  const director = new Director(story, stage, text, sound);

  const menu = new PauseMenu(sound, {
    pause: held => {
      text.hold(held);
      sound.suspend(held);
      document.body.classList.toggle('paused', held);
      // The dialog hands focus back to its opener; Space must advance the story, not press that button.
      if (!held) requestAnimationFrame(() => (document.activeElement as HTMLElement | null)?.blur());
    },
    restart: () => { director.restart(); cover.hidden = false; document.querySelector<HTMLElement>('#start')!.focus(); },
  });

  const start = () => {
    sound.unlock();
    (document.activeElement as HTMLElement | null)?.blur();
    cover.hidden = true;
    director.begin();
  };
  document.querySelector('#start')!.addEventListener('click', start);
  document.querySelector('#open-pause')!.addEventListener('click', () => menu.open());

  bindInput(frame, {
    advance: () => {
      const before = director.state;
      director.advance();
      if (before === 'end' && director.state === 'cover') { cover.hidden = false; document.querySelector<HTMLElement>('#start')!.focus(); }
    },
    back: () => director.back(),
    pause: () => menu.open(),
    start,
    state: () => menu.isOpen ? 'paused' : director.state,
  });

  document.addEventListener('visibilitychange', () => {
    if (document.hidden && director.state === 'playing') menu.open();
  });

  director.showCover();
  cover.hidden = false;
}

boot().catch((error: Error) => {
  console.error(error);
  errorBox.textContent = `No s'ha pogut obrir l'experiència.\n${error.message}`;
  errorBox.hidden = false;
});
