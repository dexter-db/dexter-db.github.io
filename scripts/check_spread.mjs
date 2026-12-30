#!/usr/bin/env node
// Checks the stat calculator's reverse (statFit and oldFit in site/index.html, between its spread:begin and
// spread:end markers): against the stat formula itself, for every base stat, level, nature and stat, and for
// Gen I and II against the vendored damage calculator's own stats:   node scripts/check_spread.mjs [site]
import fs from 'node:fs';
import vm from 'node:vm';
const site = process.argv[2] || 'site', html = fs.readFileSync(`${site}/index.html`, 'utf8');
const src = html.slice(html.indexOf('// spread:begin'), html.indexOf('// spread:end'));
const ctx = {}; vm.createContext(ctx); vm.runInContext(src + '\nthis.api = {calc, statFit, calcOld, oldHpDv, oldFit};', ctx);
const {calc, statFit, calcOld, oldHpDv, oldFit} = ctx.api;
let bad = 0, n = 0;
const fail = (...a) => { if (bad++ < 20) console.log('FAIL', ...a); };
const at = (b, lv, x, nat, hp) => calc(b, lv, Math.min(x, 31), Math.max(0, x - 31) * 4, nat, hp);
for (const hp of [true, false]) for (const nat of hp ? [1] : [.9, 1, 1.1]) for (let b = 1; b <= 255; b++) for (let lv = 1; lv <= 100; lv++) {
  // every stat a spread can give is found, with exactly the run of IV + ⌊EV / 4⌋ that gives it
  const runs = new Map();
  for (let x = 0; x <= 94; x++) { const v = at(b, lv, x, nat, hp), r = runs.get(v); if (r) r.hi = x; else runs.set(v, {lo: x, hi: x}); }
  for (const [v, r] of runs) { n++; const f = statFit(b, lv, nat, hp, v); if (!f || f.lo !== r.lo || f.hi !== r.hi) fail({b, lv, nat, hp, v}, 'got', f, 'want', r); }
  // and nothing else is: the numbers between and around them
  const lo = at(b, lv, 0, nat, hp), hi = at(b, lv, 94, nat, hp);
  for (let v = lo - 2; v <= hi + 2; v++) if (!runs.has(v)) { n++; if (statFit(b, lv, nat, hp, v)) fail({b, lv, nat, hp, v}, 'should not fit'); }
}
// EVs only count in fours, as in the games: 252 and 255 are the same stat.
if (calc(100, 100, 31, 252, 1, false) !== calc(100, 100, 31, 255, 1, false)) fail('EV steps');
// Worked by hand: Garchomp (base Attack 130, HP 108) at level 78 with an Adamant nature.
const eq = (name, got, want) => { n++; if (JSON.stringify(got) !== JSON.stringify(want)) fail(name, 'got', got, 'want', want); };
eq('Atk, 24 IV 74 EV', calc(130, 78, 24, 74, 1.1, false), 264); // ⌊302 × 78 / 100⌋ = 235, ⌊240 × 1.1⌋ = 264
eq('Atk 264', statFit(130, 78, 1.1, false, 264), {lo: 42, hi: 42});
eq('Atk 263: no such stat', statFit(130, 78, 1.1, false, 263), null); // ⌊239 × 1.1⌋ = 262, ⌊240 × 1.1⌋ = 264
eq('HP 289', statFit(108, 78, 1, true, 289), {lo: 42, hi: 42}); // ⌊258 × 78 / 100⌋ = 201, + 78 + 10
eq('Atk 57 at level 20', statFit(130, 20, 1, false, 57), {lo: 0, hi: 4}); // ⌊260 to 264 over 5⌋ = 52, + 5

