# Dexter

**A fast, phone-first Pokémon reference that works offline.**

Every Pokémon, form, move, ability and item, with stats, type matchups,
evolutions, locations, Pokédex entries and full move lists for every game, in
an app you can install on your home screen.

**Open it:** <https://dexter-db.github.io>

![Dexter on a phone: a Pokémon page, its move list, search, and the type matchup tool](docs/img/screens.png)

---

## Features

- **Search everything at once.** Type a name, part of a name, a dex number or a
  Japanese name, and get Pokémon, moves, abilities and items together. Things you open
  from search are saved as recent searches on your device.
- **A full page for every Pokémon**, with a tab for each topic (tap a tab or
  swipe left and right):
  - **Basics:** sprites (tap the picture for the shiny one), national
    number and the chosen game's own dex number, gender ratio, height, weight, capture rate, egg
    groups and cycles, growth rate, EV yield and wild held items.
  - **Abilities**, including hidden ones.
  - **Base stats** with their total, the lowest and highest real stats
    at level 50 or 100, and a calculator for any level, nature, IVs and EVs.
    Or switch it to Stats and type the numbers from the game's summary screen:
    it works out IVs and EVs that give them, and shows every IV and EV that
    fits each one (just the IV, once you mark the Pokémon Untrained). The team builder and the
    damage calculator have the same switch. In Gen I and II games, where
    DVs and stat experience can't be seen, the stats are all you type.
  - **Damage taken** from every type, using the selected game's type chart
    (including Gen I–V differences and types that changed).
  - **Evolution chain**, with conditions written out, branches like Eevee's,
    and alternate forms (regional, Mega, Gigantamax and more).
  - **Locations and Pokédex entries** for every game.
  - **Moves** by level-up, TM/HM/TR, egg and tutor, for any game the Pokémon
    appears in. *Breed* beside an egg move lists the parents that can pass it
    on in that game, with the shortest chain when no parent learns it directly.
- **Pick your game**, from Red/Blue to Legends: Z-A and Pokémon Champions.
  Moves, locations, held items and type matchups follow your choice, and
  every list, search and type page shows only what is in that game. Values
  follow it too: a move's power, accuracy, PP, type, category and
  description, a Pokémon's types, abilities and base stats, and an ability's
  effect are shown as that game had them. Pick
  *All games* to browse everything.
