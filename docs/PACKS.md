# Packs

A pack is one more game for Dexter: a ROM hack's whole data set in a single file, made and published by whoever
wants to, outside this repository. Dexter loads it from a file on the device or from a link, keeps it on the
device, and shows it in the game picker under **Packs**.

[dexter-pack-unbound](https://github.com/dexter-db/dexter-pack-unbound) is the reference: a pack for Pokémon
Unbound, the scripts that build it, a checker any pack can be run through, and the description of every data
file (`docs/FORMAT.md` there). Start a pack for another hack from a copy of it.

## Using one

Menu → **Packs** → **Add file** (a `.dexpack` on the device) or paste a link and **Add link**, then **Use**. A link
has to be `https` and readable from a web page: a file in a public GitHub repository works (the page link is
turned into the raw one), a release download does not. Adding a pack that is already there replaces it, which
is how a pack is updated. **Official games** in the same list, or in the game picker, goes back.

A pack's own page can send people straight in: `https://dexter-db.github.io/?pack=<link, URL-encoded>` opens Dexter,
shows the link and asks; **Add** fetches it, adds it and switches to it (`packAsk`).

A pack is kept in the browser's IndexedDB (`dexter-packs`), apart from the offline file cache, so Update and
Reset leave it alone. Removing it takes its data away but not what was saved while using it.

## What a pack is

With a pack in use, every `data/<name>.json` the app asks for is answered from the pack (`getJSON`), never from
the official files. So a pack is a complete stand-in for `site/data/`, describing one game, in the same shapes
`scripts/build_data.py` writes. A file it leaves out is simply missing, which the app already allows for
`avail`, `hm`, `npcs`, `items` and `text`. `index`, `meta`, `moves` and `chains` are required.

The file is one JSON object, gzipped or not:

```
{"dexpack": 1,                  format version
 "id": "unbound",               a-z, 0-9 and -, at most 32; adding the same id again replaces it
 "name": "Pokémon Unbound",
 "short": "Unb",                on the game button
 "version": "2.1.1.1",          the hack's version the data is for
 "built": "2026-12-30",
 "vg": 1001,                    the game's id in the data (meta.vgs has this one game); 1000 and up
 "gen": 8,                      whose rules it follows
 "calc": false, "catch": false, whether the damage and catch calculators apply
 "credits": [{"what": "", "who": "", "url": "", "terms": ""}],   shown under About
 "files": {"index.json": …, "meta.json": …, "moves.json": …, "chains.json": …, "p0.json": …}}
```

- **Ids.** Whatever exists in the official games keeps its PokéAPI id, so sprites, links and the app's own rules
  (an ability's effect on matchups, say) go on working. Whatever the hack adds takes an id of 200000 or more.
- **Pictures** are not in a pack yet. A Pokémon or item uses Dexter's sprite slot (`x`) for the same id.
- **Text** is plain text. The app shows it escaped, and `packAdd` swaps `<` and `>` out when a pack is taken in.
- **Saved state** (the picked game, calculator settings, history) is kept per pack, under `pdex.pk.<id>.…`.
  Text size, theme and the update stamps are the app's own (`OWN`).
- **Teams are one list** for the official games and every pack. A team keeps the game it was made for; where the
  data in use doesn't have that game, it is worked out for the game picked here and says "made for …"
  (`teamVg`, `teamFrom`). A member or move the data in use doesn't have is hidden, not deleted.

## In the code

`PACK_ID`, `store.key`, `packOp`, `packAdd`, `packDel` and `packUse` near the top of the script; the Packs rows in
`openMenu` and `openGames`; and the lines after the data arrives that pick the pack's game and switch the
calculators off for it. Switching data starts the page again (`packUse`, written over itself as Update does):
nothing in memory is carried across.
