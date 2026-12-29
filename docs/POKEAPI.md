# Working with PokéAPI

Dexter gets all of its Pokémon data from [PokéAPI](https://pokeapi.co), a free,
community-maintained Pokémon database. This page explains how Dexter uses it,
what PokéAPI asks of projects like this one, and how to update or fix the data.

## Dexter doesn't call the API

PokéAPI has two parts: a public REST API at `pokeapi.co/api/v2/`, and the open
data behind it, published on GitHub. **Dexter only uses the GitHub data.** It
downloads the data once per build and serves its own copy, so a visitor's browser
never contacts PokéAPI.

Why it works this way:

- **PokéAPI's fair use policy.** The API is free and run on donations. Its
  [documentation](https://pokeapi.co/docs/v2) asks every consumer to cache
  resources locally and limit how often it makes requests, and it permanently
  bans IP addresses that don't follow the policy. A website where every visitor
  hits the API would go against the spirit of that policy. Dexter makes no API
  requests at all.
- **Speed and offline use.** A Pokémon page needs one small JSON file instead of
  dozens of API calls, and the installed app can work with no signal.
- **Stability.** If PokéAPI is down or changes something, the live site keeps
  working on its last good build.

## Sources

| Repository | What Dexter takes | How it's downloaded |
|---|---|---|
| [PokeAPI/pokeapi](https://github.com/PokeAPI/pokeapi) | `data/v2/csv/*.csv`, the full database as CSV files (~60 MB) | Sparse, shallow clone |
| [PokeAPI/sprites](https://github.com/PokeAPI/sprites) | `sprites/pokemon/*.png` and `sprites/pokemon/shiny/*.png`, the 96×96 game sprites, and `sprites/items/*.png`, the item icons | Sparse, shallow, blob-filtered clone (the full repository is several GB) |
| [smogon/pokemon-showdown](https://github.com/smogon/pokemon-showdown) | `data/moves.ts`, for move flags and effect filters only (see below) | Sparse, shallow, blob-filtered clone |

`scripts/fetch_sources.sh` makes the clones. The build records the exact
commit it used from each repository in `site/data/meta.json`:

```json
"src": {"pokeapi": "de6760b…", "sprites": "c0542f7…", "showdown": "74a9e01…", "built": "2026-11-29"}
```

### CSV tables used

`abilities`, `ability_flavor_text`, `ability_names`, `ability_prose`,
`egg_group_prose`, `encounter_methods`, `encounter_slots`, `encounters`,
`evolution_trigger_prose`, `experience`, `growth_rate_prose`,
`item_categories`, `item_category_prose`, `item_flavor_text`,
`item_fling_effect_prose`, `item_game_indices`, `item_names`,
`item_pocket_names`, `item_prose`, `items`, `location_area_prose`, `location_areas`, `location_names`, `machines`,
`move_effect_prose`, `move_flavor_text`, `move_meta`, `move_names`,
`move_target_prose`, `moves`, `nature_names`, `natures`, `pokedex_prose`, `pokemon`, `pokemon_abilities`,
`pokemon_abilities_past`,
`pokedex_version_groups`, `pokemon_dex_numbers`, `pokemon_egg_groups`, `pokemon_evolution`,
`pokemon_form_names`, `pokemon_forms`, `pokemon_items`,
`pokemon_move_method_prose`, `pokemon_moves`, `pokemon_species`,
`pokemon_species_flavor_text`, `pokemon_species_names`, `pokemon_stats`,
`pokemon_types`, `pokemon_types_past`, `region_names`, `type_efficacy`,
`type_efficacy_past`, `type_names`, `version_groups`, `version_names`,
`versions`.

### Move flags come from Pokémon Showdown

PokéAPI's `move_flag_map` and `move_meta` tables have nothing for Legends:
Arceus or Generation IX moves, and no slicing or wind flag at all. So the
build reads each move's flags, and whether it hits several times, drains,
has recoil, can flinch or has a raised critical-hit rate, from Showdown's
`data/moves.ts` (`FLAGS` and `FX` in `build_data.py`). Moves are matched by
name, then by number. These are the newest games' values: a flag that was
different in an older game isn't recorded. The build stops if the file can't
be read the way it expects, so a format change there fails loudly like one in
PokéAPI would. Showdown changes almost daily, so the weekly job doesn't watch
it: its move table is picked up whenever a build runs.

### The damage calculator

`site/vendor/calc.min.js` and `calc-data.min.js` are the two browser files
from the [@smogon/calc](https://www.npmjs.com/package/@smogon/calc) npm
package (`dist/production.min.js` and `dist/data/production.min.js`),
version 0.12.0, unchanged. They carry their own copy of every generation's
Pokémon, moves, items and abilities, so the calculator's numbers don't come
from PokéAPI. The build only has to say which of its Pokémon each of
Dexter's is: `data/sd.json`, worked out from PokéAPI's identifiers and
Showdown's `data/pokedex.ts` (`SD_FORMS` in `build_data.py` holds the
exceptions). Moves, abilities and items are matched by name in the app.

To update the library: replace the two files from a newer release, raise
`FORMAT` in `build_data.py` so installed copies fetch them again, rebuild,
and run `node scripts/check_calc.mjs`, which lists anything in Dexter's
data the calculator doesn't know. The weekly job doesn't do this.

Text comes from the English rows (`local_language_id` 9). Names in other
languages come from `pokemon_species_names`.

## What the build produces

`scripts/build_data.py` turns about 75 MB of CSVs and sprites into about 27 MB of
files the app loads as needed:

| File | Contents | When the app loads it |
|---|---|---|
| `data/index.json` | Every Pokémon and form: number, name, types, base stats, abilities, sprite position | On start (lists, search) |
| `data/meta.json` | Types, games, each game's regional dexes (`dx`), type chart (with older-generation exceptions), abilities, source commits | On start |
| `data/moves.json` | Every move: type, category, power, accuracy, PP, priority, effect, flags (`fl`) and effect filters (`k`), both as bit sets | On start |
| `data/chains.json` | Evolution trees with conditions written out ("Use Thunder Stone") | On start |
| `data/p<N>.json` | Full details for 16 species and their forms: Pokédex entries, moves per game, encounters per version, held items, and more | When you open one of those Pokémon |
| `data/avail.json` | For each game version, the Pokémon with a recorded encounter (and which of those are only gifts or trades); for each game, the Pokémon that exist in it; legendary, mythical and baby species | On start (list filters) |
| `data/hm.json` | Each game's HMs and the moves they teach | On start (team builder) |
| `data/items.json` | Every item: category, first generation, the Gen III to VII games it is in, cost, newest in-game description, effect, Fling power, the move a TM teaches in each game, wild holders per game, and the Pokémon it evolves | In the background after start (Items tab, search) |
| `data/learn.json` | For each move, which Pokémon learn it and in which generations | When you open a move |
| `data/l<game>.json` | One game's learn index: for each move, the Pokémon that learn it there and how (level-up, egg, tutor, machine and so on), packed as runs of rows in `index.json`. The format is described where `build_data.py` writes it | When a move filter is used on the Pokémon list with that game picked |
| `data/npcs.json` | Move tutors, in-game trades, gift Pokémon and shops, from the per-game files in `scripts/npcs/` (not PokéAPI): game, place, conditions, and what each deals in. The build checks it against PokéAPI's tutor moves and gift / trade encounters for the game | At startup |
| `data/breed.json` | Each species' egg groups and gender rate | When *Breed* is tapped on an egg move |
| `data/sd.json` | Each Pokémon's Pokémon Showdown id, which is how the damage calculator knows it | When the damage calculator opens |
| `data/files.json` | List of every data and image file | For "Save everything for offline" |
| `img/n<N>.png`, `img/s<N>.png` | Sprite sheets, 100 sprites each (normal / shiny) | As sprites appear on screen |
| `img/i<N>.png` | Item icon sheets, 400 icons each on 64 px cells; items with the same picture share a cell | As icons appear on screen |

The build also rewrites the cache name in `site/sw.js`, so installed copies
throw away their old data and download the new files. The name includes
`FORMAT` from `build_data.py`; raise that number whenever the shape of the
data files changes.

## Updates

### Automatic

[`.github/workflows/update-data.yml`](../.github/workflows/update-data.yml)
runs every Monday:

1. `git ls-remote` checks the latest commit of both PokéAPI repositories, which
   costs almost nothing. If they match `src` in `meta.json`, the job stops.
2. Otherwise it fetches the sources, rebuilds, and commits `site/` if anything
   changed.
3. It then calls the deploy workflow to publish the new build.

**If PokéAPI changes its data format** (renames a CSV column, say), the build
fails with an error. Nothing is committed, the live site keeps its previous
data, and GitHub emails you about the failed run. Fix `build_data.py`, then run
the workflow by hand.

### Manual

- **From GitHub:** go to Actions → Update Pokémon data → Run workflow. Tick
  *force* to rebuild even when PokéAPI hasn't changed (for example after
  editing `build_data.py`).
- **Locally:**

  ```sh
  pip install -r scripts/requirements.txt
  scripts/fetch_sources.sh            # clones into .sources/ (git-ignored)
  python scripts/build_data.py --pokeapi .sources/pokeapi --sprites .sources/sprites --out site
  git add site && git commit -m "Update Pokémon data" && git push
  ```

### Pinning a version

To build from a specific PokéAPI commit instead of the latest, check it out
after fetching (unshallow first if it's older than the tip):

```sh
git -C .sources/pokeapi fetch --depth 1 origin <commit>
git -C .sources/pokeapi checkout <commit>
```

## Data quality

Dexter shows PokéAPI's data as-is. Some gaps are upstream: encounter data is
missing or partial for some games, and the newest games fill in over time.
PokéAPI has no list of each game's items. The nearest thing is which games an
item has a description in, and the build uses that for Ruby / Sapphire to
Ultra Sun / Ultra Moon (`ITEM_VGS` in `build_data.py`). Earlier games have no
descriptions, and from Let's Go on they come from the games' text files, which
still carry items those games don't have, so for those the app goes by the
generation an item first appeared in. TMs, HMs and TRs follow each game's own
list everywhere. Effect write-ups exist for
under half the items, mostly older ones, and wild held items are only recorded
up to Ultra Sun / Ultra Moon. If
something is wrong, check it on the API (for example
`https://pokeapi.co/api/v2/pokemon-species/179`). If the API has the same
mistake, report it or send a fix to
[PokeAPI/pokeapi](https://github.com/PokeAPI/pokeapi/issues); the next weekly
build picks it up. If only Dexter is wrong, it's a bug in `build_data.py` or
the app.

## License obligations

- **@smogon/calc:** MIT. Its licence is in `site/vendor/CALC-LICENSE.txt`
  and noted in [THIRD_PARTY_NOTICES.md](../THIRD_PARTY_NOTICES.md).
- **Pokémon Showdown data:** MIT. Its copyright and permission notice are in
  [THIRD_PARTY_NOTICES.md](../THIRD_PARTY_NOTICES.md).
- **PokéAPI data:** under PokéAPI's BSD-style license, Dexter keeps
  PokéAPI's copyright notice, conditions and disclaimer in
  [THIRD_PARTY_NOTICES.md](../THIRD_PARTY_NOTICES.md), and doesn't use
  PokéAPI's name to suggest it endorses Dexter.
- **Sprites:** PokéAPI's sprite repository is released under CC0, but it also
  states that the images are copyright The Pokémon Company. CC0 can't give
  away rights PokéAPI doesn't hold.
- **Pokémon itself:** names, sprites and Pokédex text belong to Nintendo,
  Creatures, GAME FREAK and The Pokémon Company. Dexter relies on their
  tolerance of free, non-commercial fan references. Keep it free of ads and
  payments, and don't use their logos or the word "Pokédex" in its branding.