- **Packs for ROM hacks:** add another game's data from a file or a link under *Packs* in the menu, and it
  joins the game picker with its own settings. Teams are shared between packs and the official games. The first is
  [Pokémon Unbound](https://dexter-db.github.io/dexter-pack-unbound/); [docs/PACKS.md](docs/PACKS.md) says how to make one.
- **Browse and filter:** open *Filters* on the Pokémon list to narrow it by one
  or two types, generation, evolution stage, legendary status and forms, then
  sort by any stat. The same sheet finds Pokémon by what they can do: up to
  four moves they learn (all or any, and with a game picked, by level-up, TM,
  egg or tutor), an ability, minimum base stats, and the types they resist,
  are immune to or are weak to. *Filter* on a move or ability page starts
  the list from that move or ability. Moves filter by type, category, generation, flags (contact, sound,
  punch, slicing and more) and effect (priority, multi-hit, drain, recoil,
  flinch, high crit), and every
  ability lists the Pokémon that have it.
- **Items:** every item with its icon, in-game description, effect, cost and
  Fling power. A TM, HM or TR lists the move it teaches in each game, an
  evolution item lists the Pokémon it evolves, and an item found on wild
  Pokémon lists who holds it. Filter by bag pocket or category.
- **See what you can actually catch.** Pick one or more game versions, from
  any generation with encounter data, to list only the Pokémon found there.
  The ones you get by evolving or breeding a catch are marked as such.
- **Compare:** put up to four Pokémon side by side, one column each. Add them
  with the scales button on a Pokémon's page or with **Edit** on the Compare
  page (opened from the Pokémon list). Tabs show types and base stats with the
  highest in each row marked, each ability once with a picture under every
  Pokémon that has it, every move with how each one learns it
  in the chosen game (all, shared, or the ones that differ), and damage taken
  by type.
- **Team builder:** save several teams of up to six, each tied to a game. Tap
  a member to choose its ability, held item, level, nature, IVs and EVs, and
  up to four moves, with descriptions. See
  shared weaknesses (abilities such as Levitate counted), type coverage, base
  stats side by side, and which members can learn each HM. Teams are kept on the device
  through app and data updates, and the menu has a **Backup** to copy them out
  or restore them.
- **PC:** the Teams page's other list. Save a Pokémon under a name of its own, build it once and put it
  on any number of teams: a change made anywhere is made on all of them. **Unlink** gives one team a copy
  of its own. A Pokémon made on a team stays that team's until it is saved. Saved Pokémon have a tab of
  their own when picking a side in the damage calculator.
- **Damage calculator:** pick an attacker and a defender from every Pokémon
  or from your teams (or send a team member over with **Damage**), set each one's ability, item, level, nature,
  IVs and EVs, plus stat stages, status, Tera type and remaining HP, add up
  to four moves, and see the damage range and the
  chance to knock out. Weather, terrain, screens, hazards, Helping Hand, doubles and critical
  hits are a tap each, and **Breakdown** under a move shows the formula with its
  numbers filled in. Each move also shows its chance to hit, its chance of a
  critical hit, the damage to expect from one use, and the odds of a knockout within one, two or more uses,
  counting misses, critical hits, the number of hits of a multi-hit move and turns lost to paralysis or confusion.
  It says who moves first, and handles Z-Moves, Dynamax, abilities that need switching on, and the rarer field effects;
  accuracy and evasion stages sit beside the other stat stages. Each side's card
  shows its stats as they stand in battle, with each stage's multiplier, and a move that changes stats
  (Swords Dance, Close Combat, Screech) says so under its result. It follows the rules of the game picked.
- **Catch calculator:** pick a wild Pokémon, its level, HP and status, and see the
  chance each Poké Ball in the picked game has of catching it, and how many balls that takes on average.
  It follows each generation's own capture rules, from Red and Blue to Scarlet and Violet, including
  the balls that depend on the turn, the place or your own Pokémon, critical captures, and the
  catch rates and ball bonuses that changed between games. The capture rules are written from the
  [pret](https://github.com/pret) disassemblies and [The Cave of Dragonflies](https://www.dragonflycave.com/mechanics/)' write-ups.
- **Type calculator:** pick one or two types to see weaknesses, resistances,
  immunities, offensive coverage, and which Pokémon have that typing.
- **Installable and offline:** add it to your home screen, then open the menu
  (the blue circle) and tap *Save everything for offline* (about 27 MB) to use
  any page with no signal. *Update now* in the same menu fetches the newest
  version.
- **Private:** no accounts, tracking, ads or cookies. Your settings and search
  history never leave your device.

## Install on your phone

1. Open <https://dexter-db.github.io> on your phone.
2. **iPhone (Safari):** tap Share → **Add to Home Screen**.
   **Android (Chrome):** tap ⋮ → **Install app**.
3. In the app, tap the gear at the top right to open the menu, then tap
   **Save everything for offline**. The same menu has **Update now**, which
   loads the newest app and data.

## Where the data comes from

Nearly all Pokémon data, and every sprite, comes from [PokéAPI](https://pokeapi.co), a free,
open, community-maintained database. Dexter doesn't scrape any website, and it
doesn't call PokéAPI's servers while you use it. A build script downloads
PokéAPI's published data from GitHub, converts it into compact files, and the
site serves its own copy.

```
PokeAPI/pokeapi (CSV database) ─┐
                                ├─ scripts/build_data.py ─→ site/data/*.json, site/img/*.png ─→ GitHub Pages
PokeAPI/sprites (PNG sprites) ──┘
```

One thing comes from elsewhere: move flags (contact, sound, slicing and so on)
are read from [Pokémon Showdown](https://github.com/smogon/pokemon-showdown)'s
open move table in the same build, because PokéAPI's stop at Sword / Shield.
The damage calculator's sums are [@smogon/calc](https://github.com/smogon/damage-calc),
a copy of which is served from `site/vendor/`.

**It updates itself.** Every Monday a GitHub Action checks whether PokéAPI has
changed. If it has, the action rebuilds the data, commits it and redeploys the
site. If PokéAPI ever changes its data format and the build fails, the site
keeps its last good data and you get an email from GitHub.

The full details are in [docs/POKEAPI.md](docs/POKEAPI.md): which tables are
used, the output format, PokéAPI's fair use policy, manual and pinned updates,
and how to report data errors.

## Repository layout

| Path | What it is |
|---|---|
| `site/` | The website, exactly as deployed. `index.html` is the whole app. |
| `site/vendor/` | The damage calculator library, [@smogon/calc](https://github.com/smogon/damage-calc) 0.12.0, as published on npm. |
| `site/fonts/` | The Barlow typeface (Latin subset), so the app loads nothing from other sites. |
| `site/data/`, `site/img/` | Generated Pokémon data and sprite sheets. Don't edit these by hand. |
| `scripts/fetch_sources.sh` | Downloads the parts of PokéAPI (and Pokémon Showdown's move table) the build needs. |
| `scripts/build_data.py` | Builds `site/data` and `site/img` from them. |
| `.github/workflows/` | `deploy.yml` publishes `site/` to GitHub Pages; `update-data.yml` handles the weekly data refresh. |
| `docs/` | [Working with PokéAPI](docs/POKEAPI.md) and [Development](docs/DEVELOPMENT.md). |

## Quick start for development

```sh
# Run the site
cd site && python3 -m http.server 8000      # → http://localhost:8000

# Rebuild the data from the latest PokéAPI
pip install -r scripts/requirements.txt
scripts/fetch_sources.sh
python scripts/build_data.py --pokeapi .sources/pokeapi --sprites .sources/sprites --out site
```

Requires Python 3.10+ and git. See [docs/DEVELOPMENT.md](docs/DEVELOPMENT.md)
for how the app is put together.

## Deploying your own copy

Dexter is plain static files, served by GitHub Pages.

1. Fork or copy this repository.
2. In the repository's **Settings → Pages**, set **Source** to
   **GitHub Actions**.
3. Push to `main`. `deploy.yml` publishes the `site/` folder, and it runs again
   on every push that touches `site/` and after each weekly data update. No
   secrets or tokens are needed.
4. Update the links in this README and the source link in `site/index.html`.

Every path in the app is relative, so it works at the root of a domain or under
a project path such as `username.github.io/dexter/`. Any other static host
works too: upload the contents of `site/`.

## License and legal

- **Dexter's code** (the app, scripts, workflows and docs) is released under the
  [MIT License](LICENSE).
- **The Pokémon data** in `site/data/` is derived from PokéAPI and is
  redistributed under PokéAPI's BSD-style license. That license's notice is
  reproduced in [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).
- **Move flags** in `site/data/moves.json` are derived from Pokémon Showdown,
  which is MIT-licensed. Its notice is in the same file.
- **The damage calculator** in `site/vendor/` is @smogon/calc, MIT-licensed;
  its licence is beside it.
- **The sprites** in `site/img/` come from PokéAPI's sprite repository. That
  repository is released under CC0, but it states that the images are
  copyright The Pokémon Company.
- **Pokémon** and all related names, characters, images and text are © and ™
  Nintendo, Creatures Inc., GAME FREAK inc. and The Pokémon Company.

Dexter is an unofficial, free, non-commercial fan project. It is not affiliated
with, sponsored by or endorsed by Nintendo, Creatures, GAME FREAK, The Pokémon
Company or PokéAPI. Rights holders who want something removed can
[open an issue](https://github.com/dexter-db/dexter-db.github.io/issues), and it will be
taken down promptly.

## Acknowledgements

- [PokéAPI](https://pokeapi.co) and its contributors, for the data and sprites
  behind every page. If Dexter is useful to you, consider supporting PokéAPI
  (see <https://pokeapi.co>).
- [Pokémon Showdown](https://pokemonshowdown.com) and its contributors, for
  the move flags and the damage calculator.
- [Serebii.net](https://www.serebii.net), whose Pokédex pages inspired the
  set of sections on each Pokémon page. No Serebii content is used.
- [Barlow](https://github.com/jpt/barlow) by Jeremy Tribby, the typeface,
  served from `site/fonts/`.
