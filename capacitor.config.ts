import type { CapacitorConfig } from '@capacitor/cli';

const config: CapacitorConfig = {
  appId: 'pl.fenek.pokemontrener',
  appName: 'Fenek Pokémon',
  webDir: 'dist',
  android: {
    allowMixedContent: false,
    backgroundColor: '#FFFBEB',
  },
  server: {
    androidScheme: 'https',
  },
};

export default config;
