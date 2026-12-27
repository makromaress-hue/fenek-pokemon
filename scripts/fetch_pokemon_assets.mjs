#!/usr/bin/env node
/**
 * Fetches official high-res artwork (PNG) and authentic cries (.ogg)
 * from PokéAPI for all 151 Generation 1 Pokémon and stores them locally
 * under public/pokemon/ along with public/pokemon/pokemon.json for instant offline use.
 */

import fs from 'node:fs/promises';
import path from 'node:path';
import { execFile } from 'node:child_process';
import { promisify } from 'node:util';

const execFileAsync = promisify(execFile);

const TOTAL_POKEMON = 151;
const CONCURRENCY = 12;
const OUT_DIR = path.resolve(process.cwd(), 'public/pokemon');
const IMG_DIR = path.join(OUT_DIR, 'images');
const CRY_DIR = path.join(OUT_DIR, 'cries');

const TYPE_PL = {
  normal: 'Normalny',
  fire: 'Ognisty',
  water: 'Wodny',
  electric: 'Elektryczny',
  grass: 'Trawiasty',
  ice: 'Lodowy',
  fighting: 'Walczący',
  poison: 'Trujący',
  ground: 'Ziemny',
  flying: 'Latający',
  psychic: 'Psychiczny',
  bug: 'Robaczy',
  rock: 'Kamienny',
  ghost: 'Duch',
  dragon: 'Smoczy',
  dark: 'Mroczny',
  steel: 'Stalowy',
  fairy: 'Baśniowy',
};

const TYPE_COLORS = {
  normal: ['#F1F5F9', '#64748B'],
  fire: ['#FFEDD5', '#EA580C'],
  water: ['#DBEAFE', '#2563EB'],
  electric: ['#FEF9C3', '#CA8A04'],
  grass: ['#DCFCE7', '#16A34A'],
  ice: ['#CFFAFE', '#0891B2'],
  fighting: ['#FEE2E2', '#DC2626'],
  poison: ['#F3E8FF', '#9333EA'],
  ground: ['#FEF3C7', '#B45309'],
  flying: ['#E0F2FE', '#0284C7'],
  psychic: ['#FCE7F3', '#DB2777'],
  bug: ['#ECFCCB', '#65A30D'],
  rock: ['#E7E5E4', '#78716C'],
  ghost: ['#EDE9FE', '#6D28D9'],
  dragon: ['#E0E7FF', '#4338CA'],
  dark: ['#E2E8F0', '#334155'],
  steel: ['#F1F5F9', '#475569'],
  fairy: ['#FCE7F3', '#EC4899'],
};

function formatDisplayName(slug) {
  if (slug === 'nidoran-f') return 'Nidoran♀';
  if (slug === 'nidoran-m') return 'Nidoran♂';
  if (slug === 'mr-mime') return 'Mr. Mime';
  if (slug === 'farfetchd') return "Farfetch'd";
  return slug
    .split('-')
    .map((p) => p.charAt(0).toUpperCase() + p.slice(1))
    .join(' ');
}

async function fetchWithRetry(url, retries = 3) {
  for (let attempt = 1; attempt <= retries; attempt++) {
    try {
      const res = await fetch(url, {
        headers: { 'User-Agent': 'FenekPokemonTrainer/1.0' },
      });
      if (!res.ok) throw new Error(`HTTP ${res.status} for ${url}`);
      return res;
    } catch (err) {
      if (attempt === retries) throw err;
      await new Promise((r) => setTimeout(r, 400 * attempt));
    }
  }
}

async function hasFfmpeg() {
  try {
    await execFileAsync('ffmpeg', ['-version']);
    return true;
  } catch {
    return false;
  }
}

async function processPokemon(id, enableMp3) {
  const res = await fetchWithRetry(`https://pokeapi.co/api/v2/pokemon/${id}`);
  const data = await res.json();

  const imgUrl =
    data.sprites?.other?.['official-artwork']?.front_default ||
    `https://raw.githubusercontent.com/PokeAPI/sprites/master/sprites/pokemon/other/official-artwork/${id}.png`;
  const cryUrl =
    data.cries?.latest ||
    `https://raw.githubusercontent.com/PokeAPI/cries/main/cries/pokemon/latest/${id}.ogg`;

  const imgFile = `${id}.png`;
  const cryFile = `${id}.ogg`;
  const mp3File = `${id}.mp3`;
  const imgPath = path.join(IMG_DIR, imgFile);
  const cryPath = path.join(CRY_DIR, cryFile);
  const mp3Path = path.join(CRY_DIR, mp3File);

  // Download image if missing
  try {
    await fs.access(imgPath);
  } catch {
    const imgRes = await fetchWithRetry(imgUrl);
    const buf = Buffer.from(await imgRes.arrayBuffer());
    await fs.writeFile(imgPath, buf);
  }

  // Download cry (.ogg) if missing
  try {
    await fs.access(cryPath);
  } catch {
    const cryRes = await fetchWithRetry(cryUrl);
    const buf = Buffer.from(await cryRes.arrayBuffer());
    await fs.writeFile(cryPath, buf);
  }

  let hasMp3 = false;
  if (enableMp3) {
    try {
      await fs.access(mp3Path);
      hasMp3 = true;
    } catch {
      try {
        await execFileAsync('ffmpeg', [
          '-y',
          '-loglevel',
          'error',
          '-i',
          cryPath,
          '-codec:a',
          'libmp3lame',
          '-b:a',
          '64k',
          mp3Path,
        ]);
        hasMp3 = true;
      } catch {
        hasMp3 = false;
      }
    }
  }

  const primaryType = data.types?.[0]?.type?.name || 'normal';
  const [bgLight, accent] = TYPE_COLORS[primaryType] || TYPE_COLORS.normal;

  return {
    id,
    slug: data.name,
    name: formatDisplayName(data.name),
    type: primaryType,
    typePl: TYPE_PL[primaryType] || primaryType,
    bgLight,
    accent,
    image: `/pokemon/images/${imgFile}`,
    cryOgg: `/pokemon/cries/${cryFile}`,
    cryMp3: hasMp3 ? `/pokemon/cries/${mp3File}` : null,
  };
}

async function main() {
  await fs.mkdir(IMG_DIR, { recursive: true });
  await fs.mkdir(CRY_DIR, { recursive: true });

  const enableMp3 = await hasFfmpeg();
  console.log(
    `Fetching ${TOTAL_POKEMON} Gen 1 Pokémon assets (ffmpeg mp3 fallback: ${enableMp3})...`
  );

  const ids = Array.from({ length: TOTAL_POKEMON }, (_, i) => i + 1);
  const results = new Array(TOTAL_POKEMON);
  let completed = 0;

  async function worker() {
    while (ids.length > 0) {
      const id = ids.shift();
      const item = await processPokemon(id, enableMp3);
      results[id - 1] = item;
      completed++;
      if (completed % 25 === 0 || completed === TOTAL_POKEMON) {
        console.log(`  Downloaded ${completed}/${TOTAL_POKEMON}...`);
      }
    }
  }

  await Promise.all(Array.from({ length: CONCURRENCY }, () => worker()));

  const indexPath = path.join(OUT_DIR, 'pokemon.json');
  await fs.writeFile(indexPath, JSON.stringify(results, null, 2), 'utf-8');
  console.log(`Saved ${results.length} Pokémon to ${indexPath}`);
}

main().catch((err) => {
  console.error(err);
  process.exit(1);
});
