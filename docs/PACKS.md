# Packs

A pack is one more game for Dexter: a ROM hack's whole data set in a single file, made and published by whoever
wants to, outside this repository. Dexter loads it from a file on the device or from a link, keeps it on the
device, and shows it in the game picker under **Packs**.

To make one, start from [dexter-pack-template](https://github.com/dexter-db/dexter-pack-template): you write
what the hack changes, by name, in a few JSON files, and its build makes the pack, checks it and publishes a page
for it. It has the description of every data file (`docs/FORMAT.md` there) and a skill for agents.
[dexter-pack-unbound](https://github.com/dexter-db/dexter-pack-unbound) is the first real pack, for Pokémon
Unbound; it reads its engine's sources directly.

## Using one

Menu → **Packs** → **Add file** (a `.dexpack` on the device) or paste a link and **Add link**, then **Use**. A link
has to be `https` and readable from a web page: a file in a public GitHub repository works (the page link is
turned into the raw one), a release download does not. A pack added from a link has an **Update** button in that list, which
fetches it again; adding a pack that is already there replaces it too. **Official games** in the same list, or in the game picker, goes back.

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
 "calc": true,                  whether the damage calculator applies, with `gen`'s rules
 "mech": ["z", "max"],           optional: which of Z-Moves, Dynamax and Terastallizing it has ("z", "max",
                                "tera"); without it, the one its generation had
 "catch": "cfru",               the catch calculator: false (none), true (the official rules of `gen`),
                                or an engine's own capture routine by name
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

## Catch rules

A hack catches the way its engine does, which is often not the way any official game does. `catch` names the
routine. The ones the app has (`catchBalls`, where each is described with its source):

- `"cfru"`: the Complete Fire Red Upgrade engine (Pokémon Unbound, Radical Red and others), read from its
  `src/catching.c`. Gen III's formula and shake check with today's balls, Gen VIII's low-level bonus, a penalty
  for Pokémon above your own's level until the game is cleared, and its own critical capture.

A new engine needs its routine added there, with worked cases in `scripts/check_catch.mjs`.

## The damage calculator

`"calc": true` says the hack's battles follow the rules of the generation in `gen`, so the damage calculator
is offered, working from the pack's own numbers: every Pokémon's base stats, types and weight, and every move's
power, type, category and accuracy. `false` shows "No calculator".

- **`sd.json`** maps a Pokémon's id to its Pokémon Showdown id (`{"6": "charizard"}`), as Dexter's own does, for
  every Pokémon that has one. That is how a Pokémon keeps what the calculator knows about it by name (a signature
  item, Eviolite on one that still evolves). A Pokémon with no entry, or one the calculator doesn't have, is worked
  out from the pack's stats, types and weight alone.
- **`like`** on an ability in `meta.abil` is the id of the official ability it is a renamed copy of
  (`{"n": "Nine Lives", "like": 5}` is Sturdy). An ability the calculator doesn't have and that has no `like` is
  left out of the sum, and the side says "Not modelled".
- **Moves** the calculator has by name keep everything it knows about them (recoil, hits, the Z- and Max Move),
  with the pack's power, type and category. A move of the hack's own does damage from its power, type, category
  and flags (`fl`); nothing else it does is worked out, it has no Z- or Max Move, and its row says "Effects not
  modelled".
- **Not from the pack:** what an official ability, item or move does is the calculator's, by name. A hack that
  changes one of those without renaming it is not followed. A pack gets its generation's
  mechanic (Z-Moves in Gen VII, Dynamax in Gen VIII, Terastallizing in Gen IX) unless `mech` lists the ones it has.

## In the code

`PACK_ID`, `store.key`, `packOp`, `packAdd`, `packDel` and `packUse` near the top of the script; the Packs rows in
`openMenu` and `openGames`; and the lines after the data arrives that pick the pack's game and switch the
calculators off for it. Switching data starts the page again (`packUse`, written over itself as Update does):
nothing in memory is carried across.
