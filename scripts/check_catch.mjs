#!/usr/bin/env node
// Checks the catch calculator's sums (catchBalls in site/index.html, between its catch:begin and catch:end
// markers) against results worked out by hand from each generation's capture routine:   node scripts/check_catch.mjs [site]
import fs from 'node:fs';
import vm from 'node:vm';
const html = fs.readFileSync(`${process.argv[2] || 'site'}/index.html`, 'utf8');
const src = html.slice(html.indexOf('// catch:begin'), html.indexOf('// catch:end'));
const ctx = {}; vm.createContext(ctx); vm.runInContext(src + '\nthis.api = {catchBalls, crAt, ballsIn, ballText};', ctx);
const {catchBalls, crAt, ballsIn, ballText} = ctx.api;
const VG = {rb: {i: 1, g: 1}, y: {i: 2, g: 1}, gs: {i: 3, g: 2}, rs: {i: 5, g: 3}, e: {i: 6, g: 3}, dp: {i: 8, g: 4}, hgss: {i: 10, g: 4}, bw: {i: 11, g: 5}, xy: {i: 15, g: 6}, oras: {i: 16, g: 6},
  sm: {i: 17, g: 7}, usum: {i: 18, g: 7}, swsh: {i: 20, g: 8}, bdsp: {i: 23, g: 8}, sv: {i: 25, g: 9}, cfru: {i: 1001, g: 8, rules: 'cfru'}};
const base = {cr: 45, M: 100, H: 100, lvl: 50, st: '', types: [1], w: 500, spe: 50, sid: 1, turn: 2, yl: 50, dex: 0, bd: 8};
const p = (vg, ball, o = {}) => { const r = catchBalls({...base, vg: VG[vg], ...o}).rows.find(x => x.n === ball); if (!r) throw new Error(`${ball} not in ${vg}`); return r.p; };
let bad = 0;
const near = (name, got, want, tol = 5e-4) => { if (!(Math.abs(got - want) <= tol)) { bad++; console.log(`FAIL ${name}: got ${got}, want ${want}`); } };
const eq = (name, got, want) => { if (got !== want) { bad++; console.log(`FAIL ${name}: got ${got}, want ${want}`); } };

