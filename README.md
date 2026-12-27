# resources

Self-hosted copies of interactive browser resources, served as static files by one nginx container.
Deployed on Coolify straight from this repo (Dockerfile build pack).

Each item lives in its own folder under `public/` and is served at `/<path>/`:

| Item          | Folder          | URL path  | Notes                                      |
|---------------|-----------------|-----------|--------------------------------------------|
| Track Lab     | `public/m/m1/`  | `/m/m1/`  | v0.5.2 unofficial build; leaderboards use an external backend |
| Block Stacker | `public/m/m2/`  | `/m/m2/`  | Emscripten wasm build                      |
| Type Drill    | `public/m/m3/`  | `/m/m3/`  | Impact.js build; regenerated EMP sound and music |
| Vector Fields | `public/m/m4/`  | `/m/m4/`  | classic vector-physics build               |
| Snow Drift    | `public/m/m5/`  | `/m/m5/`  | real-time 3D winter drift build; online extras (ranks, phone wheel) need the author's backend |

## Layout

```
public/<path>/     the items, one folder each (copied into the image as they are)
index.html, src/   the landing page (TypeScript, built with Vite)
tools/             helper scripts (not shipped in the image)
ignored/           scratch space, HAR captures, tarballs (git-ignored)
Dockerfile         builds the landing page, then nginx:alpine serves dist/
nginx.conf         static serving, gzip, caching, /healthz
```

## Adding an item

1. Capture it in Chrome/Edge: DevTools → Network → tick *Disable cache* → reload →
   use it for a bit → right-click → **Save all as HAR with content** → save into `ignored/`.
2. Find which host actually serves it:
   ```
   python tools/har_extract.py ignored/item.har --list
   ```
3. Extract only that host:
   ```
   python tools/har_extract.py ignored/item.har ignored/out --host some.host.io --flat
   ```
4. Move the folder that contains `index.html` to `public/m/<code>/`.
5. Make sure it uses relative paths (`src="webapp/x.js"`, not `src="/webapp/x.js"`),
   since every item is served from a subfolder.
6. Test locally:
   ```
   cd public
   python -m http.server 5173 --bind 127.0.0.1
   ```
   then open `http://127.0.0.1:5173/m/<code>/`.
7. Add an entry to `src/games.json` so it shows up on the landing page. Only `id`, `title` and `path` are required; `cover`, `tagline`, `tags` and `accent` are optional (they are described in `src/games.ts`). `path` can also be a full `https://` URL for something hosted somewhere else.
8. Commit and push. Coolify rebuilds on push.

## Offline download

`npm run build` also writes `dist/resources-offline.zip`: every item in `public/`, usable by
unzipping and double-clicking `index.html` (no server, no internet). The landing page links
to it, and `.github/workflows/offline-release.yml` publishes it as the `offline` GitHub
release on every push to master.

How it works: `vite build --mode offline` builds a landing page that runs from `file://`
into `dist-offline/games/`, then `tools/offline.mjs` embeds each item's files into an
`offline.js` that `tools/offline-shim.js` serves to it in place of fetch/XHR/workers,
which browsers block on `file://`. Online-only features (Track Lab leaderboards) don't work offline.

## Local Docker test

```
docker build -t resources .
docker run --rm -p 127.0.0.1:5173:80 resources
```

## Notes

- Keep files under 100 MB each (GitHub's hard limit). For anything bigger, use Git LFS.
- These items belong to their original creators. Keep the repo private.

## Landing page

`index.html` plus `src/`, written in TypeScript and built by [Vite](https://vite.dev). Animation is [GSAP](https://gsap.com). You need Node 22.18 or newer.

```
npm install        once
npm run dev        work on the landing page with live reload
npm run build      type-check, then write the finished site to dist/
npm run preview    serve dist/ exactly as nginx will (use this to click through to the items)
npm test           check the code that turns games.json into HTML
```

| File              | What it does                                                        |
|-------------------|---------------------------------------------------------------------|
| `index.html`      | the page; `<!--items-->` is replaced by the item list at build time |
| `src/games.json`  | the list of items                                                   |
| `src/games.ts`    | turns that list into HTML                                           |
| `src/style.css`   | how it looks                                                        |
| `src/main.ts`     | everything that moves                                               |
| `vite.config.ts`  | wires `games.json` into `index.html`                                |

In `npm run dev` the links to the items open the landing page again, because the dev server does not serve `public/<path>/index.html` for a folder URL. `npm run preview` and the real site do.

Built files get a new name whenever they change, so there are no `?v=` numbers to bump any more.
