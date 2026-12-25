/**
 * Plays complete AI-only matches and reports the balance.
 *   node tools/simulate.js [matchesPerMonster] [difficulty] [monster]
 * Each monster runs in its own process, so a full report uses four cores.
 */
const { Game, MonsterTypes } = require('./load')();
const n = +process.argv[2] || 10, difficulty = process.argv[3] || 'normal';
const only = process.argv[4];
if (!only) {
    const { spawn } = require('child_process');
    for (const id of Object.keys(MonsterTypes)) spawn(process.execPath, [__filename, n, difficulty, id], { stdio: 'inherit' }).on('exit', c => { if (c) process.exitCode = c; });
}
for (const id of only ? [only] : []) {
    let wins = 0, time = 0, downs = 0, engaged = 0; const stages = [0, 0, 0], reasons = {};
    for (let i = 0; i < n; i++) {
        const g = new Game({ role: 'monster', characterId: id, difficulty, seed: 1000 + i, autoplay: true });
        g.on('fx', e => { if (e.type === 'down') downs++; });
        g.on('evolve', e => { e.monster.points = 0; });
        while (g.running) {
            g.step(1 / 30);
            if (g.intel.visible) engaged += 1 / 30;
            for (const e of g.entities) if (![e.x, e.y, e.z, e.health].every(Number.isFinite)) { throw new Error(`Broken state on ${e.name} in ${id} match ${i} at ${g.time}`); }
        }
        if (g.over.winner === 'monster') wins++;
        time += g.time; stages[g.monster.stage - 1]++; reasons[g.over.reason] = (reasons[g.over.reason] || 0) + 1;
    }
    console.log(`${id.padEnd(10)} monster wins ${wins}/${n}  avg ${(time / n / 60).toFixed(1)} min  seen ${(engaged / time * 100).toFixed(0)}%  downs ${(downs / n).toFixed(1)}  final stage ${stages.join('/')}  ${JSON.stringify(reasons)}`);
}
