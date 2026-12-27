export interface Task {
  id: string;
  category: string;
  categoryLabel: string;
  question: string;
  svg: string | null;
  options: string[];
  correctIndex: number;
  explanation: string;
}

export interface Pokemon {
  id: number;
  slug: string;
  name: string;
  type: string;
  typePl: string;
  bgLight: string;
  accent: string;
  image: string;
  cryOgg: string;
  cryMp3: string | null;
}

export interface CategoryStat {
  attempted: number;
  correct: number;
}

export interface GameState {
  ownedPokemonIds: number[];
  streak: number;
  bestStreak: number;
  totalCorrect: number;
  totalAnswered: number;
  recentTaskIds: string[];
  /** Task IDs currently in the "odgadnięte" (solved) pool. Wrong answers remove the ID back to unsolved. */
  solvedTaskIds: string[];
  /** true = draw only from unsolved tasks (no repeats of solved tasks); false = draw from all tasks */
  onlyUnsolvedMode: boolean;
  categoryStats: Record<string, CategoryStat>;
}
