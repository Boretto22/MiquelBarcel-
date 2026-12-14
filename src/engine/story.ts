import type { Story } from './types';

export const assetUrl = (file: string) => `${import.meta.env.BASE_URL}${file}`;

const transitions = new Set(['cut', 'fade', 'dissolve']);

/** Rejects data that would break playback, so mistakes in the JSON surface at load time. */
export function validate(story: Story): string[] {
  const problems: string[] = [];
  const ids = new Set<string>();
  if (!story.scenes?.length) problems.push('No hi ha escenes.');
  for (const scene of story.scenes ?? []) {
    const where = `Escena ${scene.id}`;
    if (ids.has(scene.id)) problems.push(`${where}: id repetit.`);
    ids.add(scene.id);
    for (const key of ['visualAssets', 'narrativeFragments', 'animationCues', 'audioCues'] as const) {
      if (!Array.isArray(scene[key])) problems.push(`${where}: falta ${key}.`);
    }
    for (const key of ['transitionIn', 'transitionOut'] as const) {
      if (!transitions.has(scene[key]?.type)) problems.push(`${where}: ${key} no vàlida.`);
    }
    const assets = new Set((scene.visualAssets ?? []).map(a => a.id));
    for (const cue of scene.animationCues ?? []) {
      if (!assets.has(cue.asset)) problems.push(`${where}: la indicació d'animació apunta a «${cue.asset}», que no existeix.`);
    }
    const shots = new Set(scene.shots ?? []);
    for (const fragment of scene.narrativeFragments ?? []) {
      if (fragment.shot && !shots.has(fragment.shot)) problems.push(`${where}: pla «${fragment.shot}» no declarat.`);
    }
  }
  return problems;
}

export async function loadStory(): Promise<Story> {
  const response = await fetch(assetUrl('data/story.ca.json'), { cache: 'no-cache' });
  if (!response.ok) throw new Error(`No s'ha pogut carregar el guió (${response.status}).`);
  const story = await response.json() as Story;
  const problems = validate(story);
  if (problems.length) throw new Error(problems.join('\n'));
  return story;
}
