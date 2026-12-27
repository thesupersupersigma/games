#!/usr/bin/env python3
"""Patch the raw Rave34 copy in public/m/m5/ so it runs from a subfolder on any host.

Two groups of edits, nothing else:
  1. root-relative URLs ("/assets/...", "/snd/...", "/hint/...", "/track.m4a", "/sw.js") -> relative
  2. the "official host" checks (rave34.com / minus34.vercel.app / localhost:port) -> pass everywhere,
     so the copy overlay / throw Error("minus34") don't fire on our host or from file://
"""
import pathlib
import sys

root = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else "public/m/m5")


def patch(rel, pairs):
    p = root / rel
    s = p.read_bytes().decode("utf-8")
    for old, new, count in pairs:
        n = s.count(old)
        if n != count:
            raise SystemExit(f"{rel}: expected {count}x {old!r}, found {n}")
        s = s.replace(old, new)
    p.write_bytes(s.encode("utf-8"))
    print(f"patched {rel}")


html_pairs = [
    # --- relative paths ---
    ('href="/apple-touch-icon.png"', 'href="apple-touch-icon.png"', 1),
    ("""'script[src*="/assets/"]'""", """'script[src*="assets/"]'""", 1),
    ('"/assets/', '"assets/', 10),    # m34Keep must (4), boot G/ne/q (4), 2x <script type="m34" src>
    ('"/snd/', '"snd/', 12),          # m34Keep (1 must + 11 rest)
    ('"/hint/', '"hint/', 5),         # boot H (3), boot intro files (2)
    ('"/track.m4a', '"track.m4a', 3), # m34Keep track (1), SW inline (2)
    ('`/snd/${b}.`', '`snd/${b}.`', 1),
    ('l.register("/sw.js"', 'l.register("sw.js"', 1),
    ('fetch("/api/stats?op=beat"', 'fetch("api/stats?op=beat"', 1),
    # --- copy overlay on non-official hosts: drop the m34Copy("rave34.com") call ---
    ('||u(l([80,67,84,71,17,22,12,65,77,79]))', '', 1),
]
patch("index.html", html_pairs)

for f in ["gpu-7JlyFQyOEu.js", "game-RgAQSzxDvl.js", "shade-c5H2tGnIJx.js", "far-AglgXnRDpH.js"]:
    patch(f"assets/{f}", [('throw Error("minus34")', 'void 0', 1)])

patch("assets/game-RgAQSzxDvl.js", [
    # $s(): host allow-list used when starting a drive; always true
    ('$s=()=>{const g=location.hostname;return[[80,67,84,71,17,22,12,65,77,79],[79,75,76,87,81,17,22,12,84,71,80,65,71,78,12,67,82,82]].some(p=>er(p)===g)||location.port&&/^(10|127|192\\.168|172\\.(1[6-9]|2\\d|3[01]))\\.[\\d.]+$|^\\[::1]$|(^|\\.)local(host)?$/.test(g)&&!(/^(127|\\[)|t$/.test(g)&&/^iP|Linux a/.test(navigator.platform))}',
     '$s=()=>!0', 1),
    # phone hint media base: "/" + "hint/..." was root-relative; empty base makes it relative
    ('p=globalThis.m34HintBase??(/^https?:$/.test(location.protocol)?"/":g)', 'p=globalThis.m34HintBase??""', 1),
])

patch("manifest.webmanifest", [
    ('"id": "/"', '"id": "./"', 1),
    ('"start_url": "/"', '"start_url": "./"', 1),
    ('"scope": "/"', '"scope": "./"', 1),
])
