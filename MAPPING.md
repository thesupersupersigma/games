# Naming / de-index note

This repo was scrubbed so the hosted site (served at `resources.thesupersupersigma.com`)
doesn't advertise what it is through page text, metadata, or URLs — the goal is to not trip
simple keyword-based content filters. Nothing about how it works changed; only names and
wording did.

**This file is a private reference. It is a `.md`, so `nginx.conf` returns 404 for it and it
is never served. Keep the repo private.**

## What the site calls itself now

| Before                         | After                              |
|--------------------------------|------------------------------------|
| "games" (title / headings)     | "resources"                        |
| "Play" button                  | "Open"                             |
| "Pick one for me"              | "Surprise me"                      |
| `games-offline.zip`            | `resources-offline.zip`            |
| page count "N games"           | "N items"                          |
| nav mark `tsss/games`          | `tsss/resources`                   |

## URL path / folder map

Folders under `public/` were renamed to opaque module codes under `public/m/`.
The real identity of each is recorded here only.

| Code (URL path) | Folder          | Real name  | Catalogue title |
|-----------------|-----------------|------------|-----------------|
| `/m/m1/`        | `public/m/m1/`  | PolyTrack  | Track Lab       |
| `/m/m2/`        | `public/m/m2/`  | Stacktris  | Block Stacker   |
| `/m/m3/`        | `public/m/m3/`  | ZType      | Type Drill      |
| `/m/m4/`        | `public/m/m4/`  | Asteroids  | Vector Fields   |
| `/m/m5/`        | `public/m/m5/`  | Rave34     | Snow Drift      |
| (external)      | —               | rustyAC    | rustyAC (hosted at rustyac.com) |

## What was intentionally NOT renamed, and why

- **Repo folder name (`games`)** and **npm package used to be `games`** — repo name left as-is
  by choice; `package.json` `name` is now `resources`. The repo is private, so its name isn't
  filter-visible.
- **Internal source files `src/games.json` and `src/games.ts`** — never served (only `dist/`
  ships), and renaming them means editing every `import`. Left as-is.
- **CSS/JS class names (`.game`, `.game-link`, `.game-title`, …)** and the TS interface `Game` —
  these never render as visible text and never appear in a URL, so a filter can't see them.
  Renaming them is high-churn for zero benefit. Left as-is.
- **`AGENTS.md`** — internal dev note, 404'd by nginx, full of real engine code
  (`gameOver()`, "game over" modes). Left as-is to stay technically correct.

## What this does and does NOT defeat

- **Helps against:** crude filters that match page text, `<title>`, meta description, OG tags,
  and URL slugs.
- **Does NOT defeat:** category-database filters (GoGuardian / Securly / Lightspeed / Cisco
  Umbrella / Fortinet, etc.) that classify the *domain or IP* regardless of wording; known-asset
  fingerprinting; or traffic-pattern analysis. If `resources.thesupersupersigma.com` has already
  been categorized, renaming won't move it.

## When adding a new item

Keep the convention: `public/m/<next-code>/`, a neutral `title`/`tagline` in `src/games.json`,
no words like "game", "play", "arcade", and add a row to this file's path map.
