#!/usr/bin/env python3
"""Check scripts/npcs/<game>.json against PokéAPI without running the whole build.

    python3 scripts/check_npcs.py --pokeapi .sources/pokeapi [game ...]     check (every game when none is named)
    python3 scripts/check_npcs.py --pokeapi .sources/pokeapi --info game   what PokéAPI has for the game

The checks are the build's: identifiers exist, ids are unique, boss teams are whole, tutor moves and gift / trade Pokémon match
PokéAPI's for the game, and every TM and HM of the game has a shop, giver or place.
"""
import argparse, collections, csv, glob, json, os, sys

ap = argparse.ArgumentParser()
ap.add_argument('--pokeapi', required=True)
ap.add_argument('--info', action='store_true')
ap.add_argument('games', nargs='*')
a = ap.parse_args()
HERE = os.path.dirname(os.path.abspath(__file__))


def rows(name):
    with open(os.path.join(a.pokeapi, 'data/v2/csv', name + '.csv'), encoding='utf-8') as f:
        return list(csv.DictReader(f))


ident = lambda name: {r['identifier']: int(r['id']) for r in rows(name)}
vgs, items, moves, pokemon, abilities = ident('version_groups'), ident('items'), ident('moves'), ident('pokemon'), ident('abilities')
versions = {r['identifier']: (int(r['id']), int(r['version_group_id'])) for r in rows('versions')}
name_of = lambda d: {v: k for k, v in d.items()}
item_n, move_n, pk_n = name_of(items), name_of(moves), name_of(pokemon)
games = a.games or sorted(os.path.basename(p)[:-5] for p in glob.glob(os.path.join(HERE, 'npcs', '*.json')))
want = {vgs[g] for g in games}
tutor = collections.defaultdict(set)
with open(os.path.join(a.pokeapi, 'data/v2/csv/pokemon_moves.csv'), encoding='utf-8') as f:
    for r in csv.DictReader(f):
        if r['pokemon_move_method_id'] == '3' and int(r['version_group_id']) in want:
            tutor[int(r['version_group_id'])].add(int(r['move_id']))
machines = collections.defaultdict(dict)
for r in rows('machines'):
    machines[int(r['version_group_id'])][int(r['item_id'])] = int(r['move_id'])
slot_method = {int(r['id']): int(r['encounter_method_id']) for r in rows('encounter_slots')}
handed = {int(r['id']) for r in rows('encounter_methods') if r['identifier'] in ('gift', 'gift-egg', 'npc-trade')}
ver_vg = {v: g for v, g in versions.values()}
given = collections.defaultdict(lambda: collections.defaultdict(set))  # game -> Pokémon -> versions
for r in rows('encounters'):
    if slot_method[int(r['encounter_slot_id'])] in handed:
        given[ver_vg[int(r['version_id'])]][int(r['pokemon_id'])].add(int(r['version_id']))
ver_n = {v[0]: k for k, v in versions.items()}

NO_SOURCE = {'firered-leafgreen': {'hm08'}}  # as in build_data.py: machines a game never hands out
bad = 0
for g in games:
    vg = vgs[g]
    if a.info:
        print(g, 'versions:', ', '.join(k for k, v in versions.items() if v[1] == vg))
        print(' tutor moves:', ', '.join(sorted(move_n[m] for m in tutor[vg])) or 'none')
        print(' gifts and trades:', ', '.join(sorted(f"{pk_n[p]}{'' if len(vs) == sum(v[1] == vg for v in versions.values()) else ' (' + '/'.join(ver_n[v] for v in sorted(vs)) + ')'}" for p, vs in given[vg].items())) or 'none')
        print(' machines:', ', '.join(f'{item_n[i]}={move_n[m]}' for i, m in sorted(machines[vg].items(), key=lambda x: item_n[x[0]])))
        continue
    def say(*msg):
        global bad
        bad += 1
        print(f'{g}:', *msg)
    lst = json.load(open(os.path.join(HERE, 'npcs', g + '.json'), encoding='utf-8'))
    ids, t_moves, t_given, sold, kinds = set(), set(), set(), set(), collections.Counter()
    for t in lst:
        i = t.get('id')
        if not isinstance(i, int) or not 0 < i < 1000 or i in ids:
            say('bad or repeated id', i)
        ids.add(i)
        kinds[t.get('kind')] += 1
        if t.get('kind') not in ('tutor', 'trade', 'gift', 'shop', 'item', 'found', 'boss'):
            say(i, 'unknown kind', t.get('kind')); continue
        if not t.get('place'):
            say(i, 'no place')
        for v in t.get('ver', []):
            if versions.get(v, (0, 0))[1] != vg:
                say(i, 'version not of this game:', v)
        for it in [x for key in ('pay', 'item') for x in (t.get(key) if isinstance(t.get(key), list) else [t.get(key)]) if x]:
            if it not in items:
                say(i, 'unknown item', it)
        if t['kind'] == 'boss':
            if not t.get('name') or not t.get('sets'):
                say(i, 'boss with no name or no sets')
            for st in t.get('sets', []):
                if not 1 <= len(st.get('party', [])) <= 6:
                    say(i, 'a team of', len(st.get('party', [])))
                for it in st.get('bag', {}):
                    if it not in items:
                        say(i, 'unknown item', it)
                for m in st.get('party', []):
                    for key, known in (('pokemon', pokemon), ('ability', abilities), ('item', items)):
                        if m.get(key, '' if key == 'pokemon' else None) is not None and m.get(key) not in known:
                            say(i, 'unknown', key, m.get(key))
                    for x in m.get('moves', []):
                        if x not in moves:
                            say(i, 'unknown move', x)
                    if not 1 <= len(m.get('moves', [])) <= 4 or not 1 <= m.get('level', 0) <= 100 or not 0 <= m.get('iv', -1) <= 31:
                        say(i, 'moves, level or iv out of range:', m.get('pokemon'))
        elif t['kind'] == 'tutor':
            for m in t.get('moves', {}):
                if m not in moves:
                    say(i, 'unknown move', m)
                else:
                    t_moves.add(moves[m])
        elif t['kind'] in ('shop', 'item', 'found'):
            if not t.get('items'):
                say(i, 'no items')
            for it, c in t.get('items', {}).items():
                if it not in items:
                    say(i, 'unknown item', it)
                else:
                    sold.add(items[it])
                if t['kind'] == 'shop' and not isinstance(c if not isinstance(c, list) else c[0], int):
                    say(i, 'shop price is not a number:', it)
                if t['kind'] != 'shop' and c is not None and not isinstance(c, str):
                    say(i, 'note is not text:', it)
        else:
            for p in t.get('gives', []) + t.get('wants', []):
                if p not in pokemon:
                    say(i, 'unknown Pokémon', p)
            if not t.get('gives'):
                say(i, 'gives nothing')
            if not t.get('unlisted'):
                t_given.update(pokemon[p] for p in t.get('gives', []) if p in pokemon)
    for what, api, ours, n in (('tutor move', tutor[vg], t_moves, move_n), ('gift or trade', set(given[vg]), t_given, pk_n)):
        if api - ours:
            say(f'{what} with no entry:', ', '.join(sorted(n[x] for x in api - ours)))
        if ours - api:
            say(f'{what} PokéAPI does not have:', ', '.join(sorted(n[x] for x in ours - api)))
    missing = sorted(item_n[i] for i in machines[vg] if i not in sold and item_n[i] not in NO_SOURCE.get(g, ()))
    if missing:
        say('machines with no shop, giver or place:', ', '.join(missing))
    print(f'{g}: {len(lst)} entries', dict(kinds))
sys.exit(1 if bad else 0)
