import { useEffect, useMemo, useState } from 'react';
import rawTasks from './data/tasks.json';
import type { GameState, Pokemon, Task } from './types';
import { assetUrl } from './utils/assets';
import {
  playPokemonCry,
  playWrongSound,
  speakPolish,
  stopSpeaking,
  unlockAudio,
} from './utils/audio';
import {
  appendRecentTask,
  loadGameState,
  markTaskSolved,
  markTaskUnsolved,
  pickNextTask,
  pickRewardPokemon,
  saveGameState,
} from './utils/storage';
import { PokemonRewardOverlay } from './components/PokemonRewardOverlay';
import { PokedexModal } from './components/PokedexModal';
import { SettingsModal } from './components/SettingsModal';

const TASKS: Task[] = rawTasks as Task[];

const CATEGORY_LABELS: Record<string, string> = TASKS.reduce(
  (acc, t) => {
    acc[t.category] = t.categoryLabel;
    return acc;
  },
  {} as Record<string, string>
);

export function App() {
  const [gameState, setGameState] = useState<GameState>(() => loadGameState());
  const [pokemonList, setPokemonList] = useState<Pokemon[]>([]);
  const [currentTask, setCurrentTask] = useState<Task>(() => {
    const initial = loadGameState();
    return pickNextTask(
      TASKS,
      initial.recentTaskIds,
      initial.solvedTaskIds,
      initial.onlyUnsolvedMode,
      initial.categoryStats
    );
  });

  // Per-question feedback state
  const [selectedIndex, setSelectedIndex] = useState<number | null>(null);
  const [rewardPokemon, setRewardPokemon] = useState<Pokemon | null>(null);
  const [escapedPokemon, setEscapedPokemon] = useState<Pokemon | null>(null);
  const [hadZeroPokemonOnMiss, setHadZeroPokemonOnMiss] = useState(false);

  const [isPokedexOpen, setIsPokedexOpen] = useState(false);
  const [isSettingsOpen, setIsSettingsOpen] = useState(false);
  const [isSpeaking, setIsSpeaking] = useState(false);

  // Load offline Pokemon index from public/pokemon/pokemon.json
  useEffect(() => {
    let active = true;
    fetch(assetUrl('pokemon/pokemon.json'))
      .then((res) => res.json())
      .then((data: Pokemon[]) => {
        if (active && Array.isArray(data)) {
          setPokemonList(data);
        }
      })
      .catch(() => {
        // Ignore fetch errors
      });
    return () => {
      active = false;
    };
  }, []);

  // Persist game state on every change
  useEffect(() => {
    saveGameState(gameState);
  }, [gameState]);

  const pokemonMap = useMemo(() => {
    const m = new Map<number, Pokemon>();
    for (const p of pokemonList) m.set(p.id, p);
    return m;
  }, [pokemonList]);

  // Automatic 2x2 vs 1x4 button layout based on option length
  const useTwoByTwo = useMemo(() => {
    return currentTask.options.every((opt) => opt.length <= 13);
  }, [currentTask]);

  const isAnswered = selectedIndex !== null;
  const isWrong = isAnswered && selectedIndex !== currentTask.correctIndex;

  const advanceToNextTask = (overrides?: {
    recentTaskIds?: string[];
    solvedTaskIds?: string[];
    onlyUnsolvedMode?: boolean;
    categoryStats?: GameState['categoryStats'];
  }) => {
    stopSpeaking();
    setIsSpeaking(false);
    setSelectedIndex(null);
    setRewardPokemon(null);
    setEscapedPokemon(null);
    setHadZeroPokemonOnMiss(false);
    setCurrentTask((prev) =>
      pickNextTask(
        TASKS,
        overrides?.recentTaskIds ?? gameState.recentTaskIds,
        overrides?.solvedTaskIds ?? gameState.solvedTaskIds,
        overrides?.onlyUnsolvedMode ?? gameState.onlyUnsolvedMode,
        overrides?.categoryStats ?? gameState.categoryStats,
        prev.category,
        prev.id
      )
    );
  };

  const handleSelectOption = (idx: number) => {
    if (isAnswered) return;

    // Critical for Android Chrome/WebView: unlock audio synchronously inside tap gesture
    unlockAudio();
    stopSpeaking();
    setIsSpeaking(false);
    setSelectedIndex(idx);

    const isCorrect = idx === currentTask.correctIndex;
    const prevCat = gameState.categoryStats[currentTask.category] ?? {
      attempted: 0,
      correct: 0,
    };
    const nextCategoryStats = {
      ...gameState.categoryStats,
      [currentTask.category]: {
        attempted: prevCat.attempted + 1,
        correct: prevCat.correct + (isCorrect ? 1 : 0),
      },
    };
    const nextRecent = appendRecentTask(gameState.recentTaskIds, currentTask.id);

    if (isCorrect) {
      // Move task into the "odgadnięte" (solved) pool
      const nextSolved = markTaskSolved(gameState.solvedTaskIds, currentTask.id);

      const wonPokemon =
        pokemonList.length > 0
          ? pickRewardPokemon(pokemonList, gameState.ownedPokemonIds)
          : null;

      if (wonPokemon) {
        // Play authentic cry IMMEDIATELY inside the user's tap gesture!
        playPokemonCry(wonPokemon);
        setRewardPokemon(wonPokemon);
      }

      const nextStreak = gameState.streak + 1;
      setGameState((prev) => ({
        ...prev,
        ownedPokemonIds: wonPokemon
          ? [...prev.ownedPokemonIds, wonPokemon.id]
          : prev.ownedPokemonIds,
        streak: nextStreak,
        bestStreak: Math.max(prev.bestStreak, nextStreak),
        totalCorrect: prev.totalCorrect + 1,
        totalAnswered: prev.totalAnswered + 1,
        recentTaskIds: nextRecent,
        solvedTaskIds: nextSolved,
        categoryStats: nextCategoryStats,
      }));
    } else {
      playWrongSound();

      // Return missed task to the "nieodgadnięte" (unsolved) pool
      const nextSolved = markTaskUnsolved(gameState.solvedTaskIds, currentTask.id);

      if (gameState.ownedPokemonIds.length > 0) {
        const lostIndex = Math.floor(Math.random() * gameState.ownedPokemonIds.length);
        const lostId = gameState.ownedPokemonIds[lostIndex];
        const nextOwned = [
          ...gameState.ownedPokemonIds.slice(0, lostIndex),
          ...gameState.ownedPokemonIds.slice(lostIndex + 1),
        ];
        setEscapedPokemon(pokemonMap.get(lostId) ?? null);
        setHadZeroPokemonOnMiss(false);
        setGameState((prev) => ({
          ...prev,
          ownedPokemonIds: nextOwned,
          streak: 0,
          totalAnswered: prev.totalAnswered + 1,
          recentTaskIds: nextRecent,
          solvedTaskIds: nextSolved,
          categoryStats: nextCategoryStats,
        }));
      } else {
        setEscapedPokemon(null);
        setHadZeroPokemonOnMiss(true);
        setGameState((prev) => ({
          ...prev,
          streak: 0,
          totalAnswered: prev.totalAnswered + 1,
          recentTaskIds: nextRecent,
          solvedTaskIds: nextSolved,
          categoryStats: nextCategoryStats,
        }));
      }
    }
  };

  const handleChangePoolMode = (onlyUnsolved: boolean) => {
    setGameState((prev) => ({
      ...prev,
      onlyUnsolvedMode: onlyUnsolved,
    }));

    // If switching to "only unsolved" while current unanswered task is already solved, immediately draw an unsolved one
    if (
      onlyUnsolved &&
      !isAnswered &&
      gameState.solvedTaskIds.includes(currentTask.id) &&
      gameState.solvedTaskIds.length < TASKS.length
    ) {
      advanceToNextTask({ onlyUnsolvedMode: true });
    }
  };

  const handleResetSolvedPool = () => {
    setGameState((prev) => ({
      ...prev,
      solvedTaskIds: [],
    }));
  };

  const handleSpeakQuestion = () => {
    unlockAudio();
    if (isSpeaking) {
      stopSpeaking();
      setIsSpeaking(false);
      return;
    }
    setIsSpeaking(true);
    speakPolish(currentTask.question, () => setIsSpeaking(false));
  };

  return (
    <div className="app-shell">
      {/* 1. Slim Top Bar: Owned Pokémon (Pokédex) + Current Streak + Pool Settings */}
      <header className="top-bar">
        <button
          id="btn-open-pokedex"
          type="button"
          className="stat-pill stat-pill--pokemon"
          onClick={() => {
            unlockAudio();
            stopSpeaking();
            setIsSpeaking(false);
            setIsPokedexOpen(true);
          }}
          aria-label={`Otwórz Pokédex, liczba Pokémonów: ${gameState.ownedPokemonIds.length}`}
        >
          <span className="pokeball-mini" aria-hidden="true">
            <svg viewBox="0 0 28 28" width="24" height="24">
              <circle cx="14" cy="14" r="12" fill="#FFFFFF" stroke="#0F172A" strokeWidth="2.4" />
              <path d="M 2 14 A 12 12 0 0 1 26 14 Z" fill="#EF4444" stroke="#0F172A" strokeWidth="2.4" />
              <line x1="2" y1="14" x2="26" y2="14" stroke="#0F172A" strokeWidth="2.6" />
              <circle cx="14" cy="14" r="3.6" fill="#FFFFFF" stroke="#0F172A" strokeWidth="2.2" />
            </svg>
          </span>
          <span id="owned-count" className="stat-pill-value">
            {gameState.ownedPokemonIds.length}
          </span>
          <span className="stat-pill-label">Pokédex</span>
        </button>

        <div className="top-bar-right">
          <div
            id="streak-badge"
            className={`stat-pill stat-pill--streak ${gameState.streak > 0 ? 'stat-pill--streak-hot' : ''}`}
            aria-label={`Aktualna seria: ${gameState.streak}`}
          >
            <span className="streak-flame" aria-hidden="true">
              🔥
            </span>
            <span id="streak-count" className="stat-pill-value">
              {gameState.streak}
            </span>
          </div>

          <button
            id="btn-open-settings"
            type="button"
            className="btn-top-icon"
            onClick={() => {
              unlockAudio();
              stopSpeaking();
              setIsSpeaking(false);
              setIsSettingsOpen(true);
            }}
            aria-label="Ustawienia puli pytań i powtórek"
            title="Ustawienia puli pytań"
          >
            <svg viewBox="0 0 24 24" width="22" height="22" fill="none" stroke="currentColor" strokeWidth="2.3" strokeLinecap="round" strokeLinejoin="round">
              <circle cx="12" cy="12" r="3" />
              <path d="M19.4 15a1.65 1.65 0 0 0 .33 1.82l.06.06a2 2 0 1 1-2.83 2.83l-.06-.06a1.65 1.65 0 0 0-1.82-.33 1.65 1.65 0 0 0-1 1.51V21a2 2 0 0 1-4 0v-.09A1.65 1.65 0 0 0 9 19.4a1.65 1.65 0 0 0-1.82.33l-.06.06a2 2 0 1 1-2.83-2.83l.06-.06a1.65 1.65 0 0 0 .33-1.82 1.65 1.65 0 0 0-1.51-1H3a2 2 0 0 1 0-4h.09A1.65 1.65 0 0 0 4.6 9a1.65 1.65 0 0 0-.33-1.82l-.06-.06a2 2 0 1 1 2.83-2.83l.06.06a1.65 1.65 0 0 0 1.82.33H9a1.65 1.65 0 0 0 1-1.51V3a2 2 0 0 1 4 0v.09a1.65 1.65 0 0 0 1 1.51 1.65 1.65 0 0 0 1.82-.33l.06-.06a2 2 0 1 1 2.83 2.83l-.06.06a1.65 1.65 0 0 0-.33 1.82V9a1.65 1.65 0 0 0 1.51 1H21a2 2 0 0 1 0 4h-.09a1.65 1.65 0 0 0-1.51 1z" />
            </svg>
          </button>
        </div>
      </header>

      {/* 2. Main Task Card */}
      <main className="main-stage">
        <section className="task-card" aria-live="polite" data-task-id={currentTask.id}>
          <div className="task-card-header">
            <span className="task-category-tag">{currentTask.categoryLabel}</span>
            <button
              id="btn-speak-task"
              type="button"
              className={`btn-tts ${isSpeaking ? 'btn-tts--speaking' : ''}`}
              onClick={handleSpeakQuestion}
              aria-label="Przeczytaj zadanie na głos"
              title="Przeczytaj na głos"
            >
              <svg viewBox="0 0 24 24" width="22" height="22" fill="none" stroke="currentColor" strokeWidth="2.4" strokeLinecap="round" strokeLinejoin="round">
                <polygon points="11 5 6 9 2 9 2 15 6 15 11 19 11 5" fill="currentColor" />
                <path d="M15.54 8.46a5 5 0 0 1 0 7.07" />
              </svg>
            </button>
          </div>

          <h1 id="task-question" className="task-question">
            {currentTask.question}
          </h1>

          {currentTask.svg && (
            <div
              className="task-svg-box"
              dangerouslySetInnerHTML={{ __html: currentTask.svg }}
            />
          )}
        </section>

        {/* 3. Wrong-answer gentle feedback banner */}
        {isWrong && (
          <section
            id="wrong-feedback-banner"
            className="wrong-banner"
            role="status"
            aria-live="assertive"
          >
            <div className="wrong-banner-row">
              {escapedPokemon ? (
                <img
                  src={assetUrl(escapedPokemon.image)}
                  alt={escapedPokemon.name}
                  className="wrong-escaped-img"
                />
              ) : (
                <span className="wrong-gentle-icon" aria-hidden="true">
                  🦊
                </span>
              )}
              <div className="wrong-banner-copy">
                <p className="wrong-banner-title">
                  {escapedPokemon
                    ? `Oj! ${escapedPokemon.name} uciekł!`
                    : hadZeroPokemonOnMiss
                      ? 'Nic nie szkodzi! Spróbuj następnego!'
                      : 'Tym razem nie trafiono!'}
                </p>
                <p className="wrong-banner-expl">{currentTask.explanation}</p>
              </div>
            </div>
          </section>
        )}

        <section
          className={`answers-grid ${useTwoByTwo ? 'answers-grid--2x2' : 'answers-grid--1x4'}`}
          aria-label="Odpowiedzi do wyboru"
        >
          {currentTask.options.map((opt, idx) => {
            let stateClass = '';
            if (isAnswered) {
              if (idx === currentTask.correctIndex) {
                stateClass = 'answer-btn--correct';
              } else if (idx === selectedIndex) {
                stateClass = 'answer-btn--wrong';
              } else {
                stateClass = 'answer-btn--muted';
              }
            }
            return (
              <button
                key={`${currentTask.id}-${idx}`}
                id={`answer-btn-${idx}`}
                type="button"
                className={`answer-btn ${stateClass}`}
                onClick={() => handleSelectOption(idx)}
                disabled={isAnswered}
                data-correct={idx === currentTask.correctIndex ? 'true' : 'false'}
              >
                <span className="answer-btn-text">{opt}</span>
              </button>
            );
          })}
        </section>

        {isWrong && (
          <button
            id="btn-next-after-wrong"
            type="button"
            className="btn-primary-giant btn-next-wrong"
            onClick={() => advanceToNextTask()}
          >
            Następne zadanie →
          </button>
        )}
      </main>

      {/* Fullscreen Pokémon Reward Overlay */}
      {rewardPokemon && (
        <PokemonRewardOverlay
          pokemon={rewardPokemon}
          streak={gameState.streak}
          ownedCount={gameState.ownedPokemonIds.length}
          onContinue={() => advanceToNextTask()}
        />
      )}

      {/* Pokédex Modal */}
      {isPokedexOpen && (
        <PokedexModal
          allPokemon={pokemonList}
          ownedPokemonIds={gameState.ownedPokemonIds}
          bestStreak={gameState.bestStreak}
          categoryStats={gameState.categoryStats}
          categoryLabels={CATEGORY_LABELS}
          onClose={() => setIsPokedexOpen(false)}
        />
      )}

      {/* Pool & Repeat Settings Modal */}
      {isSettingsOpen && (
        <SettingsModal
          totalTasks={TASKS.length}
          solvedCount={gameState.solvedTaskIds.length}
          onlyUnsolvedMode={gameState.onlyUnsolvedMode}
          onChangeMode={handleChangePoolMode}
          onResetSolvedPool={handleResetSolvedPool}
          onClose={() => setIsSettingsOpen(false)}
        />
      )}
    </div>
  );
}

export default App;
