// Prove the declared minimum on the same joint walls used by the simulator.
"use strict";
const assert = require("node:assert/strict");
const transform = require("../../../benchmarks/cubecomposer/engine.cjs");
const sets = require("../../../benchmarks/cubecomposer/levels.json");
function shortest({initial, target, actions, minimum}) {
    const wanted = JSON.stringify(target);
    const visited = new Set([JSON.stringify(initial)]);
    let frontier = [initial];
    for (let distance = 1; distance <= minimum; ++distance) {
        const next = [];
        for (const walls of frontier) {
            for (const op of actions) {
                const state = walls.map(wall => transform(op, wall));
                if (state.some(wall => wall.some(stack => stack.length > 16))) continue;
                const key = JSON.stringify(state);
                if (key === wanted) return distance;
                if (!visited.has(key) && distance < minimum) {
                    visited.add(key);
                    next.push(state);
                }
            }
        }
        frontier = next;
    }
    throw Error("No solution within declared minimum");
}
for (const [family, levels] of Object.entries(sets)) {
    for (const level of levels) {
        assert.notDeepEqual(level.initial, level.target);
        assert.equal(shortest(level), level.minimum, family);
        console.log(family, level.minimum);
    }
}
