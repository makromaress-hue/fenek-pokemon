import { useState } from 'react';

interface SettingsModalProps {
  totalTasks: number;
  solvedCount: number;
  onlyUnsolvedMode: boolean;
  onChangeMode: (onlyUnsolved: boolean) => void;
  onResetSolvedPool: () => void;
  onClose: () => void;
}

export function SettingsModal({
  totalTasks,
  solvedCount,
  onlyUnsolvedMode,
  onChangeMode,
  onResetSolvedPool,
  onClose,
}: SettingsModalProps) {
  const [confirmReset, setConfirmReset] = useState(false);

  const unsolvedCount = Math.max(0, totalTasks - solvedCount);
  const progressPct = totalTasks > 0 ? Math.round((solvedCount / totalTasks) * 100) : 0;

  return (
    <div
      id="settings-modal"
      className="pokedex-overlay"
      role="dialog"
      aria-modal="true"
      aria-label="Ustawienia puli pytań"
    >
      <header className="pokedex-header">
        <div>
          <h2 className="pokedex-title">Pula pytań</h2>
          <p className="pokedex-subtitle">
            Wybierz, czy odgadnięte zadania mogą się powtarzać
          </p>
        </div>
        <button
          id="btn-close-settings"
          type="button"
          className="btn-close-circle"
          onClick={onClose}
          aria-label="Zamknij ustawienia"
        >
          ✕
        </button>
      </header>

      <div className="pokedex-body settings-body">
        {/* Live Pool Counters */}
        <section className="pool-summary-card" aria-label="Stan puli pytań">
          <div className="pool-counters-grid">
            <div className="pool-counter-box pool-counter-box--unsolved">
              <span className="pool-counter-label">Nieodgadnięte</span>
              <span id="unsolved-pool-count" className="pool-counter-num">
                {unsolvedCount}
              </span>
            </div>
            <div className="pool-counter-box pool-counter-box--solved">
              <span className="pool-counter-label">Odgadnięte</span>
              <span id="solved-pool-count" className="pool-counter-num">
                {solvedCount}
              </span>
            </div>
          </div>

          <div className="stat-bar-track pool-progress-track">
            <div className="stat-bar-fill" style={{ width: `${progressPct}%` }} />
          </div>
          <p className="pool-helper-text">
            Odgadnięte zadanie trafia do puli <strong>odgadniętych</strong>. Jeśli odpowiedź jest błędna, wraca do puli <strong>nieodgadniętych</strong>.
          </p>

          {unsolvedCount === 0 && (
            <div className="pool-all-solved-banner">
              🏆 Brawo! Odgadnięto wszystkie {totalTasks} zadań! Wyzeruj pulę odgadniętych albo włącz tryb wszystkich pytań.
            </div>
          )}
        </section>

        {/* Mode selector: Unsolved Only (No Repeats) vs All Tasks (Repeats Allowed) */}
        <section className="mode-section" aria-label="Tryb losowania pytań">
          <h3 className="settings-section-title">Skąd losować zadania?</h3>

          <button
            id="mode-btn-unsolved"
            type="button"
            role="radio"
            aria-checked={onlyUnsolvedMode}
            className={`mode-option-card ${onlyUnsolvedMode ? 'mode-option-card--active' : ''}`}
            onClick={() => onChangeMode(true)}
          >
            <span className="mode-radio-dot" aria-hidden="true" />
            <div className="mode-option-copy">
              <span className="mode-option-title">
                Tylko nieodgadnięte (bez powtórek)
              </span>
              <span className="mode-option-desc">
                Losuje wyłącznie z puli nieodgadniętych ({unsolvedCount} z {totalTasks}). Odgadnięte pytania nie wracają.
              </span>
            </div>
          </button>

          <button
            id="mode-btn-all"
            type="button"
            role="radio"
            aria-checked={!onlyUnsolvedMode}
            className={`mode-option-card ${!onlyUnsolvedMode ? 'mode-option-card--active' : ''}`}
            onClick={() => onChangeMode(false)}
          >
            <span className="mode-radio-dot" aria-hidden="true" />
            <div className="mode-option-copy">
              <span className="mode-option-title">
                Wszystkie pytania (z powtórkami)
              </span>
              <span className="mode-option-desc">
                Losuje ze wszystkich {totalTasks} zadań — także tych wcześniej odgadniętych.
              </span>
            </div>
          </button>
        </section>

        {/* Reset Solved Pool Action */}
        <section className="reset-pool-section">
          {!confirmReset ? (
            <button
              id="btn-reset-solved-pool"
              type="button"
              className="btn-secondary-outline"
              disabled={solvedCount === 0}
              onClick={() => setConfirmReset(true)}
            >
              Wyzeruj pulę odgadniętych ({solvedCount})
            </button>
          ) : (
            <div className="reset-confirm-box">
              <p className="reset-confirm-text">
                Przenieść wszystkie {solvedCount} odgadniętych zadań z powrotem do nieodgadniętych? (Twoje Pokémony zostają!)
              </p>
              <div className="reset-confirm-actions">
                <button
                  id="btn-confirm-reset-pool"
                  type="button"
                  className="btn-confirm-yes"
                  onClick={() => {
                    onResetSolvedPool();
                    setConfirmReset(false);
                  }}
                >
                  Tak, wyzeruj
                </button>
                <button
                  type="button"
                  className="btn-confirm-no"
                  onClick={() => setConfirmReset(false)}
                >
                  Anuluj
                </button>
              </div>
            </div>
          )}
        </section>
      </div>

      <footer className="pokedex-footer">
        <button
          type="button"
          className="btn-primary-giant"
          onClick={onClose}
        >
          Wróć do zadań
        </button>
      </footer>
    </div>
  );
}
