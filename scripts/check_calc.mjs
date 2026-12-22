#!/usr/bin/env node
// Checks the vendored damage calculator against the built data: every Pokémon's Showdown id (site/data/sd.json),
// and every move, ability and item name, should be something the calculator knows. Run it after a data build or
// after replacing site/vendor/calc*.js:   node scripts/check_calc.mjs [site]
import fs from 'node:fs';
import vm from 'node:vm';
const site = process.argv[2] || 'site', read = f => JSON.parse(fs.readFileSync(`${site}/data/${f}.json`, 'utf8'));
const ctx = {console}; ctx.window = ctx; vm.createContext(ctx);
for (const f of ['calc-data.min.js', 'calc.min.js']) vm.runInContext(fs.readFileSync(`${site}/vendor/${f}`, 'utf8'), ctx);
const C = ctx.calc, sd = read('sd'), index = read('index'), moves = read('moves'), meta = read('meta'), items = read('items');
const any = get => { for (let g = 9; g >= 1; g--) if (get(g)) return true; return false; };
const ids = (xs, g) => new Set(xs[g].map ? xs[g].map(C.toID) : Object.keys(xs[g]).map(C.toID));
const sets = {mv: [], ab: [], it: []};
for (let g = 1; g <= 9; g++) { sets.mv[g] = ids(C.MOVES, g); sets.ab[g] = ids(C.ABILITIES, g); sets.it[g] = ids(C.ITEMS, g); }
const miss = {pokemon: [], moves: [], abilities: [], items: []};
// The app's own two adjustments (calcMon in index.html): Aegislash is the calculator's Aegislash-Shield, and a
// Gigantamax form is its base Pokémon, Dynamaxed.
const fix = id => id === 'aegislash' ? 'aegislashshield' : id;
const known = id => any(g => C.Generations.get(g).species.get(fix(id))) || (/gmax$/.test(id) && any(g => C.Generations.get(g).species.get(id.slice(0, -4))));
for (const e of index) { const id = sd[e.i]; if (!id || !known(id)) miss.pokemon.push(`${e.n}${id ? ' (' + id + ')' : ''}`); }
for (const m of moves) if (m.c !== 1 && !any(g => sets.mv[g].has(C.toID(m.n)))) miss.moves.push(m.n);
for (const a of meta.abil) if (!any(g => sets.ab[g].has(C.toID(a.n)))) miss.abilities.push(a.n);
const HELD = new Set([3, 4, 5, 6, 7, 12, 13, 14, 15, 16, 17, 18, 19, 36, 42, 44, 45, 46]);
for (const x of items.list) if (HELD.has(x.c) && !any(g => sets.it[g].has(C.toID(x.n)))) miss.items.push(x.n);
for (const [k, v] of Object.entries(miss)) console.log(`${k}: ${v.length} not known to the calculator${v.length ? ' — ' + v.join(', ') : ''}`);