// Gen I and II. A Pokémon as a game could hold it (any DVs and stat experience, the HP DV and Special tied as
// they are): its stats, typed into a fresh spread, must come back exactly, and the damage calculator, given that
// spread the way calcMon gives it (DV × 2 as the IV, stat experience points × 4 as EVs), must agree.
const lib = {console}; lib.window = lib; vm.createContext(lib);
for (const f of ['calc-data.min.js', 'calc.min.js']) vm.runInContext(fs.readFileSync(`${site}/vendor/${f}`, 'utf8'), lib);
const C = lib.calc, K = ['hp', 'atk', 'def', 'spa', 'spd', 'spe'], obj = a => Object.fromEntries(K.map((k, i) => [k, a[i]]));
let seed = 12345; const rnd = n => (seed = (seed * 1103515245 + 12345) & 0x7fffffff) % n;
for (const g of [1, 2]) {
  const G = C.Generations.get(g), mons = [...G.species].filter(s => !s.name.includes('-')).slice(0, 150);
  for (let k = 0; k < 4000; k++) {
    const mon = mons[rnd(mons.length)], B = K.map(s => mon.baseStats[s]), lv = [1 + rnd(100), 5, 50, 100][rnd(6) % 4];
    const dv = K.map(() => rnd(16)), se = K.map(() => [0, 63, rnd(64)][rnd(3)]);
    dv[4] = dv[3]; se[4] = se[3]; dv[0] = oldHpDv(dv);
    const want = K.map((s, i) => calcOld(B[i], lv, dv[i], se[i], !i));
    const sp = {l: lv, dv: [15, 15, 15, 15, 15, 15], se: [63, 63, 63, 63, 63, 63]}, no = oldFit(sp, B, want, g, 0);
    const got = K.map((s, i) => calcOld(B[i], sp.l, sp.dv[i], sp.se[i], !i)); n++;
    if (no.length || got.join() !== want.join()) { fail(`Gen ${g} ${mon.name} L${lv}`, 'dv', dv.join(), 'se', se.join(), 'want', want.join(), 'got', got.join(), 'bad', no.join()); continue; }
    if (sp.dv[0] !== oldHpDv(sp.dv) || sp.dv[4] !== sp.dv[3] || sp.se[4] !== sp.se[3] || sp.dv.some(v => v < 0 || v > 15) || sp.se.some(v => v < 0 || v > 63)) fail(`Gen ${g} ${mon.name} L${lv}`, 'not a spread a game allows', JSON.stringify(sp));
    const raw = new C.Pokemon(G, mon.name, {level: lv, ivs: obj(sp.dv.map(v => v * 2)), evs: obj(sp.se.map(v => v * 4))}).rawStats; n++;
    if (K.map(s => raw[s]).join() !== want.join()) fail(`Gen ${g} ${mon.name} L${lv}`, 'calculator has', K.map(s => raw[s]).join(), 'want', want.join());
  }
}
// Untrained: stats with no stat experience behind them come back as DVs alone.
for (const g of [1, 2]) for (let k = 0; k < 4000; k++) {
  const B = K.map(() => 5 + rnd(250)), lv = 1 + rnd(100), dv = K.map(() => rnd(16)); if (g < 2) B[4] = B[3];
  dv[4] = dv[3]; dv[0] = oldHpDv(dv);
  const want = B.map((b, i) => calcOld(b, lv, dv[i], 0, !i)), sp = {l: lv, ut: 1, dv: [15, 15, 15, 15, 15, 15], se: [63, 63, 63, 63, 63, 63]}, no = oldFit(sp, B, want, g, 0); n++;
  if (no.length || sp.se.some(Boolean) || sp.dv[0] !== oldHpDv(sp.dv) || B.map((b, i) => calcOld(b, lv, sp.dv[i], 0, !i)).join() !== want.join()) fail(`Gen ${g} untrained L${lv}`, 'base', B.join(), 'dv', dv.join(), 'got', JSON.stringify(sp), 'bad', no.join());
}
{ const B = [160, 110, 65, 65, 110, 30], sp = {l: 50, ut: 1, dv: [15, 15, 15, 15, 15, 15], se: [0, 0, 0, 0, 0, 0]}, was = JSON.stringify(sp);
  eq('Untrained, a trained Attack is refused', [oldFit(sp, B, [235, 161, 85, 85, 130, 50], 2, 1), JSON.stringify(sp)], [[1], was]); }
// One stat changed on its own keeps the others; a stat nothing gives is refused and changes nothing.
{ const B = [160, 110, 65, 65, 110, 30], sp = {l: 50, dv: [15, 15, 15, 15, 15, 15], se: [63, 63, 63, 63, 63, 63]}, at = () => B.map((b, i) => calcOld(b, sp.l, sp.dv[i], sp.se[i], !i));
  const full = at(); eq('Snorlax, untouched', full, [266, 161, 116, 116, 161, 81]);
  eq('Attack alone', [oldFit(sp, B, [266, 150, 116, 116, 161, 81], 2, 1), at()], [[], [266, 150, 116, 116, 161, 81]]);
  const was = JSON.stringify(sp); eq('Attack 999', [oldFit(sp, B, [266, 999, 116, 116, 161, 81], 2, 1), JSON.stringify(sp)], [[1], was]);
  eq('Sp. Atk edited: Sp. Def follows', [oldFit(sp, B, [266, 150, 116, 100, 161, 81], 2, 3), at()], [[], [266, 150, 116, 100, 145, 81]]); }
console.log(bad ? `${bad} wrong of ${n}` : `stat reverse: ${n} checks pass`);
process.exit(bad ? 1 : 0);
