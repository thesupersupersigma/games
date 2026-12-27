import { defineConfig } from 'vite';
import catalogue from './src/games.json' with { type: 'json' };
import { renderGames } from './src/games.ts';

// URL paths of the items kept in public/ (e.g. "/m/m5/"). The dev server uses these to
// serve a folder's own index.html, the way nginx and `npm run preview` do.
const folderPaths = new Set(
  catalogue.filter((g) => !/^https?:/i.test(g.path)).map((g) => `/${g.path.replace(/^\/+/, '')}`),
);

// `vite build --mode offline` builds the landing page of the offline download
// (finished by tools/offline.mjs). It has to work from file://, so: only the items in
// public/, linked to their index.html (file:// has no folder index), and a classic
// script, because browsers won't load module scripts from disk.
export default defineConfig(({ mode }) => {
  const offline = mode === 'offline';
  const games = offline
    ? catalogue.filter((g) => !/^https?:/i.test(g.path)).map((g) => ({ ...g, path: `${g.path}index.html` }))
    : catalogue;
  const count = `${games.length} item${games.length === 1 ? '' : 's'}`;
  const download = offline
    ? ''
    : ' <a href="resources-offline.zip" download>Download them all</a> to use offline: unzip, then open index.html.';

  return {
    base: './',
    build: offline ? { outDir: 'dist-offline/games', cssCodeSplit: false, rolldownOptions: { output: { format: 'iife' } } } : {},
    plugins: [
      {
        name: 'folder-index',
        // `vite dev` answers folder URLs like /m/m5/ with the landing page (history fallback);
        // point them at the folder's own index.html instead, like nginx and `vite preview` do.
        configureServer(server) {
          server.middlewares.use((req: { url?: string }, _res: unknown, next: () => void) => {
            const url = req.url ?? '';
            const q = url.indexOf('?');
            const path = q === -1 ? url : url.slice(0, q);
            if (folderPaths.has(path)) req.url = `${path}index.html${q === -1 ? '' : url.slice(q)}`;
            next();
          });
        },
      },
      {
        name: 'games-html',
        // Fills the <!--items-->, <!--count--> and <!--download--> placeholders in index.html.
        transformIndexHtml: (html) =>
          html
            .replace('<!--items-->', renderGames(games))
            .replaceAll('<!--count-->', count)
            .replace('<!--download-->', download),
      },
      offline && {
        name: 'classic-script',
        transformIndexHtml: {
          order: 'post',
          handler: (html) => html.replaceAll(' type="module"', ' defer').replaceAll(' crossorigin', ''),
        },
      },
    ],
  };
});
