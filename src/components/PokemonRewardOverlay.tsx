import { useEffect, useState } from 'react';
import type { Pokemon } from '../types';
import { assetUrl } from '../utils/assets';
import { playPokemonCry } from '../utils/audio';

interface PokemonRewardOverlayProps {
  pokemon: Pokemon;
  streak: number;
  ownedCount: number;
  onContinue: () => void;
}

export function PokemonRewardOverlay({
  pokemon,
  streak,
  ownedCount,
  onContinue,
}: PokemonRewardOverlayProps) {
  const [isPlaying, setIsPlaying] = useState(true);

  useEffect(() => {
    const timer = window.setTimeout(() => setIsPlaying(false), 1100);
    return () => window.clearTimeout(timer);
  }, [pokemon.id]);

  const handleReplayCry = () => {
    setIsPlaying(true);
    playPokemonCry(pokemon).finally(() => {
      window.setTimeout(() => setIsPlaying(false), 900);
    });
  };

  return (
    <div
      id="pokemon-reward-overlay"
      className="reward-overlay"
      role="dialog"
      aria-modal="true"
      aria-label={`Złapano Pokémona ${pokemon.name}`}
      style={
        {
          '--poke-bg': pokemon.bgLight,
          '--poke-accent': pokemon.accent,
        } as React.CSSProperties
      }
    >
      <div className="reward-rays" aria-hidden="true" />
      <div className="reward-content">
        <div className="reward-top-badges">
          <span className="reward-pill reward-pill--caught">
            Brawo! Złapano Pokémona!
          </span>
          <span className="reward-pill reward-pill--streak">
            🔥 Seria: {streak}
          </span>
        </div>

        <div className="reward-hero">
          <div className="reward-glow" aria-hidden="true" />
          <img
            src={assetUrl(pokemon.image)}
            alt={pokemon.name}
            className={`reward-artwork ${isPlaying ? 'reward-artwork--bounce' : ''}`}
            draggable={false}
          />
        </div>

        <div className="reward-info">
          <div className="reward-meta-row">
            <span className="reward-dex-num">
              #{String(pokemon.id).padStart(3, '0')}
            </span>
            <span className="reward-type-chip">{pokemon.typePl}</span>
          </div>
          <h2 className="reward-name">{pokemon.name}</h2>
          <p className="reward-collection-note">
            Masz już <strong>{ownedCount}</strong>{' '}
            {ownedCount === 1
              ? 'Pokémona'
              : ownedCount >= 2 && ownedCount <= 4
                ? 'Pokémony'
                : 'Pokémonów'}
            !
          </p>
        </div>

        <div className="reward-actions">
          <button
            id="btn-replay-cry"
            type="button"
            className={`btn-cry-replay ${isPlaying ? 'btn-cry-replay--active' : ''}`}
            onClick={handleReplayCry}
            aria-label={`Odtwórz odgłos ${pokemon.name}`}
          >
            <svg viewBox="0 0 24 24" width="26" height="26" fill="none" stroke="currentColor" strokeWidth="2.5" strokeLinecap="round" strokeLinejoin="round">
              <polygon points="11 5 6 9 2 9 2 15 6 15 11 19 11 5" fill="currentColor" />
              <path d="M15.54 8.46a5 5 0 0 1 0 7.07" />
              <path d="M19.07 4.93a10 10 0 0 1 0 14.14" />
            </svg>
            <span>Posłuchaj odgłosu</span>
          </button>

          <button
            id="btn-reward-continue"
            type="button"
            className="btn-primary-giant"
            onClick={onContinue}
          >
            Gram dalej!
          </button>
        </div>
      </div>
    </div>
  );
}
