#!/usr/bin/env bash
# Download the parts of PokéAPI's repositories, and Pokémon Showdown's move table, that Dexter's build needs.
#
#   scripts/fetch_sources.sh [dest]        (default dest: .sources)
#
# Uses shallow, sparse, blob-filtered clones so only the CSV database
# (~60 MB), the default + shiny Pokémon sprites and the item icons are
# downloaded, not the full multi-gigabyte sprite archive. Re-running updates existing clones.
set -euo pipefail
DEST="${1:-.sources}"
mkdir -p "$DEST"

clone() {  # clone <repo-url> <dir> <sparse patterns...>
  local url="$1" dir="$2"; shift 2
  if [ ! -d "$dir/.git" ]; then
    git clone --depth 1 --filter=blob:none --no-checkout "$url" "$dir"
  else
    git -C "$dir" fetch --depth 1 origin HEAD
    git -C "$dir" reset --soft FETCH_HEAD
  fi
  git -C "$dir" sparse-checkout init --no-cone
  printf '%s\n' "$@" > "$dir/.git/info/sparse-checkout"
  git -C "$dir" checkout -f HEAD
  git -C "$dir" sparse-checkout reapply
  echo "$dir @ $(git -C "$dir" rev-parse --short HEAD)"
}

clone https://github.com/PokeAPI/pokeapi.git "$DEST/pokeapi" \
  '/data/v2/csv/*' '/LICENSE.md'
clone https://github.com/PokeAPI/sprites.git "$DEST/sprites" \
  '/sprites/pokemon/*.png' '/sprites/pokemon/shiny/*.png' '/sprites/items/*.png' '/LICENCE.txt'
# Pokémon Showdown: its move table (and each older generation's differences, for critical-hit ratios), for move flags (contact, sound, ...) and a few other move
# properties that PokéAPI doesn't have for newer games, and its species list, to name Pokémon for the damage calculator.
clone https://github.com/smogon/pokemon-showdown.git "$DEST/showdown" \
  '/data/moves.ts' '/data/mods/gen[1-8]/moves.ts' '/data/pokedex.ts' '/LICENSE'