// Gen I: (S + (min(C, N − S) + 1) × (F + 1) / 256) / (N + 1). Full HP: F = ⌊⌊100×255/12⌋ / 25⌋ = 85.
near('I Poké Ball, full HP', p('rb', 'Poké Ball'), 46 * 86 / 256 / 256);
near('I sleep alone catches 25 in 256', p('rb', 'Poké Ball', {cr: 3, st: 'slp'}), (25 + 4 * 86 / 256) / 256);
near('I Ultra Ball, 1 HP, catch rate 255', p('rb', 'Ultra Ball', {cr: 255, H: 1}), 1);
near('I Great Ball divides by 8', p('rb', 'Great Ball'), 46 * 128 / 256 / 201);
// Gen II: (max(⌊(3M − 2H) × C / 3M⌋, 1) + status + 1) / 256, with 3M and 2H quartered when 3M > 255.
near('II Poké Ball, full HP', p('gs', 'Poké Ball'), 16 / 256);
near('II Ultra Ball, 1 HP, asleep', p('gs', 'Ultra Ball', {H: 1, st: 'slp'}), (Math.floor(74 * 90 / 75) + 10 + 1) / 256);
near('II paralysis does nothing', p('gs', 'Poké Ball', {st: 'par'}), 16 / 256);
near('II Level Ball skips HP', p('gs', 'Level Ball', {yl: 100, lvl: 20}), 1);
near('II Moon Ball never works', p('gs', 'Moon Ball', {sid: 35}), 16 / 256);
near('II Fast Ball knows Tangela', p('gs', 'Fast Ball', {sid: 114}), 61 / 256);
near('II Heavy Ball under 102.4 kg', p('gs', 'Heavy Ball'), (Math.floor(25 * 25 / 75) + 1) / 256);
// Gen III-IV: X = ⌊⌊C × B⌋ × (3M − 2H) / 3M⌋ × status; chance (⌊1048560 / ⌊√⌊√⌊16711680 / X⌋⌋⌋⌋ / 65536)^4.
const y4 = X => (Math.floor(1048560 / Math.floor(Math.sqrt(Math.floor(Math.sqrt(Math.floor(16711680 / X)))))) / 65536) ** 4;
near('III Poké Ball, full HP', p('e', 'Poké Ball'), y4(15));
near('III Ultra Ball, 1 HP, asleep', p('e', 'Ultra Ball', {H: 1, st: 'slp'}), y4(Math.floor(90 * 298 / 300) * 2));
near('III Ruby and Sapphire ignore bad poison', p('rs', 'Poké Ball', {st: 'tox'}), y4(15));
near('III Emerald counts bad poison', p('e', 'Poké Ball', {st: 'tox'}), y4(22));
near('III Timer Ball on turn 21', p('e', 'Timer Ball', {turn: 21}), y4(45));
near('III Nest Ball at level 10', p('e', 'Nest Ball', {lvl: 10}), y4(45));
near('IV Quick Ball is ×4', p('dp', 'Quick Ball', {turn: 1}), y4(60));
near('IV HGSS Love Ball changes the catch rate', p('hgss', 'Love Ball', {love: true, cr: 200}), y4(85));
near('IV HGSS Heavy Ball below 204.8 kg', p('hgss', 'Heavy Ball'), y4(8));
eq('III no Dusk Ball', ballsIn(VG.e).includes('Dusk Ball'), false);
eq('IV no Apricorn balls outside HGSS', ballsIn(VG.dp).includes('Level Ball'), false);
// Gen V+: X = (3M − 2H) × C × B / 3M × status ...; y = ⌊65536 / (255 / X)^k⌋ / 65536, k = 1/4 with three checks in Gen V, 3/16 with four after.
const y5 = X => (Math.floor(65536 / (255 / X) ** .25) / 65536) ** 3, y6 = X => (Math.floor(65536 / (255 / X) ** .1875) / 65536) ** 4;
near('V Poké Ball, full HP', p('bw', 'Poké Ball'), y5(15));
near('V sleep is ×2.5', p('bw', 'Poké Ball', {st: 'slp'}), y5(37.5));
near('V Quick Ball is ×5', p('bw', 'Quick Ball', {turn: 1}), y5(75));
near('V dark grass with a small Pokédex', p('bw', 'Poké Ball', {grass: true}), y5(15 * 1229 / 4096));
{ const X = 30, y = Math.floor(65536 / (255 / X) ** .25) / 65536, cc = Math.floor(X * 2.5 / 6) / 256; near('V critical capture with a full Pokédex', p('bw', 'Ultra Ball', {dex: 5}), cc * y + (1 - cc) * y ** 3); }
near('VI Poké Ball, full HP', p('xy', 'Poké Ball'), y6(15));
near('VI O-Power Lv 3', p('xy', 'Poké Ball', {pow: 3}), y6(37.5));
near('VI Net Ball is ×3', p('xy', 'Net Ball', {types: [11]}), y6(45));
near('VII Net Ball is ×3.5', p('sm', 'Net Ball', {types: [11]}), y6(52.5));
near('VII Dusk Ball is ×3', p('sm', 'Dusk Ball', {dark: true}), y6(45));
near('VII Ultra Beast in an Ultra Ball', p('usum', 'Ultra Ball', {sid: 794}), y6(15 * 410 / 4096));
near('VII Ultra Beast in a Beast Ball', p('usum', 'Beast Ball', {sid: 794}), y6(75));
near('VII Sun and Moon Heavy Ball takes a low rate to nothing', p('sm', 'Heavy Ball', {cr: 3}), 0);
near('VII Ultra Sun and Ultra Moon keep it at 1', p('usum', 'Heavy Ball', {cr: 3}), y6(1 / 3));
near('VIII low level is easier', p('bdsp', 'Poké Ball', {lvl: 10}), y6(30));
near('VIII above your level before the eighth badge', p('bdsp', 'Poké Ball', {bd: 7, yl: 30}), y6(15 * 410 / 4096));
near('VIII Sword and Shield badge level', p('swsh', 'Ultra Ball', {bd: 2}), 0);
near('VIII Dream Ball on a sleeper', p('swsh', 'Dream Ball', {st: 'slp'}), y6(150));
near('IX missing badges', p('sv', 'Poké Ball', {lvl: 46, bd: 2}), y6(15 * .512));
near('IX off guard with Catching Power Lv 3', p('sv', 'Poké Ball', {off: true, pow: 3}), y6(60));
near('IX low level', p('sv', 'Poké Ball', {lvl: 5}), y6(39));
{ const X = 30, y = Math.floor(65536 / (255 / X) ** .1875) / 65536, cc = Math.floor(X * 2 * 2 / 6) / 256; near('IX critical capture with the Catching Charm', p('sv', 'Ultra Ball', {dex: 4, charm: true}), cc * y + (1 - cc) * y ** 4); }
for (const vg of Object.keys(VG)) near(`${vg} Master Ball`, p(vg, 'Master Ball'), 1);
// Catch rates that were different once.
eq('Raticate in Gen I', crAt(20, 127, VG.rb), 90); eq('Raticate in Gen III', crAt(20, 127, VG.e), 127);
eq('Dragonite in Yellow', crAt(149, 45, VG.y), 9); eq('Dragonite in Red', crAt(149, 45, VG.rb), 45);
eq('Kyogre in Gen III', crAt(382, 3, VG.e), 5); eq('Kyogre in X and Y', crAt(382, 3, VG.xy), 5); eq('Kyogre in ORAS', crAt(382, 3, VG.oras), 3);
eq('Rayquaza in Gen III', crAt(384, 45, VG.e), 3); eq('Rayquaza in X and Y', crAt(384, 45, VG.xy), 3); eq('Rayquaza in ORAS', crAt(384, 45, VG.oras), 45);
eq('Dialga in Gen IV', crAt(483, 3, VG.dp), 30); eq('Dialga in X and Y', crAt(483, 3, VG.xy), 30); eq('Dialga in ORAS', crAt(483, 3, VG.oras), 3);
eq('Reshiram in Gen V', crAt(643, 3, VG.bw), 45); eq('Reshiram in X and Y', crAt(643, 3, VG.xy), 45); eq('Reshiram in Sun and Moon', crAt(643, 3, VG.sm), 3); eq('Kartana in Sun and Moon', crAt(798, 45, VG.sm), 255);
// CFRU (a pack's engine; src/catching.c): a = ⌊⌊C × B/10⌋ × (3M − 2H) / 3M⌋, then ⌊× (30 − level)/10⌋ to level 20, ⌊× 2.5⌋ asleep or
// ⌊× 1.5⌋ another status, ⌊/ 10⌋ above your level before the game is cleared; Gen III's shake check, 4 times, or 2 on a critical
// capture, whose chance is ⌊⌊a × Pokédex × charm / 10⌋ / 6⌋ / 256.
const y1 = X => Math.floor(1048560 / Math.floor(Math.sqrt(Math.floor(Math.sqrt(Math.floor(16711680 / X)))))) / 65536;
const cf = (X, dc = 0) => { const y = y1(X), cc = Math.floor(Math.floor(X * dc / 10) / 6) / 256; return cc * y ** 2 + (1 - cc) * y ** 4; };
near('CFRU Poké Ball, full HP', p('cfru', 'Poké Ball'), cf(15));
near('CFRU Ultra Ball, 1 HP, asleep', p('cfru', 'Ultra Ball', {H: 1, st: 'slp'}), cf(Math.floor(Math.floor(90 * 298 / 300) * 2.5)));
near('CFRU freeze is frostbite: ×1.5', p('cfru', 'Poké Ball', {st: 'frz'}), cf(22));
near('CFRU low level', p('cfru', 'Poké Ball', {lvl: 5, yl: 50}), cf(Math.floor(15 * 25 / 10)));
near('CFRU above your level, game not cleared', p('cfru', 'Ultra Ball', {lvl: 60, yl: 50}), cf(3));
near('CFRU above your level, game cleared', p('cfru', 'Ultra Ball', {lvl: 60, yl: 50, gc: true}), cf(30));
near('CFRU critical capture, Pokédex 601+', p('cfru', 'Ultra Ball', {H: 1, dex: 5}), cf(89, 25));
near('CFRU critical capture with the charm', p('cfru', 'Ultra Ball', {H: 1, dex: 2, charm: true}), cf(89, 20));
near('CFRU Timer Ball on turn 6', p('cfru', 'Timer Ball', {turn: 6}), cf(Math.floor(Math.floor(45 * 25 / 10) / 3)));
near('CFRU Nest Ball at level 30 is ×1.1', p('cfru', 'Nest Ball', {lvl: 30, yl: 50}), cf(Math.floor(Math.floor(45 * 11 / 10) / 3)));
near('CFRU Dusk Ball is ×3', p('cfru', 'Dusk Ball', {dark: true}), cf(45));
near('CFRU Moon Ball knows Munna', p('cfru', 'Moon Ball', {sid: 517}), cf(60));
near('CFRU other balls on an Ultra Beast', p('cfru', 'Ultra Ball', {sid: 793}), cf(Math.floor(Math.floor(45 / 10) / 3)));
near('CFRU Beast Ball on anything else', p('cfru', 'Beast Ball'), cf(Math.floor(Math.floor(45 / 10) / 3)));
near('CFRU catch rate 255, 1 HP, asleep', p('cfru', 'Poké Ball', {cr: 255, H: 1, st: 'slp'}), 1);
// The item pages' wording: every ball in every game has some, and its numbers are the calculator's.
for (const vg of Object.keys(VG)) for (const n of ballsIn(VG[vg])) if (!ballText(n, VG[vg])) { bad++; console.log(`FAIL no wording for ${n} in ${vg}`); }
const mult = (vg, ball, o) => +catchBalls({...base, vg: VG[vg], ...o}).rows.find(x => x.n === ball).m.slice(1);
eq('Timer Ball wording, Gen V turn 6', mult('bw', 'Timer Ball', {turn: 6}), 2.5); eq('Timer Ball wording, Gen V turn 11', mult('bw', 'Timer Ball', {turn: 11}), 4); eq('Timer Ball wording, Gen V turn 10', mult('bw', 'Timer Ball', {turn: 10}) < 4, true);
eq('Timer Ball wording, Gen IV turn 21', mult('dp', 'Timer Ball', {turn: 21}), 3); eq('Timer Ball wording, Gen IV turn 31', mult('dp', 'Timer Ball', {turn: 31}), 4); eq('Timer Ball wording, Gen IV turn 30', mult('dp', 'Timer Ball', {turn: 30}) < 4, true);
eq('Nest Ball wording, Gen III level 10', mult('e', 'Nest Ball', {lvl: 10}), 3); eq('Nest Ball wording, Gen V level 20', mult('bw', 'Nest Ball', {lvl: 20}), 2.1); eq('Nest Ball wording, Gen VII level 29', mult('sm', 'Nest Ball', {lvl: 29}), 1.2); eq('Nest Ball wording, Gen VII level 30', mult('sm', 'Nest Ball', {lvl: 30}), 1);
console.log(bad ? `${bad} failed` : 'catch calculator: all checks pass');
process.exit(bad ? 1 : 0);
