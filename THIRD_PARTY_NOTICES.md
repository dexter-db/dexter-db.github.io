# Third-party notices

Dexter's own code is MIT-licensed (see [LICENSE](LICENSE)). Everything in
`site/data/` and `site/img/` is generated from the third-party material below,
and `site/vendor/` and `site/fonts/` hold third-party files; all of it keeps
its own terms.

## Pokémon intellectual property

Pokémon, Pokémon character names, sprites, Pokédex entries and all related
names and images are © and ™ Nintendo, Creatures Inc., GAME FREAK inc. and
The Pokémon Company. Dexter is an unofficial, non-commercial fan reference and
is not affiliated with, sponsored by or endorsed by any of them. No ownership of
this material is claimed, and none of it is licensed by Dexter's MIT license.

If you are a rights holder and want something removed, please open an issue at
<https://github.com/dexter-db/dexter-db.github.io/issues> and it will be taken down promptly.

## PokéAPI data — `site/data/`

The data files are built from the CSV database in
[PokeAPI/pokeapi](https://github.com/PokeAPI/pokeapi) (`data/v2/csv`). The
exact upstream commit is recorded in `site/data/meta.json` under `src.pokeapi`.
PokéAPI is distributed under the following license. Dexter is not affiliated
with or endorsed by PokéAPI or its contributors.

```
Copyright (c) © 2013–2023 Paul Hallett and PokéAPI contributors (https://github.com/PokeAPI/pokeapi#contributing). Pokémon and Pokémon character names are trademarks of Nintendo.

All rights reserved.

Redistribution and use in source and binary forms, with or without modification, are permitted provided that the following conditions are met:

* Redistributions of source code must retain the above copyright notice, this list of conditions and the following disclaimer.

* Redistributions in binary form must reproduce the above copyright notice, this list of conditions and the following disclaimer in the documentation and/or other materials provided with the distribution.

* Neither the name of PokéAPI nor the names of its contributors may be used to endorse or promote products derived from this software without specific prior written permission.

THIS SOFTWARE IS PROVIDED BY THE COPYRIGHT HOLDERS AND CONTRIBUTORS "AS IS" AND ANY EXPRESS OR IMPLIED WARRANTIES, INCLUDING, BUT NOT LIMITED TO, THE IMPLIED WARRANTIES OF MERCHANTABILITY AND FITNESS FOR A PARTICULAR PURPOSE ARE DISCLAIMED. IN NO EVENT SHALL THE COPYRIGHT HOLDER OR CONTRIBUTORS BE LIABLE FOR ANY DIRECT, INDIRECT, INCIDENTAL, SPECIAL, EXEMPLARY, OR CONSEQUENTIAL DAMAGES (INCLUDING, BUT NOT LIMITED TO, PROCUREMENT OF SUBSTITUTE GOODS OR SERVICES; LOSS OF USE, DATA, OR PROFITS; OR BUSINESS INTERRUPTION) HOWEVER CAUSED AND ON ANY THEORY OF LIABILITY, WHETHER IN CONTRACT, STRICT LIABILITY, OR TORT (INCLUDING NEGLIGENCE OR OTHERWISE) ARISING IN ANY WAY OUT OF THE USE OF THIS SOFTWARE, EVEN IF ADVISED OF THE POSSIBILITY OF SUCH DAMAGE.
```

## Pokémon Showdown move data — `fl` and `k` in `site/data/moves.json`

Move flags (contact, sound, slicing and so on) and the multi-hit, drain,
recoil, flinch and critical-hit markers are derived from `data/moves.ts`, and
the ids in `site/data/sd.json` from `data/pokedex.ts`, in
[smogon/pokemon-showdown](https://github.com/smogon/pokemon-showdown); the
upstream commit is recorded under `src.showdown`. Dexter is not affiliated
with or endorsed by Pokémon Showdown or Smogon.

```
The MIT License (MIT)

Copyright (c) 2011-2026 Guangcong Luo and other contributors http://pokemonshowdown.com/

Permission is hereby granted, free of charge, to any person obtaining a copy of
this software and associated documentation files (the "Software"), to deal in
the Software without restriction, including without limitation the rights to
use, copy, modify, merge, publish, distribute, sublicense, and/or sell copies of
the Software, and to permit persons to whom the Software is furnished to do so,
subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY, FITNESS
FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE AUTHORS OR
COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER LIABILITY, WHETHER
IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM, OUT OF OR IN
CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE SOFTWARE.
```

## @smogon/calc — `site/vendor/`

`calc.min.js` and `calc-data.min.js` are the browser builds from the
[@smogon/calc](https://github.com/smogon/damage-calc) npm package, version
0.12.0, unmodified. Dexter is not affiliated with or endorsed by its authors.

```
The MIT License (MIT)

Copyright (c) 2013-2025 Honko and other contributors

Permission is hereby granted, free of charge, to any person obtaining a copy of
this software and associated documentation files (the "Software"), to deal in
the Software without restriction, including without limitation the rights to
use, copy, modify, merge, publish, distribute, sublicense, and/or sell copies of
the Software, and to permit persons to whom the Software is furnished to do so,
subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY, FITNESS
FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE AUTHORS OR
COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER LIABILITY, WHETHER
IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM, OUT OF OR IN
CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE SOFTWARE.
```

## PokéAPI sprites — `site/img/`

The sprite sheets are assembled from the default and shiny Pokémon sprites and
the item icons in
[PokeAPI/sprites](https://github.com/PokeAPI/sprites); the upstream commit is
recorded under `src.sprites`. That repository's licence file states:

> All image contents within are Copyright The Pokémon Company.
>
> This repository is distributed under CC0 1.0 Universal

CC0 1.0 Universal: <https://creativecommons.org/publicdomain/zero/1.0/legalcode>.
Note that PokéAPI's CC0 dedication cannot waive The Pokémon Company's
copyright in the images themselves, and CC0 expressly does not waive
trademark rights.

## Barlow and Barlow Condensed fonts

The files in `site/fonts/` are the Latin subsets published by Google Fonts.
Copyright 2017 The Barlow Project Authors (<https://github.com/jpt/barlow>),
licensed under the SIL Open Font License 1.1. The full licence text is in
[site/fonts/OFL.txt](site/fonts/OFL.txt).
