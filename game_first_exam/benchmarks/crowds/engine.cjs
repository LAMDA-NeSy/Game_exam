// The submitted plan is evaluated once across every case or meeting.
const { ctx, events, surface } = require('./headless.cjs');
const layout = require('./scenarios.json')[process.argv[2]];

function simulate(size, edges, seeds, threshold, deadline) {
    const active = new Set(seeds);
    const sim = new ctx.Sim({
        fullscreen: true, container: { dom: surface }, network: {
            contagion: threshold, connections: edges,
            peeps: Array.from({length: size}, (_, i) => [i, 0, active.has(i)])
        }
    });
    for (let turn = 0; turn < deadline; turn++) {
        sim.peeps.forEach(p => p.update());
        if (!sim.peeps.some(p => !p.infected && p.isPastThreshold)) break;
        sim.nextStep();
        // Drain callbacks after all decisions to keep each round simultaneous.
        events.sort((a, b) => a[0] - b[0]).forEach(([, fn]) => fn());
        events.length = 0;
    }
    return sim.peeps.flatMap((p, i) => p.infected ? [i] : []);
}

function interventions(chosen) {
    const edits = chosen.map(i => layout.options[i]);
    let edges = layout.edges;
    let seeds = [];
    if (layout.mode === 'cut') {
        edges = edges.filter(([a, b]) => !edits.some(([x, y]) => a === x && b === y));
    } else if (layout.mode === 'seed') {
        seeds = edits;
    } else {
        edges = edges.concat(edits);
    }
    return layout.cases.map(test => {
        const [p, q] = test.fraction;
        const active = simulate(layout.people, edges, test.active.concat(seeds), p/q, test.deadline);
        const passed = test.required.every(i => active.includes(i)) &&
                       test.protected.every(i => !active.includes(i));
        return { active, passed };
    });
}

function panels(chosen) {
    const selected = new Set(chosen.map(i => layout.options[i]));
    // For either viewpoint the listener sees a symmetric five-speaker star.
    // Reuse the native listener result for each of the six possible seed counts.
    const edges = Array.from({length: 5}, (_, i) => [0, i + 1]);
    const heard = Array.from({length: 6}, (_, n) => {
        const seeds = Array.from({length: n}, (_, i) => i + 1);
        return simulate(6, edges, seeds, 2/5, 1).includes(0);
    });
    return layout.meetings.map(motions => {
        const votes = motions.map(panel =>
            panel.filter(lit => selected.has(Math.abs(lit) - 1) === (lit > 0)).length);
        const passed = votes.every(n => heard[n] && heard[5 - n]);
        return { votes, passed };
    });
}

console.log(JSON.stringify({ submitted: false, results: [] }));
require('readline').createInterface({ input: process.stdin }).on('line', line => {
    const chosen = JSON.parse(line);
    const results = layout.mode === 'panel' ? panels(chosen) : interventions(chosen);
    console.log(JSON.stringify({ submitted: true, results }));
});
