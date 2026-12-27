import { useMemo, useState } from 'react';
import type { CategoryStat, Pokemon } from '../types';
import { assetUrl } from '../utils/assets';
import { playPokemonCry } from '../utils/audio';

interface PokedexModalProps {
  allPokemon: Pokemon[];
  ownedPokemonIds: number[];
  bestStreak: number;
  categoryStats: Record<string, CategoryStat>;
  categoryLabels: Record<string, string>;
  onClose: () => void;
}

export function PokedexModal({
  allPokemon,
  ownedPokemonIds,
  bestStreak,
  categoryStats,
  categoryLabels,
  onClose,
}: PokedexModalProps) {
  const [tab, setTab] = useState<'collection' | 'stats'>('collection');
  const [playingId, setPlayingId] = useState<number | null>(null);

  const pokemonById = useMemo(() => {
    const map = new Map<number, Pokemon>();
    for (const p of allPokemon) map.set(p.id, p);
    return map;
  }, [allPokemon]);

  const ownedEntries = useMemo(() => {
    const counts = new Map<number, number>();
    const order: number[] = [];
    for (const id of ownedPokemonIds) {
      if (!counts.has(id)) order.push(id);
      counts.set(id, (counts.get(id) ?? 0) + 1);
    }
    return order
      .reverse()
      .map((id) => ({ pokemon: pokemonById.get(id)!, count: counts.get(id)! }))
      .filter((entry) => Boolean(entry.pokemon));
  }, [ownedPokemonIds, pokemonById]);

  const uniqueCount = ownedEntries.length;

  const handleCardClick = (pokemon: Pokemon) => {
    setPlayingId(pokemon.id);
    playPokemonCry(pokemon).finally(() => {
      window.setTimeout(() => {
        setPlayingId((cur) => (cur === pokemon.id ? null : cur));
      }, 850);
    });
  };

  return (
    <div
      id="pokedex-modal"
      className="pokedex-overlay"
      role="dialog"
      aria-modal="true"
      aria-label="Twój Pokédex"
    >
      <header className="pokedex-header">
        <div>
          <h2 className="pokedex-title">Twój Pokédex</h2>
          <p className="pokedex-subtitle">
            Złapane: <strong>{ownedPokemonIds.length}</strong> ({uniqueCount}/151) • Rekord serii: <strong>{bestStreak} 🔥</strong>
          </p>
        </div>
        <button
          id="btn-close-pokedex"
          type="button"
          className="btn-close-circle"
          onClick={onClose}
          aria-label="Zamknij Pokédex"
        >
          ✕
        </button>
      </header>

      <div className="pokedex-tabs" role="tablist">
        <button
          type="button"
          role="tab"
          aria-selected={tab === 'collection'}
          className={`pokedex-tab ${tab === 'collection' ? 'pokedex-tab--active' : ''}`}
          onClick={() => setTab('collection')}
        >
          Pokémony ({ownedPokemonIds.length})
        </button>
        <button
          type="button"
          role="tab"
          aria-selected={tab === 'stats'}
          className={`pokedex-tab ${tab === 'stats' ? 'pokedex-tab--active' : ''}`}
          onClick={() => setTab('stats')}
        >
          Kategorie Fenka
        </button>
      </div>

      <div className="pokedex-body">
        {tab === 'collection' ? (
          ownedEntries.length === 0 ? (
            <div className="pokedex-empty">
              <div className="pokedex-empty-icon" aria-hidden="true">
                <svg viewBox="0 0 64 64" width="68" height="68">
                  <circle cx="32" cy="32" r="28" fill="#FFFFFF" stroke="#CBD5E1" strokeWidth="4" />
                  <path d="M 4 32 A 28 28 0 0 1 60 32 Z" fill="#FCA5A5" stroke="#CBD5E1" strokeWidth="4" />
                  <line x1="4" y1="32" x2="60" y2="32" stroke="#94A3B8" strokeWidth="5" />
                  <circle cx="32" cy="32" r="8" fill="#FFFFFF" stroke="#94A3B8" strokeWidth="4" />
                </svg>
              </div>
              <p className="pokedex-empty-title">Jeszcze nie masz Pokémonów</p>
              <p className="pokedex-empty-text">
                Rozwiąż poprawnie zadanie, aby złapać swojego pierwszego Pokémona i usłyszeć jego odgłos!
              </p>
            </div>
          ) : (
            <>
              <p className="pokedex-hint">Dotknij Pokémona, aby usłyszeć jego odgłos!</p>
              <div className="pokedex-grid">
                {ownedEntries.map(({ pokemon, count }) => (
                  <button
                    key={pokemon.id}
                    type="button"
                    className={`pokedex-card ${playingId === pokemon.id ? 'pokedex-card--playing' : ''}`}
                    style={
                      {
                        '--card-bg': pokemon.bgLight,
                        '--card-accent': pokemon.accent,
                      } as React.CSSProperties
                    }
                    onClick={() => handleCardClick(pokemon)}
                  >
                    {count > 1 && <span className="pokedex-count-badge">×{count}</span>}
                    <img
                      src={assetUrl(pokemon.image)}
                      alt={pokemon.name}
                      className="pokedex-card-img"
                      loading="lazy"
                    />
                    <span className="pokedex-card-name">{pokemon.name}</span>
                    <span className="pokedex-card-sound" aria-hidden="true">
                      🔊
                    </span>
                  </button>
                ))}
              </div>
            </>
          )
        ) : (
          <div className="stats-list">
            {Object.entries(categoryLabels).map(([catKey, catName]) => {
              const st = categoryStats[catKey] ?? { attempted: 0, correct: 0 };
              const pct =
                st.attempted > 0 ? Math.round((st.correct / st.attempted) * 100) : 0;
              return (
                <div key={catKey} className="stat-row">
                  <div className="stat-row-top">
                    <span className="stat-cat-name">{catName}</span>
                    <span className="stat-cat-score">
                      {st.attempted > 0 ? `${st.correct}/${st.attempted} (${pct}%)` : 'Nowe'}
                    </span>
                  </div>
                  <div className="stat-bar-track">
                    <div
                      className="stat-bar-fill"
                      style={{ width: `${st.attempted > 0 ? Math.max(8, pct) : 0}%` }}
                    />
                  </div>
                </div>
              );
            })}
          </div>
        )}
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
