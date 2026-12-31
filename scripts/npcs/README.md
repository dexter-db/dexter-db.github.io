# NPC facts

One file per game, named by its PokéAPI version group identifier (`black-2-white-2.json`). Each is a list of
entries for the people and places worth knowing about in that game: move tutors, in-game trades, gift Pokémon,
shops, people who give items, items lying at a place, and boss battles. PokéAPI says which moves are tutored and which Pokémon
are gifts or trades in a game, but not who is behind them, and it has no shops or item locations.
`build_data.py` turns these into `site/data/npcs.json`. Pokémon, move, item and version names are PokéAPI identifiers.

Every entry:

- `id`: unique within the game, 1–999, never reused or renumbered (the app's link is game id × 1000 + id).
- `kind`: `tutor`, `trade`, `gift`, `shop`, `item` (a person who gives items), `found` (items lying at a place;
  not listed among the NPCs) or `boss` (a Gym Leader, rival, Elite Four member or other story battle).
- `place` (town or area), `spot` (building or part of it), `name` (if they have one), `need` (a condition),
  `note`, `ver` (versions, when not every version of the game).

By kind:

- `tutor`: `moves` {move: cost, 0 when free}; the cost is in `pay` (an item), or `currency` (`"BP"`, `"Coins"`),
  or money when neither is given. `pay` may be a list of items, and each cost then a list in the same order
  (`"pay": ["red-shard", "blue-shard"]`, `"dive": [2, 4]`). `who`: which Pokémon, in words.
- `trade`: `gives` [Pokémon], `wants` [Pokémon] or `wants_text`, `level`, `nick`, `item` (held).
- `gift`: `gives` [Pokémon], `level`, `egg` (true for an Egg), `price` (money, or in `currency`), `item` (held).
  `unlisted`: true on a gift or trade PokéAPI is known not to list, to keep it out of the check.
- `shop`: `items` {item: price} or {item: [price, note]}; `currency` when not money.
- `item` and `found`: `items` {item: note or null}.
- `boss`: `name`, `class` (`"Leader"`, `"Rival"`, ...) and `sets`, the teams the battle can have. Bosses are listed in
  the file's order, so keep them in story order. With more than one set, each has a `label` and the entry says in
  `by` what they differ by (`"Mode"`: Normal / Challenge; `"Your starter"`; `"Order"`). A set: `battle` (`double`,
  `triple`, `rotation`; single when absent), `bag` {item: how many the trainer has}, and `party`, one to six of
  {`pokemon`, `level`, `ability` (left out when the game picks one of two by a hidden value), `item` (held),
  `gender` (`M` / `F`, when set), `iv` (the one value all six IVs have), `moves` (one to four, always written out)}.
  Natures are not written: Gen 3–5 work them out from a hidden value as the battle starts.
  Black 2 / White 2's were read out of the game's own trainer data by number; which trainer is which battle, the
  places, and the levels Challenge Mode adds to Gym Leaders and the League (1 to 4) were added by hand.

The build checks tutor moves and gift / trade Pokémon against PokéAPI's for the game, and that every TM and HM
of the game has a shop, giver or place, and prints an `NPCS <game>:` line for each difference.
