# Third-party notices

Dexter's own code is MIT-licensed (see [LICENSE](LICENSE)). Everything in
`site/data/` and `site/img/` is generated from the third-party material below,
which keeps its own terms.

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

Loaded at runtime from Google Fonts (not redistributed in this repository).
Copyright 2017 The Barlow Project Authors, licensed under the
[SIL Open Font License 1.1](https://openfontlicense.org).
