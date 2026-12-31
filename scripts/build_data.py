#!/usr/bin/env python3
"""Build Dexter's static data files from PokéAPI's open data.

Reads the CSV database from a checkout of https://github.com/PokeAPI/pokeapi
(data/v2/csv) and the sprite PNGs from https://github.com/PokeAPI/sprites,
plus move flags from https://github.com/smogon/pokemon-showdown (data/moves.ts),
and writes compact JSON shards and sprite sheets into the site folder:

    site/data/index.json    one row per Pokémon/form, for lists and search
    site/data/meta.json     types, games, type chart, abilities, source info
    site/data/moves.json    every move
    site/data/chains.json   evolution chains with readable conditions
    site/data/learn.json    move -> Pokémon that learn it (by generation)
    site/data/l<game>.json  one game's move -> Pokémon that learn it, and how
    site/data/avail.json    which Pokémon can be found in / exist in each game
    site/data/hm.json       each game's HMs (for the team builder's HM check)
    site/data/breed.json    egg groups and gender rate per species (for egg move parents)
    site/data/sd.json       each Pokémon's Pokémon Showdown id (for the damage calculator)
    site/data/items.json    every item: description, effect, cost, TM moves, holders
    site/data/p<N>.json     full details, 16 species per shard
    site/data/files.json    list of all data/img files (offline download)
    site/img/n<N>.png       sprite sheets, 100 sprites each (s<N> = shiny)
    site/img/i<N>.png       item icon sheets, 400 icons each

It also stamps the service worker's cache name so installed copies pick up
new data. Usage:

    python scripts/build_data.py --pokeapi .sources/pokeapi \
        --sprites .sources/sprites --out site

Pokémon Showdown is looked for next to the PokéAPI checkout (.sources/showdown)
unless --showdown says otherwise.
"""
import argparse, csv, datetime, glob, hashlib, json, os, re, subprocess, collections
from PIL import Image

ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
ap.add_argument('--pokeapi', required=True, help='checkout of PokeAPI/pokeapi')
ap.add_argument('--sprites', required=True, help='checkout of PokeAPI/sprites')
ap.add_argument('--showdown', help='checkout of smogon/pokemon-showdown (default: "showdown" beside --pokeapi)')
ap.add_argument('--out', default='site', help='site folder to write into')
args = ap.parse_args()

CSV = os.path.join(args.pokeapi, 'data', 'v2', 'csv') + '/'
SPR = os.path.join(args.sprites, 'sprites', 'pokemon') + '/'
ISPR = os.path.join(args.sprites, 'sprites', 'items') + '/'
SHOWDOWN = args.showdown or os.path.join(os.path.dirname(os.path.abspath(args.pokeapi)), 'showdown')
OUT = args.out.rstrip('/') + '/'
os.makedirs(OUT + 'data', exist_ok=True)
os.makedirs(OUT + 'img', exist_ok=True)
# Bump when the shape of the data files changes, so installed copies of the
# app drop their cached data even if PokéAPI itself hasn't changed.
FORMAT = 10
for old in glob.glob(OUT + 'data/*.json') + glob.glob(OUT + 'img/*.png'):
    os.remove(old)  # start clean so no stale shards or sheets are left behind

def git_sha(path):
    try:
        return subprocess.check_output(['git', '-C', path, 'rev-parse', 'HEAD'], text=True).strip()
    except Exception:
        return 'unknown'
SRC = {'pokeapi': git_sha(args.pokeapi), 'sprites': git_sha(args.sprites), 'showdown': git_sha(SHOWDOWN),
       'built': datetime.date.today().isoformat()}

def rows(name):
    with open(CSV + name + '.csv', encoding='utf-8') as f:
        return list(csv.DictReader(f))

def I(v):
    return int(v) if v not in ('', None) else None

def clean(t):
    t = t.replace('­\n', '').replace('­', '').replace('-\n', '-')
    t = re.sub(r'[\n\f\r]+', ' ', t)
    return re.sub(r'\s+', ' ', t).strip()

EN = '9'
def names(file, idcol, field='name', lang=EN):
    return {int(r[idcol]): r[field] for r in rows(file) if r['local_language_id'] == lang}

type_names = names('type_names', 'type_id')
move_names = names('move_names', 'move_id')
abil_names = names('ability_names', 'ability_id')
item_names = names('item_names', 'item_id')
loc_names = names('location_names', 'location_id')
area_prose = names('location_area_prose', 'location_area_id')
region_names = names('region_names', 'region_id')
ver_names = names('version_names', 'version_id')
growth_names = names('growth_rate_prose', 'growth_rate_id')
egg_names = names('egg_group_prose', 'egg_group_id')
dex_names = names('pokedex_prose', 'pokedex_id')
target_names = names('move_target_prose', 'move_target_id')
encm_names = {int(r['id']): r['identifier'].replace('-', ' ').capitalize().replace('Walk', 'Grass / cave').replace('Npc', 'NPC').replace('Sos', 'SOS') for r in rows('encounter_methods')}
method_names = names('pokemon_move_method_prose', 'pokemon_move_method_id')
trig_names = names('evolution_trigger_prose', 'evolution_trigger_id')

areas = {int(r['id']): r for r in rows('location_areas')}
def area_name(aid):
    a = areas[aid]
    n = area_prose.get(aid) or ''
    ln = loc_names.get(int(a['location_id']), a['identifier'] or '?')
    if not n or n.startswith('Road ') or n == ln:
        return ln
    return n if ln in n else f'{ln} ({n})'

# ---------- versions ----------
vgs = []
vg_gen = {}
versions = rows('versions')
for r in rows('version_groups'):
    vid = int(r['id'])
    vg_gen[vid] = int(r['generation_id'])
    vs = [v for v in versions if v['version_group_id'] == r['id']]
    vn = []
    for v in vs:
        nm = ver_names.get(int(v['id']), v['identifier'])
        if nm not in vn:
            vn.append(nm)
    vgs.append({'i': vid, 'n': ' / '.join(vn), 'g': int(r['generation_id']), 'o': int(r['order']),
                'v': [int(v['id']) for v in vs]})
vgs.sort(key=lambda x: x['o'])
ver_out = {int(v['id']): {'n': ver_names.get(int(v['id']), v['identifier']), 'vg': int(v['version_group_id'])} for v in versions}

# ---------- species ----------
species = {int(r['id']): r for r in rows('pokemon_species')}
sp_names = collections.defaultdict(dict)
genus = {}
LANGS = {'1': 'ja', '2': 'ro', '3': 'ko', '5': 'fr', '6': 'de', '7': 'es', '8': 'it', '12': 'zh', '9': 'en'}
for r in rows('pokemon_species_names'):
    l = LANGS.get(r['local_language_id'])
    if l:
        sp_names[int(r['pokemon_species_id'])][l] = r['name']
    if r['local_language_id'] == EN:
        genus[int(r['pokemon_species_id'])] = r['genus']

pokemon = [r for r in rows('pokemon')]
pk_by_id = {int(r['id']): r for r in pokemon}

# forms -> names
forms = rows('pokemon_forms')
form_en = {}
for r in rows('pokemon_form_names'):
    if r['local_language_id'] == EN:
        form_en[int(r['pokemon_form_id'])] = (r['form_name'], r['pokemon_name'])
pk_form = {}
for f in forms:
    pid = int(f['pokemon_id'])
    if f['is_default'] == '1':
        pk_form[pid] = form_en.get(int(f['id']), ('', ''))

def display(pid):
    p = pk_by_id[pid]
    sid = int(p['species_id'])
    base = sp_names[sid].get('en', p['identifier'].title())
    fn, pn = pk_form.get(pid, ('', ''))
    if p['is_default'] == '1':
        return base, fn
    return (pn or base), fn

types = collections.defaultdict(list)
for r in rows('pokemon_types'):
    types[int(r['pokemon_id'])].append(int(r['type_id']))
