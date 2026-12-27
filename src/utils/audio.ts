import type { Pokemon } from '../types';
import { assetUrl } from './assets';

let sharedAudioCtx: AudioContext | null = null;
let activeAudioEl: HTMLAudioElement | null = null;
const decodedCache = new Map<string, AudioBuffer>();

function getAudioContext(): AudioContext | null {
  if (typeof window === 'undefined') return null;
  const Ctx =
    window.AudioContext ||
    (window as unknown as { webkitAudioContext?: typeof AudioContext })
      .webkitAudioContext;
  if (!Ctx) return null;
  if (!sharedAudioCtx) {
    sharedAudioCtx = new Ctx();
  }
  return sharedAudioCtx;
}

/**
 * Must be invoked synchronously inside a user click/tap handler so Android Chrome
 * and Android WebView unlock Web Audio & HTMLAudio playback without ever blocking.
 */
export function unlockAudio(): void {
  const ctx = getAudioContext();
  if (ctx) {
    if (ctx.state === 'suspended') {
      ctx.resume().catch(() => {});
    }
    try {
      const buffer = ctx.createBuffer(1, 1, 22050);
      const source = ctx.createBufferSource();
      source.buffer = buffer;
      source.connect(ctx.destination);
      source.start(0);
    } catch {
      // Ignore unlock errors on restricted devices
    }
  }
}

/**
 * Fallback playful Pokémon-like victory fanfare if OGG decoding isn't supported.
 */
function playFallbackVictorySynth(): void {
  const ctx = getAudioContext();
  if (!ctx) return;
  try {
    const now = ctx.currentTime;
    const notes = [523.25, 659.25, 783.99, 1046.5];
    notes.forEach((freq, idx) => {
      const osc = ctx.createOscillator();
      const gain = ctx.createGain();
      osc.type = 'triangle';
      osc.frequency.setValueAtTime(freq, now + idx * 0.08);
      gain.gain.setValueAtTime(0.001, now + idx * 0.08);
      gain.gain.exponentialRampToValueAtTime(0.22, now + idx * 0.08 + 0.02);
      gain.gain.exponentialRampToValueAtTime(0.001, now + idx * 0.08 + 0.22);
      osc.connect(gain);
      gain.connect(ctx.destination);
      osc.start(now + idx * 0.08);
      osc.stop(now + idx * 0.08 + 0.24);
    });
  } catch {
    // Ignore synth failure
  }
}

/**
 * Gentle, child-friendly descending sound on wrong answer.
 */
export function playWrongSound(): void {
  unlockAudio();
  const ctx = getAudioContext();
  if (!ctx) return;
  try {
    const now = ctx.currentTime;
    const notes = [349.23, 293.66];
    notes.forEach((freq, idx) => {
      const osc = ctx.createOscillator();
      const gain = ctx.createGain();
      osc.type = 'sine';
      osc.frequency.setValueAtTime(freq, now + idx * 0.14);
      gain.gain.setValueAtTime(0.001, now + idx * 0.14);
      gain.gain.exponentialRampToValueAtTime(0.16, now + idx * 0.14 + 0.02);
      gain.gain.exponentialRampToValueAtTime(0.001, now + idx * 0.14 + 0.2);
      osc.connect(gain);
      gain.connect(ctx.destination);
      osc.start(now + idx * 0.14);
      osc.stop(now + idx * 0.14 + 0.22);
    });
  } catch {
    // Ignore
  }
}

/**
 * Plays a Pokémon's authentic cry immediately from offline local assets.
 * Uses direct HTMLAudioElement inside user gesture (optimal for Android Chrome/WebView)
 * with Web Audio decoded buffer and gentle synth fallback.
 */
export function playPokemonCry(pokemon: Pokemon): Promise<boolean> {
  unlockAudio();

  const src = assetUrl(pokemon.cryMp3 || pokemon.cryOgg);
  const ctx = getAudioContext();

  // If already decoded in Web Audio cache, play with zero latency
  const cached = decodedCache.get(src);
  if (ctx && cached) {
    try {
      const source = ctx.createBufferSource();
      source.buffer = cached;
      const gain = ctx.createGain();
      gain.gain.value = 0.85;
      source.connect(gain);
      gain.connect(ctx.destination);
      source.start(0);
      return Promise.resolve(true);
    } catch {
      // Fall through to HTMLAudioElement
    }
  }

  // Stop any previously playing cry
  if (activeAudioEl) {
    try {
      activeAudioEl.pause();
      activeAudioEl.currentTime = 0;
    } catch {
      // Ignore
    }
  }

  const audio = new Audio(src);
  audio.volume = 0.9;
  audio.preload = 'auto';
  activeAudioEl = audio;

  // Background decode into Web Audio cache for instant replays
  if (ctx && !decodedCache.has(src)) {
    fetch(src)
      .then((res) => (res.ok ? res.arrayBuffer() : Promise.reject()))
      .then((buf) => ctx.decodeAudioData(buf))
      .then((decoded) => decodedCache.set(src, decoded))
      .catch(() => {});
  }

  return audio
    .play()
    .then(() => true)
    .catch(() => {
      // Fallback: try Web Audio decode or playful fanfare so feedback is never silent
      playFallbackVictorySynth();
      return false;
    });
}

/**
 * Reads a math question aloud in Polish using Web Speech API (pl-PL).
 */
export function speakPolish(rawText: string, onEnd?: () => void): boolean {
  if (typeof window === 'undefined' || !('speechSynthesis' in window)) {
    onEnd?.();
    return false;
  }

  try {
    window.speechSynthesis.cancel();
    const cleaned = rawText
      .replace(/−/g, ' minus ')
      .replace(/\+/g, ' plus ')
      .replace(/=/g, ' równa się ')
      .replace(/★/g, ' gwiazdka ')
      .replace(/___/g, ' puste miejsce ')
      .replace(/→/g, ' w prawo, ')
      .replace(/←/g, ' w lewo, ')
      .replace(/↑/g, ' w górę, ')
      .replace(/↓/g, ' w dół, ')
      .replace(/\n+/g, '. ');

    const utterance = new SpeechSynthesisUtterance(cleaned);
    utterance.lang = 'pl-PL';
    utterance.rate = 0.92;
    utterance.pitch = 1.05;

    const voices = window.speechSynthesis.getVoices();
    const plVoice = voices.find((v) => v.lang.toLowerCase().startsWith('pl'));
    if (plVoice) {
      utterance.voice = plVoice;
    }

    utterance.onend = () => onEnd?.();
    utterance.onerror = () => onEnd?.();

    window.speechSynthesis.speak(utterance);
    return true;
  } catch {
    onEnd?.();
    return false;
  }
}

export function stopSpeaking(): void {
  if (typeof window !== 'undefined' && 'speechSynthesis' in window) {
    try {
      window.speechSynthesis.cancel();
    } catch {
      // Ignore
    }
  }
}
