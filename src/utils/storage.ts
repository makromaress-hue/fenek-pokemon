import type { CategoryStat, GameState, Pokemon, Task } from '../types';

const STORAGE_KEY = 'fenek_pokemon_trainer_state_v1';
const RECENT_WINDOW = 28;

export const DEFAULT_STATE: GameState = {
  ownedPokemonIds: [],
  streak: 0,
  bestStreak: 0,
  totalCorrect: 0,
  totalAnswered: 0,
  recentTaskIds: [],
  solvedTaskIds: [],
  onlyUnsolvedMode: true,
  categoryStats: {},
};

export function loadGameState(): GameState {
  if (typeof window === 'undefined') return { ...DEFAULT_STATE };
  try {
    const raw = window.localStorage.getItem(STORAGE_KEY);
    if (!raw) return { ...DEFAULT_STATE };
    const parsed = JSON.parse(raw) as Partial<GameState>;
    return {
      ownedPokemonIds: Array.isArray(parsed.ownedPokemonIds)
        ? parsed.ownedPokemonIds.filter((n): n is number => typeof n === 'number')
        : [],
      streak: typeof parsed.streak === 'number' && parsed.streak >= 0 ? parsed.streak : 0,
      bestStreak: typeof parsed.bestStreak === 'number' && parsed.bestStreak >= 0 ? parsed.bestStreak : 0,
      totalCorrect: typeof parsed.totalCorrect === 'number' ? parsed.totalCorrect : 0,
      totalAnswered: typeof parsed.totalAnswered === 'number' ? parsed.totalAnswered : 0,
      recentTaskIds: Array.isArray(parsed.recentTaskIds)
        ? parsed.recentTaskIds.filter((s): s is string => typeof s === 'string').slice(-RECENT_WINDOW)
        : [],
      solvedTaskIds: Array.isArray(parsed.solvedTaskIds)
        ? Array.from(
            new Set(parsed.solvedTaskIds.filter((s): s is string => typeof s === 'string'))
          )
        : [],
      onlyUnsolvedMode:
        typeof parsed.onlyUnsolvedMode === 'boolean' ? parsed.onlyUnsolvedMode : true,
      categoryStats:
        parsed.categoryStats && typeof parsed.categoryStats === 'object'
          ? (parsed.categoryStats as Record<string, CategoryStat>)
          : {},
    };
  } catch {
    return { ...DEFAULT_STATE };
  }
}

export function saveGameState(state: GameState): void {
  if (typeof window === 'undefined') return;
  try {
    window.localStorage.setItem(STORAGE_KEY, JSON.stringify(state));
  } catch {
    // Ignore storage quota errors
  }
}

/**
 * Selects the next task respecting the chosen pool mode:
 * - onlyUnsolvedMode = true: draws strictly from unsolved tasks (tasks NOT in solvedTaskIds).
 *   Solved tasks never repeat; missed tasks return to the unsolved pool and can reappear.
 *   If all tasks are solved, gracefully falls back to all tasks (avoiding immediate repeat).
 * - onlyUnsolvedMode = false: draws from ALL tasks (questions may repeat), avoiding only
 *   back-to-back repetition of the immediately previous task.
 * In both modes, balances categories evenly.
 */
export function pickNextTask(
  tasks: Task[],
  recentTaskIds: string[],
  solvedTaskIds: string[],
  onlyUnsolvedMode: boolean,
  categoryStats: Record<string, CategoryStat>,
  lastCategory?: string,
  excludeTaskId?: string
): Task {
  const solvedSet = new Set(solvedTaskIds);
  const lastId = excludeTaskId ?? recentTaskIds[recentTaskIds.length - 1];

  let candidates: Task[];

  if (onlyUnsolvedMode) {
    const unsolved = tasks.filter((t) => !solvedSet.has(t.id));
    if (unsolved.length > 0) {
      // Avoid showing the exact same missed question immediately back-to-back if other unsolved tasks exist
      const withoutImmediate = unsolved.filter((t) => t.id !== lastId);
      candidates = withoutImmediate.length > 0 ? withoutImmediate : unsolved;
    } else {
      // All tasks have been solved — graceful fallback without back-to-back repeat
      const fallback = tasks.filter((t) => t.id !== lastId);
      candidates = fallback.length > 0 ? fallback : tasks;
    }
  } else {
    // Repeat-allowed mode: draw from the full pool of all tasks (just avoid immediate back-to-back repeat)
    const withoutImmediate = tasks.filter((t) => t.id !== lastId);
    candidates = withoutImmediate.length > 0 ? withoutImmediate : tasks;
  }

  // Group candidates by category
  const byCategory = new Map<string, Task[]>();
  for (const t of candidates) {
    const list = byCategory.get(t.category) ?? [];
    list.push(t);
    byCategory.set(t.category, list);
  }

  let availableCats = Array.from(byCategory.keys());
  if (lastCategory && availableCats.length > 1) {
    availableCats = availableCats.filter((c) => c !== lastCategory);
  }

  // Balance categories (prefer least-attempted categories within +1)
  const attempts = availableCats.map((c) => categoryStats[c]?.attempted ?? 0);
  const minAttempt = Math.min(...attempts);
  const preferredCats = availableCats.filter(
    (c) => (categoryStats[c]?.attempted ?? 0) <= minAttempt + 1
  );

  const chosenCat = preferredCats[Math.floor(Math.random() * preferredCats.length)];
  const pool = byCategory.get(chosenCat)!;
  return pool[Math.floor(Math.random() * pool.length)];
}

/**
 * Picks a random Pokémon from the 151 Gen 1 pool, prioritizing unowned Pokémon first.
 */
export function pickRewardPokemon(
  allPokemon: Pokemon[],
  ownedIds: number[]
): Pokemon {
  const ownedSet = new Set(ownedIds);
  const unowned = allPokemon.filter((p) => !ownedSet.has(p.id));
  const pool = unowned.length > 0 ? unowned : allPokemon;
  return pool[Math.floor(Math.random() * pool.length)];
}

export function appendRecentTask(recentTaskIds: string[], taskId: string): string[] {
  const filtered = recentTaskIds.filter((id) => id !== taskId);
  filtered.push(taskId);
  return filtered.slice(-RECENT_WINDOW);
}

export function markTaskSolved(solvedTaskIds: string[], taskId: string): string[] {
  if (solvedTaskIds.includes(taskId)) return solvedTaskIds;
  return [...solvedTaskIds, taskId];
}

export function markTaskUnsolved(solvedTaskIds: string[], taskId: string): string[] {
  if (!solvedTaskIds.includes(taskId)) return solvedTaskIds;
  return solvedTaskIds.filter((id) => id !== taskId);
}