types_past = collections.defaultdict(lambda: collections.defaultdict(list))
for r in rows('pokemon_types_past'):
    types_past[int(r['pokemon_id'])][int(r['generation_id'])].append(int(r['type_id']))
stats = collections.defaultdict(lambda: [0] * 6)
evs = collections.defaultdict(lambda: [0] * 6)
for r in rows('pokemon_stats'):
    s = int(r['stat_id'])
    if 1 <= s <= 6:
        stats[int(r['pokemon_id'])][s - 1] = int(r['base_stat'])
        evs[int(r['pokemon_id'])][s - 1] = int(r['effort'])
# Base stats a Pokémon had in earlier games: {last generation it applied: {stat (0-5): value}}.
# Stat 6 is Gen I's single Special, which stood in for both Sp. Atk and Sp. Def.
stats_past = collections.defaultdict(lambda: collections.defaultdict(dict))
for r in rows('pokemon_stats_past'):
    s = int(r['stat_id'])
    if 1 <= s <= 6 or s == 9:
        stats_past[int(r['pokemon_id'])][int(r['generation_id'])][6 if s == 9 else s - 1] = int(r['base_stat'])
abil = collections.defaultdict(list)
for r in sorted(rows('pokemon_abilities'), key=lambda r: int(r['slot'])):
    abil[int(r['pokemon_id'])].append([int(r['ability_id']), int(r['is_hidden'])])
# Abilities a Pokémon had in earlier games: {last generation it applied: {slot: [ability or 0, hidden]}}.
# Slot 3 is the hidden ability; 0 means the slot didn't exist yet.
abil_past = collections.defaultdict(lambda: collections.defaultdict(dict))
for r in rows('pokemon_abilities_past'):
    abil_past[int(r['pokemon_id'])][int(r['generation_id'])][int(r['slot'])] = [I(r['ability_id']) or 0, int(r['is_hidden'])]
eggs = collections.defaultdict(list)
for r in rows('pokemon_egg_groups'):
    eggs[int(r['species_id'])].append(egg_names.get(int(r['egg_group_id'])))
# Which regional dexes each game uses, by the same names as a species' dx list: {game: [dex name, ...]}
vg_dex = collections.defaultdict(list)
for r in rows('pokedex_version_groups'):
    if int(r['pokedex_id']) != 1:
        vg_dex[int(r['version_group_id'])].append(dex_names.get(int(r['pokedex_id']), r['pokedex_id']))
dexnum = collections.defaultdict(list)
for r in rows('pokemon_dex_numbers'):
    d = int(r['pokedex_id'])
    if d != 1:
        dexnum[int(r['species_id'])].append([dex_names.get(d, str(d)), int(r['pokedex_number'])])
flavor = collections.defaultdict(dict)
for r in rows('pokemon_species_flavor_text'):
    if r['language_id'] == EN:
        flavor[int(r['species_id'])][int(r['version_id'])] = clean(r['flavor_text'])

# ---------- sprites ----------
order = sorted(pk_by_id)
sprite_idx = {}
sheets = collections.defaultdict(list)
k = 0
for pid in order:
    if os.path.exists(f'{SPR}{pid}.png'):
        sprite_idx[pid] = k
        k += 1
