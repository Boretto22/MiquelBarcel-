export type TransitionType = 'cut' | 'fade' | 'dissolve';
export interface Transition { type: TransitionType; duration?: number }

/** A picture layer. `file` is relative to `public/`; animated layers are horizontal strips. */
export interface VisualAsset {
  id: string;
  file: string;
  shot?: string;
  x?: number;
  y?: number;
  layer?: number;
  status: 'final' | 'proposal' | 'pending';
  request?: string;
  frames?: number;
  frameWidth?: number;
  fps?: number;
  loop?: boolean;
  /** Ambient layers start with the shot; narrative ones wait for an animation cue. */
  autoplay?: boolean;
  hiddenUntilCue?: boolean;
}

export interface Fragment {
  text: string;
  shot?: string;
  transition?: Transition;
}

export interface AnimationCue { fragment: number; asset: string; action: 'play' | 'stop' | 'show' | 'hide' }
export interface AudioCue { fragment: number; sound: string; action: 'play' | 'stop'; loop?: boolean; volume?: number }

export interface Scene {
  id: string;
  title: string;
  kind?: 'cover' | 'narrative';
  sourcePage: number | null;
  status: 'pending-pdf' | 'pending-art' | 'ready';
  shots?: string[];
  visualAssets: VisualAsset[];
  narrativeFragments: Fragment[];
  animationCues: AnimationCue[];
  audioCues: AudioCue[];
  transitionIn: Transition;
  transitionOut: Transition;
}

export interface Story {
  title: string;
  language: string;
  source: string;
  view: { width: number; height: number };
  scenes: Scene[];
}
