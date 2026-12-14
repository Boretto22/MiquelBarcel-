export interface Settings {
  volume: number;
  muted: boolean;
  typewriter: boolean;
}

const KEY = 'barcelo:settings';
const HINT = 'barcelo:hint-seen';
const defaults: Settings = { volume: .7, muted: false, typewriter: true };

function read<T>(key: string): T | null {
  try { return JSON.parse(localStorage.getItem(key) ?? 'null') as T | null; } catch { return null; }
}

function write(key: string, value: unknown) {
  try { localStorage.setItem(key, JSON.stringify(value)); } catch { /* private mode: keep in memory */ }
}

export const settings: Settings = { ...defaults, ...read<Partial<Settings>>(KEY) };

export function saveSettings() { write(KEY, settings); }

export const hint = {
  get seen() { return read<boolean>(HINT) === true; },
  markSeen() { write(HINT, true); },
};