PER = 100
for shiny in (0, 1):
    for sh in range((k + PER - 1) // PER):
        img = Image.new('RGBA', (960, 960), (0, 0, 0, 0))
        for pid, ix in sprite_idx.items():
            if ix // PER != sh:
                continue
            path = f'{SPR}shiny/{pid}.png' if shiny else f'{SPR}{pid}.png'
            if not os.path.exists(path):
                path = f'{SPR}{pid}.png'
            s = Image.open(path).convert('RGBA')
            c = ix % PER
            img.paste(s, ((c % 10) * 96, (c // 10) * 96))
        img.save(f'{OUT}img/{"s" if shiny else "n"}{sh}.png', optimize=True)

# ---------- moves ----------
eff_prose = {int(r['move_effect_id']): r['short_effect'] for r in rows('move_effect_prose') if r['local_language_id'] == EN}
mflav = {}
vg_ord = {v['i']: v['o'] for v in vgs}
# The newest real description. A move cut from a game has a stand-in there ("This move can't be used. It's
# recommended that this move is forgotten..."), and a few games have "Dummy Data"; the move still works in the
# earlier games, so those are skipped and the last real description is kept.
MOVE_STUB = re.compile(r'This move can.t be used\. It.s recommended|Dummy Data$')
mflav_all = collections.defaultdict(dict)   # every game's description, for data/text.json
move_cut = collections.defaultdict(list)    # games whose description says the move can't be used there
for r in rows('move_flavor_text'):
    if r['language_id'] == EN:
        vg, m, t = int(r['version_group_id']), int(r['move_id']), clean(r['flavor_text'])
        mflav_all[m][vg] = t
        if MOVE_STUB.match(t):
            if t.startswith('This move'):
                move_cut[m].append(vg)
            continue
        if m not in mflav or vg_ord[vg] > vg_ord[mflav[m][0]]:
            mflav[m] = (vg, t)
meta = {int(r['move_id']): r for r in rows('move_meta')}
# What a move was like in earlier games. PokéAPI records each change as "before this game, the value was X".
mchg = collections.defaultdict(list)
for r in rows('move_changelog'):
    mchg[int(r['move_id'])].append(r)
# How an effect itself worked before a game, as a sentence: effect -> [[game order, text], ...], oldest first.
eff_chg = {int(r['id']): r for r in rows('move_effect_changelog')}
eff_notes = collections.defaultdict(list)
for r in rows('move_effect_changelog_prose'):
    if r['local_language_id'] == EN:
        c = eff_chg[int(r['move_effect_changelog_id'])]
        eff_notes[int(c['effect_id'])].append([vg_ord[int(c['changed_in_version_group_id'])], r['effect']])

def text_runs(by_vg, skip=None):
    """{game: text} -> [[game order, text], ...], oldest first, one entry each time the wording changes."""
    out = []
    for vg in sorted(by_vg, key=lambda v: vg_ord[v]):
        t = by_vg[vg]
        if not re.search(r'[A-Za-z]{3}', t) or (skip and skip.match(t)):
            continue
        if not out or out[-1][1] != t:
            out.append([vg_ord[vg], t])
    return out

# ---------- move flags (Pokémon Showdown) ----------
# PokéAPI's own flags stop at Sword / Shield and have no slicing or wind flag, so these come from
# Showdown's move table. They are the newest games' values; older differences aren't recorded.
# (The critical-hit ratio below is the exception: that is read for every generation.)
# FLAGS and FX give the bit order of a move's `fl` and `k` fields; the app's MFLAG / MFX lists match it.
FLAGS = ['contact', 'sound', 'punch', 'bite', 'pulse', 'bullet', 'slicing', 'wind', 'powder', 'dance', 'charge',
         'recharge', 'defrost', 'bypasssub', 'protect', 'reflectable', 'snatch', 'mirror', 'gravity', 'heal']
FX = [('multi', r'^\t\tmultihit: '), ('drain', r'^\t\tdrain: \['), ('recoil', r'^\t\t(recoil: \[|mindBlownRecoil: true)'),
      ('flinch', r"volatileStatus: 'flinch'"), ('crit', r'^\t\t(critRatio: [2-9]|willCrit: true)')]
def sd_key(s):
    return re.sub(r'[^a-z0-9]', '', s.lower())
sd_moves, sd_num = {}, {}
with open(os.path.join(SHOWDOWN, 'data', 'moves.ts'), encoding='utf-8') as f:
    for key, body in re.findall(r'^\t"?(\w+)"?: \{\n(.*?)^\t\},?$', f.read(), re.S | re.M):
        fl = re.search(r'^\t\tflags: \{(.*?)\}', body, re.M | re.S)
        num = re.search(r'^\t\tnum: (-?\d+)', body, re.M)
        if not fl or not num:
            raise SystemExit(f'Showdown moves.ts: could not read "{key}" (has its format changed?)')
        have = set(re.findall(r'(\w+): 1', fl.group(1)))
        v = [sum(1 << i for i, n in enumerate(FLAGS) if n in have),
             sum(1 << i for i, (_, rx) in enumerate(FX) if re.search(rx, body, re.M))]
        sd_moves[key] = v
        sd_num.setdefault(int(num.group(1)), v)
# Critical-hit ratio, per generation. Showdown's is 1 for an ordinary move, 2 or more for a high-crit one, and
# `willCrit` for one that always crits (kept here as CRIT_ALWAYS). The main table is the newest games; each
# data/mods/gen<N>/moves.ts lists what differed in generation N, and a generation without its own entry takes
# the next one's. sd_crit: {move: [ratio in the newest games, {generation: ratio where it differs}]}.
CRIT_ALWAYS = 9
def crit_of(body):
    w = re.search(r'^\t\twillCrit: (true|false)', body, re.M)
    c = re.search(r'^\t\tcritRatio: (\d+)', body, re.M)
    if w and w.group(1) == 'true': return CRIT_ALWAYS
    if c: return int(c.group(1))
    return 1 if w else None  # "willCrit: false" takes an always-crit away
crit_gen = {9: {}}
with open(os.path.join(SHOWDOWN, 'data', 'moves.ts'), encoding='utf-8') as f:
    for key, body in re.findall(r'^\t"?(\w+)"?: \{\n(.*?)^\t\},?$', f.read(), re.S | re.M):
        crit_gen[9][key] = crit_of(body) or 1
for g in range(8, 0, -1):
    crit_gen[g] = dict(crit_gen[g + 1])
    path = os.path.join(SHOWDOWN, 'data', 'mods', f'gen{g}', 'moves.ts')
    if not os.path.exists(path):
        raise SystemExit(f'Missing {path}: run scripts/fetch_sources.sh again')
    with open(path, encoding='utf-8') as f:
        for key, body in re.findall(r'^\t"?(\w+)"?: \{\n(.*?)^\t\},?$', f.read(), re.S | re.M):
            c = crit_of(body)
            if c is not None: crit_gen[g][key] = c
sd_crit = {}
for key, now in crit_gen[9].items():
    old = {g: crit_gen[g][key] for g in range(1, 9) if crit_gen[g].get(key, now) != now}
    if now != 1 or old: sd_crit[key] = [now, old]
# Stat stages a move changes, per generation, read the same way. Showdown writes them in four places:
# `boosts` (the move's own effect: on the user when its target is the user or its side, else on the target),
# `self.boosts` and `selfBoost.boosts` (on the user, after the move), and `secondary` / `secondaries` (a chance,
# on the target, or on the user when inside `self`). Changes made in code (Curse, Belly Drum, Growth in sun,
# Acupressure ...) aren't read.
# sd_stat: {move: [effects in the newest games, {generation: effects where they differ}]};
# an effect is [0 user | 1 target, chance %, {stat: stages}] with a trailing 1 when it is a secondary effect.
SC_KEYS = ('boosts', 'self', 'selfBoost', 'secondary', 'secondaries', 'target')
def sc_parts(body):
    """The raw text of each of a move's top-level properties that bear on stat changes (only those present)."""
    out = {}
    for k in SC_KEYS:
        m = re.search(r'^\t\t%s: (?:\{\n(.*?)^\t\t\}|\[\n(.*?)^\t\t\]|([^\n{\[]*)),?$' % k, body, re.M | re.S)
        if m: out[k] = next(x for x in m.groups() if x is not None)
    return out
def sc_boosts(txt):
    return {k: int(v) for k, v in re.findall(r'(\w+): (-?\d+)', txt)}
def sc_effects(parts):
    out = []
    if parts.get('boosts', '').strip() and 'null' not in parts['boosts']:
        to_user = re.search(r'"(self|allySide|allies|adjacentAllyOrSelf|adjacentAlly)"', parts.get('target', ''))
        out.append([0 if to_user else 1, 100, sc_boosts(parts['boosts'])])
    for k in ('self', 'selfBoost'):
        m = re.search(r'^\t\t\tboosts: \{(.*?)\}', parts.get(k, ''), re.M | re.S)
        if m: out.append([0, 100, sc_boosts(m.group(1))])
    for txt in (parts.get('secondary', ''), parts.get('secondaries', '')):
        for ch, own_side, b in re.findall(r'chance: (\d+),\s*(self: \{\s*)?boosts: \{(.*?)\}', txt, re.S):
            out.append([0 if own_side else 1, int(ch), sc_boosts(b), 1])
    return [e for e in out if e[2]]
sc_gen = {}
def sc_read(path, base):
    cur = {k: dict(v) for k, v in base.items()}
    with open(path, encoding='utf-8') as f:
        for key, body in re.findall(r'^\t"?(\w+)"?: \{\n(.*?)^\t\},?$', f.read(), re.S | re.M):
            cur.setdefault(key, {}).update(sc_parts(body))
    return cur
sc_gen[9] = sc_read(os.path.join(SHOWDOWN, 'data', 'moves.ts'), {})
for g in range(8, 0, -1):
    sc_gen[g] = sc_read(os.path.join(SHOWDOWN, 'data', 'mods', f'gen{g}', 'moves.ts'), sc_gen[g + 1])
sd_stat = {}
for key in sc_gen[9]:
    now = sc_effects(sc_gen[9][key])
    old = {g: e for g in range(1, 9) for e in [sc_effects(sc_gen[g].get(key, {}))] if e != now}
    if now or old: sd_stat[key] = [now, old]
# Goes into the offline cache name: it changes when a flag does, not on every Showdown commit.
sd_hash = hashlib.sha1(json.dumps([sd_moves, sd_crit, sd_stat], sort_keys=True).encode()).hexdigest()[:7]
def sd_move(mid, identifier):
    """A move's [flags, effects] from Showdown: by name ("breakneck-blitz--special" is "breakneckblitz"), else by number."""
    return sd_moves.get(sd_key(identifier.split('--')[0])) or sd_num.get(mid)
# A changed file format should stop the build, not quietly drop the flags.
for name, field, bit in (('tackle', 0, 'contact'), ('boomburst', 0, 'sound'), ('aquacutter', 0, 'slicing'),
                         ('bulletseed', 1, 'multi'), ('gigadrain', 1, 'drain')):
    names_ = FLAGS if field == 0 else [n for n, _ in FX]
    if not sd_moves.get(name, [0, 0])[field] & (1 << names_.index(bit)):
        raise SystemExit(f'Showdown moves.ts: expected {name} to be marked "{bit}"')

def fill_effect(t, chance):
    t = t.replace('$effect_chance', str(chance or ''))
    t = re.sub(r'\[([^\]]*)\]\{[^}]*:([^}]*)\}', lambda m: m.group(1) or m.group(2).replace('-', ' ').title(), t)
    return t

moves_out, no_flags = [], []
for r in rows('moves'):
    mid = int(r['id'])
    if mid >= 10000:
        continue
    mo = {'i': mid, 'n': move_names.get(mid, r['identifier']), 't': I(r['type_id']), 'c': I(r['damage_class_id']),
          'p': I(r['power']), 'a': I(r['accuracy']), 'pp': I(r['pp']), 'pr': I(r['priority']),
          'ec': I(r['effect_chance']), 'g': I(r['generation_id']), 'tg': target_names.get(I(r['target_id']), ''),
          'e': fill_effect(eff_prose.get(I(r['effect_id']), ''), I(r['effect_chance'])),
          'f': mflav.get(mid, (0, ''))[1]}
    # h: [[game order, {field: value}], ...], newest change first. For a game, apply every entry whose order is
    # higher than the game's, in this order, and the result is the move as that game had it.
    cur = {'t': mo['t'], 'p': mo['p'], 'pp': mo['pp'], 'a': mo['a'], 'pr': mo['pr'], 'ec': mo['ec'],
           'tgt': I(r['target_id']), 'eff': I(r['effect_id'])}
    hist = []
    for c in sorted(mchg.get(mid, []), key=lambda c: -vg_ord[int(c['changed_in_version_group_id'])]):
        d = {}
        for col, fld in (('type_id', 't'), ('power', 'p'), ('pp', 'pp'), ('accuracy', 'a'), ('priority', 'pr'),
                         ('effect_chance', 'ec'), ('target_id', 'tgt'), ('effect_id', 'eff')):
            if c[col] != '' and int(c[col]) != cur[fld]:
                cur[fld] = d[fld] = int(c[col])
        if 'eff' in d or 'ec' in d:
            d['e'] = fill_effect(eff_prose.get(cur['eff'], ''), cur['ec'])
        if 'tgt' in d:
            d['tg'] = target_names.get(cur['tgt'], '')
        d.pop('tgt', None); d.pop('eff', None)
        if d:
            hist.append([vg_ord[int(c['changed_in_version_group_id'])], d])
    if hist:
        mo['h'] = hist
    sd = sd_move(mid, r['identifier'])
    if sd is None:
        no_flags.append(r['identifier'])
    else:
        if sd[0]: mo['fl'] = sd[0]
        if sd[1]: mo['k'] = sd[1]
    cr = sd_crit.get(sd_key(r['identifier'].split('--')[0]))
    if cr:
        if cr[0] != 1: mo['cr'] = cr[0]
        if cr[1]: mo['crh'] = cr[1]
    sc = sd_stat.get(sd_key(r['identifier'].split('--')[0]))
    if sc:
        if sc[0]: mo['sc'] = sc[0]
        old = {g: e for g, e in sc[1].items() if g >= int(r['generation_id'])}  # only the generations the move was in
        if old: mo['sch'] = old
    if I(r['effect_id']) in eff_notes:
        mo['x'] = [[o, fill_effect(clean(t), None)] for o, t in sorted(eff_notes[I(r['effect_id'])])]
    moves_out.append(mo)

# ---------- abilities ----------
aflav = {}
aflav_all = collections.defaultdict(dict)
abil_chg = {int(r['id']): r for r in rows('ability_changelog')}
abil_notes = collections.defaultdict(list)  # ability -> [[game order, how it worked before that game], ...]
for r in rows('ability_changelog_prose'):
    if r['local_language_id'] == EN:
        c = abil_chg[int(r['ability_changelog_id'])]
        abil_notes[int(c['ability_id'])].append([vg_ord[int(c['changed_in_version_group_id'])], fill_effect(clean(r['effect']), None)])
for r in rows('ability_flavor_text'):
    if r['language_id'] == EN:
        vg, a = int(r['version_group_id']), int(r['ability_id'])
        aflav_all[a][vg] = clean(r['flavor_text'])
        if a not in aflav or vg_ord[vg] > vg_ord[aflav[a][0]]:
            aflav[a] = (vg, clean(r['flavor_text']))
aprose = {int(r['ability_id']): r for r in rows('ability_prose') if r['local_language_id'] == EN}
abil_out = []
for r in rows('abilities'):
    aid = int(r['id'])
    if r['is_main_series'] != '1':
        continue
    pr = aprose.get(aid, {})
    abil_out.append({'i': aid, 'n': abil_names.get(aid, r['identifier']), 'g': int(r['generation_id']),
                     'e': fill_effect(pr.get('short_effect', ''), None),
                     'l': fill_effect(clean(pr.get('effect', '')), None), 'f': aflav.get(aid, (0, ''))[1]})
    if aid in abil_notes:
        abil_out[-1]['h'] = sorted(abil_notes[aid])

# ---------- machines ----------
item_ident = {int(r['id']): r['identifier'] for r in rows('items')}
mach = {}
item_moves = collections.defaultdict(lambda: collections.defaultdict(list))  # machine item -> move -> version groups
for r in rows('machines'):
    ident = item_ident.get(int(r['item_id']), '')
    lab = ident.upper() if re.match(r'^(tm|hm|tr)\d+$', ident) else ('TM' + r['machine_number'].zfill(2))
    mach[(int(r['version_group_id']), int(r['move_id']))] = lab
    item_moves[int(r['item_id'])][int(r['move_id'])].append(int(r['version_group_id']))
# version group -> [[HM number, move], ...], for the games that have HMs
hms = collections.defaultdict(list)
for (vg, mid), lab in mach.items():
    if lab.startswith('HM'):
        hms[vg].append([int(lab[2:]), mid])

# ---------- pokemon moves + learners ----------
pmoves = collections.defaultdict(lambda: collections.defaultdict(list))
learn = collections.defaultdict(dict)
seen = set()
for r in rows('pokemon_moves'):
    pid, vg, mid, meth = int(r['pokemon_id']), int(r['version_group_id']), int(r['move_id']), int(r['pokemon_move_method_id'])
    lv = I(r['level']) or 0
    key = (pid, vg, mid, meth, lv)
    if key in seen:
        continue
    seen.add(key)
    e = [mid, meth, lv]
    if meth == 4 and (vg, mid) in mach:
        e.append(mach[(vg, mid)])
    pmoves[pid][vg].append(e)
    g = vg_gen[vg]
    learn[mid][pid] = learn[mid].get(pid, 0) | (1 << (g - 1))
for pid in pmoves:
    for vg in pmoves[pid]:
        pmoves[pid][vg].sort(key=lambda e: (e[1], e[2], e[3] if len(e) > 3 else '', move_names.get(e[0], '')))

# ---------- encounters ----------
slots = {int(r['id']): r for r in rows('encounter_slots')}
encm_ident = {int(r['id']): r['identifier'] for r in rows('encounter_methods')}
enc = collections.defaultdict(lambda: collections.defaultdict(dict))
enc_how = collections.defaultdict(lambda: collections.defaultdict(set))  # version -> pokemon -> method identifiers
for r in rows('encounters'):
    pid, ver, aid = int(r['pokemon_id']), int(r['version_id']), int(r['location_area_id'])
    s = slots[int(r['encounter_slot_id'])]
    meth = encm_names.get(int(s['encounter_method_id']), '')
    enc_how[ver][pid].add(encm_ident.get(int(s['encounter_method_id']), ''))
    k2 = (aid, meth)
    cur = enc[pid][ver].get(k2)
    rar = I(s['rarity']) or 0
    mn, mx = int(r['min_level']), int(r['max_level'])
    if cur:
        cur[0] = min(cur[0], mn); cur[1] = max(cur[1], mx); cur[2] = min(100, cur[2] + rar)
    else:
        enc[pid][ver][k2] = [mn, mx, rar]
enc_out = {}
for pid, vd in enc.items():
    enc_out[pid] = {ver: sorted([[area_name(a), m, *v] for (a, m), v in d.items()]) for ver, d in vd.items()}

# ---------- availability ----------
# Small lookup tables for the list filters, so the app doesn't have to open
# every detail shard to answer "what can I catch in this game?".
def runs(ids):
    """Sorted ids packed as inclusive runs: [start, end, start, end, ...]."""
    out = []
    for i in sorted(set(ids)):
        if out and i == out[-1] + 1:
            out[-1] = i
        else:
            out += [i, i]
    return out
HANDED = {'gift', 'gift-egg', 'npc-trade'}  # obtained from a person, not caught
in_game = collections.defaultdict(set)      # version group -> pokemon with a move list there
for pid, d in pmoves.items():
    for vg in d:
        in_game[vg].add(pid)
avail = {
    # version -> pokemon with any recorded encounter (wild, static, gift or trade)
    'wild': {ver: runs(d) for ver, d in sorted(enc_how.items())},
    # version -> the subset that is only ever handed over (gift, egg or in-game trade)
    'gift': {ver: runs(p for p, ms in d.items() if ms <= HANDED) for ver, d in sorted(enc_how.items())},
    # version group -> pokemon that exist in those games
    'in': {vg: runs(p) for vg, p in sorted(in_game.items())},
}

items_held = collections.defaultdict(lambda: collections.defaultdict(list))   # pokemon -> version -> [[item name, % chance, item]]
held_by = collections.defaultdict(lambda: collections.defaultdict(dict))        # item -> version group -> {pokemon: % chance}
ver_vg = {int(v['id']): int(v['version_group_id']) for v in versions}
for r in rows('pokemon_items'):
    pid, ver, iid, rar = int(r['pokemon_id']), int(r['version_id']), int(r['item_id']), int(r['rarity'])
    items_held[pid][ver].append([item_names.get(iid, '?'), rar, iid])
    if pid in pk_by_id:
        d = held_by[iid][ver_vg[ver]]
        d[pid] = max(d.get(pid, 0), rar)

# ---------- evolution ----------
evo_rows = collections.defaultdict(list)
for r in rows('pokemon_evolution'):
    evo_rows[int(r['evolved_species_id'])].append(r)
GEN = {'1': 'female', '2': 'male'}
def spn(s):
    return sp_names[s].get('en', species[s]['identifier'])
def evo_text(r):
    t = int(r['evolution_trigger_id'])
    p = []
    lvl = I(r['minimum_level'])
    if t == 1:
        p.append(f'Level {lvl}' if lvl else 'Level up')
    elif t == 2:
        p.append('Trade')
    elif t == 3:
        p.append('Use ' + item_names.get(I(r['trigger_item_id']), 'item'))
    else:
        p.append(trig_names.get(t, 'Special'))
        if lvl: p.append(f'from level {lvl}')
    if t != 1 and t != 3 and r['trigger_item_id']:
        p.append('with ' + item_names.get(int(r['trigger_item_id']), 'item'))
    if r['held_item_id']: p.append('holding ' + item_names.get(int(r['held_item_id']), 'item'))
    if r['trade_species_id']: p.append('for ' + spn(int(r['trade_species_id'])))
    if r['minimum_happiness']: p.append('with high friendship')
    if r['minimum_affection']: p.append('with high affection')
    if r['minimum_beauty']: p.append('with high Beauty')
    if r['known_move_id']: p.append('knowing ' + move_names.get(int(r['known_move_id']), 'move'))
    if r['known_move_type_id']: p.append('knowing a ' + type_names.get(int(r['known_move_type_id'])) + '-type move')
    if r['used_move_id']:
        c = r['minimum_move_count']
        p.append(f'after using {move_names.get(int(r["used_move_id"]))}' + (f' {c} times' if c else ''))
    if r['location_id']: p.append('at ' + loc_names.get(int(r['location_id']), 'a special place'))
    if r['region_id']: p.append('in ' + region_names.get(int(r['region_id']), ''))
    if r['party_species_id']: p.append(f'with {spn(int(r["party_species_id"]))} in party')
    if r['party_type_id']: p.append(f'with a {type_names.get(int(r["party_type_id"]))}-type in party')
    if r['relative_physical_stats'] != '':
        p.append({'1': '(Attack > Defense)', '0': '(Attack = Defense)', '-1': '(Attack < Defense)'}[r['relative_physical_stats']])
    if r['gender_id']: p.append('(' + GEN[r['gender_id']] + ')')
    if r['time_of_day']: p.append('during the ' + r['time_of_day'])
    if r['needs_overworld_rain'] == '1': p.append('while raining')
    if r['turn_upside_down'] == '1': p.append('holding the console upside down')
    if r['needs_multiplayer'] == '1': p.append('in Union Circle')
    if r['minimum_steps']: p.append(f'after walking {r["minimum_steps"]} steps')
    if r['minimum_damage_taken']: p.append(f'after losing {r["minimum_damage_taken"]}+ HP')
    if r['percentage_chance'] and r['condition_expression']: p.append(f'({r["percentage_chance"]}% of individuals)')
    return ' '.join(p)

chains = collections.defaultdict(list)
for sid, s in species.items():
    chains[int(s['evolution_chain_id'])].append(sid)
chains_out = {}
for cid, sids in chains.items():
    sids.sort(key=lambda s: int(species[s]['order']))
    def node(s):
        txt = []
        for r in evo_rows.get(s, []):
            x = evo_text(r)
            if x not in txt: txt.append(x)
        kids = [k for k in sids if species[k]['evolves_from_species_id'] == str(s)]
        n = {'s': s}
        lv = [x[len('Level up at '):] for x in txt if x.startswith('Level up at ')]
        if len(lv) > 1:
            txt = ['Level up at ' + ', '.join(lv)] + [x for x in txt if not x.startswith('Level up at ')]
        if txt: n['c'] = ' or '.join(txt)
        if kids: n['e'] = [node(k) for k in kids]
        return n
    roots = [s for s in sids if not species[s]['evolves_from_species_id'] or int(species[s]['evolves_from_species_id']) not in sids]
    chains_out[cid] = node(roots[0])

# ---------- items ----------
# Icons come in several sizes: pixel art (24 to 32 px) is doubled, larger artwork is
# scaled down, and each lands centred on a 64 px cell. Many items share one picture
# (every Dynamax Crystal, every TM of a type), so identical files share a cell.
ICELL, ICOLS = 64, 20
IPER = ICOLS * ICOLS
def item_cell(path):
    s = Image.open(path).convert('RGBA')
    if max(s.size) <= ICELL // 2:
        s = s.resize((s.width * 2, s.height * 2), Image.NEAREST)
    elif max(s.size) > ICELL:
        k = ICELL / max(s.size)  # scaled with premultiplied alpha, so edges don't pick up a dark fringe
        s = s.convert('RGBa').resize((round(s.width * k), round(s.height * k)), Image.LANCZOS).convert('RGBA')
    cell = Image.new('RGBA', (ICELL, ICELL), (0, 0, 0, 0))
    cell.paste(s, ((ICELL - s.width) // 2, (ICELL - s.height) // 2))
    return cell
item_rows = sorted(rows('items'), key=lambda r: int(r['id']))
icons, item_x = {}, {}  # picture -> cell number, item -> cell number
for r in item_rows:
    path = f"{ISPR}{r['identifier']}.png"
    if os.path.exists(path):
        with open(path, 'rb') as f:
            h = hashlib.md5(f.read()).hexdigest()
        item_x[int(r['id'])] = icons.setdefault(h, (len(icons), path))[0]
icon_paths = [p for _, p in sorted(icons.values())]
for sh in range((len(icon_paths) + IPER - 1) // IPER):
    img = Image.new('RGBA', (ICELL * ICOLS, ICELL * ICOLS), (0, 0, 0, 0))
    for c, path in enumerate(icon_paths[sh * IPER:(sh + 1) * IPER]):
        img.paste(item_cell(path), ((c % ICOLS) * ICELL, (c // ICOLS) * ICELL))
    img.save(f'{OUT}img/i{sh}.png', optimize=True)

item_cats = {int(r['id']): r for r in rows('item_categories')}
cat_names = names('item_category_prose', 'item_category_id')
pocket_names = names('item_pocket_names', 'item_pocket_id')
CAT_FIX = {'All machines': 'Machines', 'All mail': 'Mail'}
fling_names = names('item_fling_effect_prose', 'item_fling_effect_id', 'effect')
item_prose = {int(r['item_id']): r for r in rows('item_prose') if r['local_language_id'] == EN}
# The generation an item first appears in: its first game index, else its first description.
item_gen = {}
for r in rows('item_game_indices'):
    iid, g = int(r['item_id']), int(r['generation_id'])
    item_gen[iid] = min(g, item_gen.get(iid, g))
# The newest real description. Some games only have a placeholder ("N/A", "- - -", an unfilled "[VAR]").
# Nothing in PokéAPI lists a game's items outright. The nearest thing is which games an item has a
# description in, and that is only a real per-game list for Ruby / Sapphire to Ultra Sun / Ultra Moon:
# earlier games have none, and from Let's Go on the descriptions are the games' whole text files, which
# still carry items those games don't have. So only these version groups get a per-game list (a bit
# per game, in this order); the app goes by generation for the rest.
ITEM_VGS = [5, 6, 7, 8, 9, 10, 11, 14, 15, 16, 17, 18]
item_in = collections.defaultdict(int)
iflav, flav_gen = {}, {}
for r in rows('item_flavor_text'):
    if r['language_id'] != EN:
        continue
    iid, vg, t = int(r['item_id']), int(r['version_group_id']), clean(r['flavor_text'])
    flav_gen[iid] = min(vg_gen[vg], flav_gen.get(iid, 99))
    if vg in ITEM_VGS:
        item_in[iid] |= 1 << ITEM_VGS.index(vg)
    if not re.search(r'[A-Za-z]{3}', t) or '[VAR' in t or t == 'N/A':
        continue
    if iid not in iflav or vg_ord[vg] > vg_ord[iflav[iid][0]]:
        iflav[iid] = (vg, t)
for iid, g in flav_gen.items():
    item_gen.setdefault(iid, g)
def item_effect(t):
    """PokéAPI's item effects are Markdown: definition lists, paragraphs and bullets. Keep one line per paragraph."""
    t = fill_effect(t, None)
    t = re.sub(r'\n:\s+', ': ', t)
    t = re.sub(r'\n\s*\* ', '\n\n• ', t)
    return '\n'.join(p for p in (clean(p) for p in re.split(r'\n\s*\n', t)) if p)
# Pokémon that evolve with an item, used on them or held: item -> [[from species, to species], ...]
item_evo = collections.defaultdict(list)
for r in rows('pokemon_evolution'):
    to = int(r['evolved_species_id'])
    frm = I(species[to]['evolves_from_species_id']) if to in species else None
    for col in ('trigger_item_id', 'held_item_id'):
        if r[col] and frm and [frm, to] not in item_evo[int(r[col])]:
            item_evo[int(r[col])].append([frm, to])
items_out = []
for r in item_rows:
    iid, cat = int(r['id']), item_cats[int(r['category_id'])]
    if iid not in item_gen:
        continue  # nothing says which games it is in
    e = {'i': iid, 'n': item_names.get(iid) or r['identifier'].replace('-', ' ').title(), 'c': int(cat['id']),
         'g': item_gen[iid], 'x': item_x.get(iid, -1)}
    if I(r['cost']): e['$'] = int(r['cost'])
    if item_in[iid]: e['v'] = item_in[iid]
    if iid in item_moves:
        # a TM teaches a different move from game to game, so its text would be wrong for most of them:
        # [[move, version group, ...], ...], newest game first
        tm = [[m, *sorted(v, key=lambda x: -vg_ord[x])] for m, v in item_moves[iid].items()]
        e['tm'] = sorted(tm, key=lambda x: -vg_ord[x[1]])
    else:
        pr = item_prose.get(iid, {})
        short, long = item_effect(pr.get('short_effect', '')), item_effect(pr.get('effect', ''))
        if iid in iflav: e['f'] = iflav[iid][1]
        if short: e['e'] = short
        if long and long != short: e['l'] = long
    if I(r['fling_power']): e['fp'] = int(r['fling_power'])
    if I(r['fling_effect_id']): e['fe'] = fling_names.get(int(r['fling_effect_id']), '')
    if iid in held_by: e['h'] = {vg: sorted([p, c] for p, c in d.items()) for vg, d in sorted(held_by[iid].items())}
    if iid in item_evo: e['ev'] = item_evo[iid]
    items_out.append(e)
items_file = {'per': IPER, 'vgs': ITEM_VGS, 'pk': pocket_names,
              'cat': {c: [CAT_FIX.get(cat_names.get(c), cat_names.get(c, r['identifier'])), int(r['pocket_id'])] for c, r in item_cats.items()},
              'list': items_out}

# ---------- index + shards ----------
species_forms = collections.defaultdict(list)
for pid in order:
    species_forms[int(pk_by_id[pid]['species_id'])].append(pid)
index = []
for pid in order:
    p = pk_by_id[pid]
    sid = int(p['species_id'])
    n, fn = display(pid)
    e = {'i': pid, 's': sid, 'n': n, 't': types[pid], 'g': int(species[sid]['generation_id']),
         'b': stats[pid], 'a': [a[0] if not a[1] else -a[0] for a in abil[pid]], 'x': sprite_idx.get(pid, -1)}
    if fn: e['f'] = fn
    if p['is_default'] != '1': e['d'] = 0
    if sid in sp_names and 'ja' in sp_names[sid]: e['j'] = sp_names[sid]['ja']
    # what it was in earlier games, each keyed by the last generation it applied to
    if pid in types_past: e['tp'] = types_past[pid]
    if pid in abil_past: e['ap'] = abil_past[pid]
    if pid in stats_past: e['bp'] = stats_past[pid]
    index.append(e)

SH = 16
shards = collections.defaultdict(lambda: {'p': {}, 's': {}})
for sid, s in species.items():
    sh = (sid - 1) // SH
    shards[sh]['s'][sid] = {
        'g': int(s['generation_id']), 'gr': int(s['gender_rate']), 'cr': int(s['capture_rate']),
        'hp': I(s['base_happiness']), 'hc': I(s['hatch_counter']), 'gw': growth_names.get(int(s['growth_rate_id'])),
        'eg': eggs[sid], 'ge': genus.get(sid, ''), 'nm': {k: v for k, v in sp_names[sid].items() if k != 'en'},
        'dx': dexnum[sid], 'fl': flavor[sid], 'ch': int(s['evolution_chain_id']),
        'lg': int(s['is_legendary']), 'my': int(s['is_mythical']), 'bb': int(s['is_baby']),
        'fm': species_forms[sid]}
for pid in order:
    p = pk_by_id[pid]
    sid = int(p['species_id'])
    sh = (sid - 1) // SH
    d = {'h': I(p['height']), 'w': I(p['weight']), 'bx': I(p['base_experience']), 'ev': evs[pid], 'ab': abil[pid],
         'mv': pmoves.get(pid, {}), 'en': enc_out.get(pid, {}), 'it': items_held.get(pid, {})}
    shards[sh]['p'][pid] = d

for sh, d in shards.items():
    with open(f'{OUT}data/p{sh}.json', 'w') as f:
        json.dump(d, f, separators=(',', ':'), ensure_ascii=False)

eff = {}
for r in rows('type_efficacy'):
    eff.setdefault(int(r['damage_type_id']), {})[int(r['target_type_id'])] = int(r['damage_factor'])
effp = [[int(r['damage_type_id']), int(r['target_type_id']), int(r['damage_factor']), int(r['generation_id'])] for r in rows('type_efficacy_past')]

# Natures for the stat calculator: {id: [name, raised stat, lowered stat]}, stats numbered as in a Pokémon's `b`
# (1 Attack ... 5 Speed); the two are the same for a nature that changes nothing.
nature_names = names('nature_names', 'nature_id')
natures = {int(r['id']): [nature_names.get(int(r['id']), r['identifier'].title()), int(r['increased_stat_id']) - 1, int(r['decreased_stat_id']) - 1] for r in rows('natures')}
meta_out = {'types': {k: v for k, v in type_names.items() if k <= 18}, 'vgs': vgs, 'vers': ver_out,
            'methods': {k: v for k, v in method_names.items()}, 'eff': eff, 'effp': effp,
            'src': SRC, 'dx': vg_dex, 'nat': natures, 'abil': abil_out, 'exp': {growth_names[int(r['growth_rate_id'])]: int(r['experience']) for r in rows('experience') if r['level'] == '100'}, 'shard': SH, 'per': PER}
def dump(name, obj):
    with open(f'{OUT}data/{name}.json', 'w') as f:
        json.dump(obj, f, separators=(',', ':'), ensure_ascii=False)
dump('index', index)
dump('moves', moves_out)
dump('chains', chains_out)
for key, col in (('lg', 'is_legendary'), ('my', 'is_mythical'), ('bb', 'is_baby')):
    avail[key] = runs(sid for sid, s in species.items() if s[col] == '1')  # species ids
dump('avail', avail)
dump('hm', {vg: sorted(v) for vg, v in sorted(hms.items())})
# ---------- names for the damage calculator ----------
# The calculator (site/vendor/calc*.js, @smogon/calc) knows Pokémon by Pokémon Showdown's ids. Most are PokéAPI's
# identifier with the punctuation dropped ("raichu-alola" -> "raichualola"); a default form is usually the bare
# species ("deoxys-normal" -> "deoxys"); some drop trailing words ("ogerpon-wellspring-mask"); SD_FORMS lists the rest.
SD_FORMS = {
    'meowstic-female': 'meowsticf', 'indeedee-female': 'indeedeef', 'basculegion-female': 'basculegionf',
    'oinkologne-female': 'oinkolognef', 'meowstic-male-mega': 'meowsticmmega', 'meowstic-female-mega': 'meowsticfmega',
    'raticate-totem-alola': 'raticatealolatotem', 'marowak-totem': 'marowakalolatotem',
    'mimikyu-totem-disguised': 'mimikyutotem', 'mimikyu-totem-busted': 'mimikyubustedtotem',
    'greninja-battle-bond': 'greninjabond', 'zygarde-50-power-construct': 'zygarde', 'rockruff-own-tempo': 'rockruff',
    'necrozma-dusk': 'necrozmaduskmane', 'necrozma-dawn': 'necrozmadawnwings',
    'toxtricity-amped-gmax': 'toxtricitygmax', 'urshifu-single-strike-gmax': 'urshifugmax',
    'maushold-family-of-three': 'maushold',
    **{f'minior-{c}-meteor': 'miniormeteor' for c in ('red', 'orange', 'yellow', 'green', 'blue', 'indigo', 'violet')},
    **{f'minior-{c}': 'minior' for c in ('red', 'orange', 'yellow', 'green', 'blue', 'indigo', 'violet')},  # Showdown's plain Minior is the core
    **{f'koraidon-{m}': 'koraidon' for m in ('limited-build', 'sprinting-build', 'swimming-build', 'gliding-build')},
    **{f'miraidon-{m}': 'miraidon' for m in ('low-power-mode', 'drive-mode', 'aquatic-mode', 'glide-mode')},
}
sd_species = {}
with open(os.path.join(SHOWDOWN, 'data', 'pokedex.ts'), encoding='utf-8') as f:
    for key, body in re.findall(r'^\t(\w+): \{\n(.*?)^\t\},?$', f.read(), re.S | re.M):
        num = re.search(r'^\t\tnum: (-?\d+)', body, re.M)
        if num:
            sd_species[key] = int(num.group(1))
if sd_species.get('raichualola') != 26 or len(sd_species) < 1200:
    raise SystemExit('Showdown pokedex.ts: could not read the species list (has its format changed?)')
sd_out, sd_miss = {}, []
in_index = {e['i'] for e in index}
for p in pokemon:
    pid, ident, sid = int(p['id']), p['identifier'], int(p['species_id'])
    if pid not in in_index:
        continue
    base, parts = sd_key(species[sid]['identifier']), ident.split('-')
    tries = [SD_FORMS.get(ident), sd_key(ident)] + ([base] if p['is_default'] == '1' else [])
    tries += [sd_key('-'.join(parts[:k])) for k in range(len(parts) - 1, 0, -1)]
    hit = next((x for x in tries if x and sd_species.get(x) == sid and (x != base or p['is_default'] == '1' or SD_FORMS.get(ident) == x)), None)
    if hit:
        sd_out[pid] = hit
    else:
        sd_miss.append(ident)
dump('sd', sd_out)
if sd_miss:
    print('no Showdown name (left out of the damage calculator):', ', '.join(sd_miss))
# For working out who can pass an egg move on: g: {egg group: name}, s: {species: [[egg groups], gender rate]}
# (gender rate: eighths that are female; -1 is genderless). Groups 13 and 15 are Ditto and "can't breed".
breed_s = collections.defaultdict(list)
for r in rows('pokemon_egg_groups'):
    breed_s[int(r['species_id'])].append(int(r['egg_group_id']))
dump('breed', {'g': egg_names, 's': {sid: [sorted(breed_s[sid]), int(species[sid]['gender_rate'])] for sid in sorted(breed_s) if sid in species}})
dump('items', items_file)
# ---------- NPCs: move tutors, in-game trades, gift Pokémon, shops, boss battles ----------
# PokéAPI knows which moves are tutored in a game and which Pokémon are gifts or trades, but not who is behind
# them, and has no shops at all. That part is written in scripts/npcs/<game>.json (scripts/npcs/README.md has the format) and checked here against what PokéAPI does have for the game.
# npcs.json: [{i: game * 1000 + id, g: game, k: kind (t tutor, x trade, g gift, s shop), pl: place, sp: spot,
#   nm: name, need, note, v: [versions, when not all of the game's],
#   tutor: pay: [item, name] (or pays: [[item, name], ...] and a cost per item), who, m: [[move, cost], ...]
#   trade / gift: p: [Pokémon], lv, w: [Pokémon wanted] or wt: wanted, in words, nick, it: held item, egg: 1, $: price
#   shop: cur: currency when not money, it: [[item, price, note], ...]
#   i (an NPC who gives items) / f (items found at a place): it: [[item, 0, note], ...]
#   b (a boss battle): cl: trainer class, by: what its teams differ by, st: [{lb: label, bt: battle style when not single,
#     bag: [[item, name, count], ...], m: [{p, l, a: ability, it: [item, name], gd: gender, iv: every IV, mv: [moves]}, ...]}]
#     (a team's Pokémon are shaped like a damage calculator side, apart from it and iv)}]
vg_by_ident = {r['identifier']: int(r['id']) for r in rows('version_groups')}
ver_by_ident = {v['identifier']: int(v['id']) for v in versions}
abil_by_ident = {r['identifier']: int(r['id']) for r in rows('abilities')}
move_by_ident = {r['identifier']: int(r['id']) for r in rows('moves')}
pk_by_ident = {r['identifier']: int(r['id']) for r in pokemon}
item_by_ident = {v: k for k, v in item_ident.items()}
item_name = {x['i']: x['n'] for x in items_out}
def npc_item(ident):
    iid = item_by_ident[ident]
    return [iid, item_name[iid]]
api_tutor = collections.defaultdict(set)
for pid, d in pmoves.items():
    for vg, es in d.items():
        api_tutor[vg].update(e[0] for e in es if e[1] == 3)
api_given = collections.defaultdict(set)  # game -> Pokémon PokéAPI lists as a gift or an in-game trade
for ver, d in enc_how.items():
    for pid, how in d.items():
        if how & {'gift', 'gift-egg', 'npc-trade'}:
            api_given[ver_out[ver]['vg']].add(pid)
npcs_out = []
NO_SOURCE = {'firered-leafgreen': {'hm08'}}  # machines in a game's data that it never hands out
npcs_src = {}  # one file per game, named by its PokéAPI version group identifier
for path in sorted(glob.glob(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'npcs', '*.json'))):
    with open(path, encoding='utf-8') as f:
        npcs_src[os.path.basename(path)[:-5]] = json.load(f)
npcs_src = dict(sorted(npcs_src.items(), key=lambda kv: vg_by_ident[kv[0]]))
def npc_diff(ident, what, api, ours):
    name = (lambda m: move_names.get(m, str(m))) if what == 'tutor move' else (lambda p_: pk_ident_of.get(p_, str(p_)))
    for label, ids in ((f'{what} with no entry in npcs.json', api - ours), (f'{what} PokéAPI does not have', ours - api)):
        if ids:
            print(f'NPCS {ident}: {label}:', ', '.join(sorted(str(name(x)) for x in ids)))
pk_ident_of = {v: k for k, v in pk_by_ident.items()}
for ident, lst in npcs_src.items():
    vg, moves, given, ids, sold = vg_by_ident[ident], set(), set(), set(), set()
    for t in lst:
        assert t['id'] not in ids and 0 < t['id'] < 1000, (ident, t['id'])
        ids.add(t['id'])
        kind = {'tutor': 't', 'trade': 'x', 'gift': 'g', 'shop': 's', 'item': 'i', 'found': 'f', 'boss': 'b'}[t['kind']]
        o = {'i': vg * 1000 + t['id'], 'g': vg, 'k': kind, 'pl': t['place']}
        for a, b in (('spot', 'sp'), ('name', 'nm'), ('who', 'who'), ('need', 'need'), ('note', 'note'), ('level', 'lv'),
                     ('nick', 'nick'), ('wants_text', 'wt'), ('price', '$'), ('currency', 'cur'), ('class', 'cl'), ('by', 'by')):
            if t.get(a):
                o[b] = t[a]
        if t.get('ver'):
            o['v'] = [ver_by_ident[v] for v in t['ver']]
        if t.get('egg'):
            o['egg'] = 1
        if isinstance(t.get('pay'), list):  # several items, and each move's cost is a list in the same order
            o['pays'] = [npc_item(x) for x in t['pay']]
        elif t.get('pay'):
            o['pay'] = npc_item(t['pay'])
        if t.get('item'):
            o['it'] = npc_item(t['item'])
        if kind == 'b':
            o['st'] = []
            for st in t['sets']:
                assert 1 <= len(st['party']) <= 6, (ident, t['id'])
                so = {'lb': st.get('label', '')}
                if st.get('battle'):
                    so['bt'] = st['battle']
                if st.get('bag'):
                    so['bag'] = [[*npc_item(i), n] for i, n in st['bag'].items()]
                so['m'] = []
                for m in st['party']:
                    assert 1 <= m['level'] <= 100 and 1 <= len(m['moves']) <= 4 and 0 <= m['iv'] <= 31, (ident, t['id'], m)
                    mo = {'p': pk_by_ident[m['pokemon']], 'l': m['level']}
                    if m.get('ability'):
                        mo['a'] = abil_by_ident[m['ability']]
                    if m.get('item'):
                        mo['it'] = npc_item(m['item'])
                    if m.get('gender'):
                        mo['gd'] = m['gender']
                    mo['iv'] = m['iv']
                    mo['mv'] = [move_by_ident[x] for x in m['moves']]
                    so['m'].append(mo)
                o['st'].append(so)
        elif kind == 't':
            o['m'] = [[move_by_ident[m], c] for m, c in t['moves'].items()]
            moves.update(m for m, _ in o['m'])
        elif kind in 'sif':
            # a shop's items are {item: price or [price, note]}; an item giver's or a place's are {item: note}
            o['it'] = [[item_by_ident[i], *(c if isinstance(c, list) else [c] if kind == 's' else [0, c] if c else [0])] for i, c in t['items'].items()]
            sold.update(x[0] for x in o['it'])
            for iid, *_ in o['it']:
                assert iid in item_name, (ident, t['id'], iid)
        else:
            o['p'] = [pk_by_ident[x] for x in t['gives']]
            if not t.get('unlisted'):  # one PokéAPI is known not to list
                given.update(o['p'])
            if t.get('wants'):
                o['w'] = [pk_by_ident[x] for x in t['wants']]
        npcs_out.append(o)
    npc_diff(ident, 'tutor move', api_tutor[vg], moves)
    npc_diff(ident, 'gift or trade', api_given[vg], given)
    no_tm = sorted(item_ident[i] for i, d in item_moves.items() if any(vg in v for v in d.values()) and i not in sold and item_ident[i] not in NO_SOURCE.get(ident, ()))
    if no_tm:
        print(f'NPCS {ident}: machines with no shop, giver or place:', ', '.join(no_tm))
dump('npcs', npcs_out)
# Descriptions as each game worded them, fetched only when a game is picked: m / a: {id: [[game order, text], ...]}
# (left out when there is only the one wording, which moves.json and meta.json already carry), cut: {move: [games]}.
keep_ids = {m['i'] for m in moves_out}
txt_m = {m: text_runs(d, MOVE_STUB) for m, d in mflav_all.items() if m in keep_ids}
txt_a = {a['i']: text_runs(aflav_all.get(a['i'], {})) for a in abil_out}
dump('text', {'m': {k: v for k, v in txt_m.items() if len(v) > 1}, 'a': {k: v for k, v in txt_a.items() if len(v) > 1},
              'cut': {m: sorted(v) for m, v in move_cut.items() if m in keep_ids}})
dump('learn', {m: [[p, g] for p, g in d.items()] for m, d in learn.items()})
# One file per game: who learns each move there, and how. {move: [methods, [gap, extra, gap, extra, ...], ...]}.
# `methods` is a bit set of learn methods (bit = method id - 1: 1 level-up, 2 egg, 4 tutor, 8 machine, ...).
# The list after it is the Pokémon with exactly those methods, as positions in index.json packed into runs:
# `gap` rows are skipped since the previous run ended, then 1 + `extra` rows in a row learn the move.
row_of = {e['i']: k for k, e in enumerate(index)}
by_game = collections.defaultdict(lambda: collections.defaultdict(dict))
for pid, d in pmoves.items():
    if pid in row_of:
        for vg, es in d.items():
            for e in es:
                if e[0] in keep_ids:
                    by_game[vg][e[0]][row_of[pid]] = by_game[vg][e[0]].get(row_of[pid], 0) | (1 << (e[1] - 1))
def gap_runs(nums):
    out, prev, s, k = [], -1, sorted(nums), 0
    while k < len(s):
        j = k
        while j + 1 < len(s) and s[j + 1] == s[j] + 1:
            j += 1
        out += [s[k] - prev - 1, j - k]
        prev, k = s[j], j + 1
    return out
for g in vgs:
    out = {}
    for mid, who in sorted(by_game.get(g['i'], {}).items()):
        by_bits = collections.defaultdict(list)
        for row, bits in who.items():
            by_bits[bits].append(row)
        out[mid] = [x for bits, rs in sorted(by_bits.items()) for x in (bits, gap_runs(rs))]
    if out:
        dump(f"l{g['i']}", out)
        meta_out.setdefault('lg', []).append(g['i'])  # games that have a learn index
dump('meta', meta_out)
# list of every data/img file, for the app's "save everything for offline" button
files = sorted(glob.glob('data/*.json', root_dir=OUT)) + sorted(glob.glob('img/*.png', root_dir=OUT)) + sorted(glob.glob('vendor/*.js', root_dir=OUT))
dump('files', [f for f in files if f != 'data/files.json'])

# new cache name so installed copies replace their cached data
sw = OUT + 'sw.js'
if os.path.exists(sw):
    t = open(sw, encoding='utf-8').read()
    t = re.sub(r"const V = '[^']*';", f"const V = 'dexter-f{FORMAT}-{SRC['pokeapi'][:7]}-{SRC['sprites'][:7]}-{sd_hash}-{hashlib.sha1(json.dumps(npcs_out).encode()).hexdigest()[:5]}';", t)
    open(sw, 'w', encoding='utf-8').write(t)

if no_flags:
    print('moves Showdown does not have (no flags):', ', '.join(no_flags))
print('pokemon', len(index), 'sprites', k, 'moves', len(moves_out), 'abil', len(abil_out), 'items', len(items_out), 'icons', len(icon_paths), 'shards', len(shards))
