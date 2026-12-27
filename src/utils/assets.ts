/**
 * Resolves public asset paths cleanly against Vite's BASE_URL so assets work
 * identically at `/`, GitHub Pages `/fenek-pokemon/`, and Capacitor Android.
 */
export function assetUrl(relativePath: string): string {
  const base = import.meta.env.BASE_URL || '/';
  const normalizedBase = base.endsWith('/') ? base : `${base}/`;
  const cleanPath = relativePath.replace(/^\/+/, '');
  return `${normalizedBase}${cleanPath}`;
}
