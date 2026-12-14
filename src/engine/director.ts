import type { Sound } from '../audio/sound';
import type { Stage } from '../rendering/stage';
import type { TextBox } from '../ui/textbox';
import type { Fragment, Scene, Story, Transition } from './types';

export type State = 'cover' | 'playing' | 'end';

interface Shown extends Fragment { pending?: boolean }

const cut: Transition = { type: 'cut' };

/** Walks the story one fragment at a time. Nothing moves forward unless the reader asks. */
export class Director {
  state: State = 'cover';
  private sceneIndex = 0;
  private fragmentIndex = 0;
  private ticket = 0;
  /** Last fragment whose animation cues reached the stage's current layers. */
  private applied = -1;
  private readonly narrative: Scene[];
  private readonly cover?: Scene;

  constructor(private story: Story, private stage: Stage, private text: TextBox, private sound: Sound) {
    this.cover = story.scenes.find(s => s.kind === 'cover');
    this.narrative = story.scenes.filter(s => s.kind !== 'cover');
  }

  /** Without the original text, each shot gets a clearly marked notice instead of invented words. */
  private fragments(scene: Scene): Shown[] {
    if (scene.narrativeFragments.length) return scene.narrativeFragments;
    const page = scene.sourcePage ? `, pàgina ${scene.sourcePage}` : '';
    const text = `Text pendent: «${this.story.source}»${page}.`;
    return (scene.shots?.length ? scene.shots : [undefined]).map(shot => ({ text, shot, pending: true }));
  }

  private shotAt(scene: Scene, index: number) {
    let shot = scene.shots?.[0];
    this.fragments(scene).slice(0, index + 1).forEach(f => { if (f.shot) shot = f.shot; });
    return shot;
  }

  showCover() {
    this.state = 'cover';
    this.ticket++;
    this.text.clear();
    this.sound.stopAll();
    if (this.cover) void this.stage.show(this.cover, this.cover.shots?.[0], { type: 'fade' });
    else this.stage.blank({ type: 'fade' });
    this.publish();
  }

  begin() {
    this.state = 'playing';
    void this.enter(0, 0, 'forward', true);
  }

  restart() { this.showCover(); }

  advance() {
    if (this.state === 'cover') return;
    if (this.state === 'end') { this.showCover(); return; }
    this.text.acknowledge();
    if (this.text.typing) { this.text.complete(); return; }
    const scene = this.narrative[this.sceneIndex];
    if (this.fragmentIndex + 1 < this.fragments(scene).length) void this.enter(this.sceneIndex, this.fragmentIndex + 1, 'forward');
    else if (this.sceneIndex + 1 < this.narrative.length) void this.enter(this.sceneIndex + 1, 0, 'forward');
    else this.finish();
  }

  back() {
    if (this.state === 'end') {
      this.state = 'playing';
      void this.enter(this.sceneIndex, this.fragmentIndex, 'back');
    } else if (this.state !== 'playing') return;
    else if (this.fragmentIndex > 0) void this.enter(this.sceneIndex, this.fragmentIndex - 1, 'back');
    else if (this.sceneIndex > 0) {
      const previous = this.sceneIndex - 1;
      void this.enter(previous, this.fragments(this.narrative[previous]).length - 1, 'back');
    }
  }

  private finish() {
    this.state = 'end';
    this.ticket++;
    this.text.clear();
    this.sound.stopAll();
    const scene = this.narrative[this.sceneIndex];
    this.stage.blank(scene.transitionOut.type === 'cut' ? { type: 'fade' } : scene.transitionOut);
    this.publish();
  }

  /** Scene changes use the new scene's entrance unless it is a cut and the old scene asked for a softer exit. */
  private transitionFor(previous: Scene | undefined, scene: Scene, index: number, sceneChanged: boolean): Transition {
    if (!sceneChanged) return this.fragments(scene)[index]?.transition ?? cut;
    const out = previous?.transitionOut ?? cut;
    return scene.transitionIn.type === 'cut' && out.type !== 'cut' ? out : scene.transitionIn;
  }

  private async enter(sceneIndex: number, fragmentIndex: number, direction: 'forward' | 'back', fresh = false) {
    const ticket = ++this.ticket;
    const previous = fresh ? undefined : this.narrative[this.sceneIndex];
    const scene = this.narrative[sceneIndex];
    const fragment = this.fragments(scene)[fragmentIndex];
    const sceneChanged = fresh || scene !== previous;
    const shot = this.shotAt(scene, fragmentIndex);
    const redraw = sceneChanged || direction === 'back' || shot !== this.shotAt(scene, this.fragmentIndex);
    const transition = direction === 'back' ? cut : this.transitionFor(previous, scene, fragmentIndex, sceneChanged);

    this.sceneIndex = sceneIndex;
    this.fragmentIndex = fragmentIndex;
    this.publish();
    this.stage.preload(this.narrative[sceneIndex + 1]);
    this.text.show(fragment.text, { pending: fragment.pending, instant: direction === 'back' });

    if (sceneChanged || direction === 'back') {
      this.sound.stopAll();
      this.restoreAudio(scene, fragmentIndex, direction === 'forward');
    }
    if (direction === 'forward') this.fireAudio(scene, fragmentIndex);

    if (redraw) {
      this.applied = -1;
      this.stage.show(scene, shot, transition);
    }
    await this.stage.ready;
    if (ticket !== this.ticket) return;
    // Cues skipped while pictures were loading (or before a cut/step back) land in their final pose.
    const settleUpTo = direction === 'back' ? fragmentIndex + 1 : fragmentIndex;
    for (const cue of scene.animationCues) {
      if (cue.fragment > this.applied && cue.fragment < settleUpTo) this.stage.cue(cue.asset, cue.action, true);
    }
    if (direction === 'forward') {
      for (const cue of scene.animationCues) if (cue.fragment === fragmentIndex) this.stage.cue(cue.asset, cue.action);
    }
    this.applied = fragmentIndex;
  }

  private fireAudio(scene: Scene, index: number) {
    for (const cue of scene.audioCues) {
      if (cue.fragment !== index) continue;
      if (cue.action === 'play') void this.sound.play(cue.sound, cue.loop, cue.volume);
      else this.sound.stop(cue.sound);
    }
  }

  /** Loops that should already be sounding at this point of the scene (e.g. after going back). */
  private restoreAudio(scene: Scene, index: number, skipCurrent: boolean) {
    const active = new Map<string, number | undefined>();
    for (const cue of scene.audioCues) {
      if (cue.fragment > index || skipCurrent && cue.fragment === index || !cue.loop && cue.action === 'play') continue;
      if (cue.action === 'play') active.set(cue.sound, cue.volume); else active.delete(cue.sound);
    }
    for (const [sound, volume] of active) void this.sound.play(sound, true, volume);
  }

  private publish() {
    const body = document.body.dataset;
    body.state = this.state;
    body.scene = this.state === 'playing' ? this.narrative[this.sceneIndex].id : this.state;
    body.fragment = this.state === 'playing' ? String(this.fragmentIndex) : '';
  }
}
