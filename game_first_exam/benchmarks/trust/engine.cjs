'use strict';
const { readFileSync } = require('node:fs');
const { join } = require('node:path');
const { createInterface } = require('node:readline');
const vm = require('node:vm');

// PD.js registers optional UI listeners. The exam fixes each player's
// mistake draws, in the same order used by PD.playOneGame.
let draws = [];
const native = { subscribe() {}, Math: { random: () => draws.shift() } };
vm.runInNewContext(readFileSync(join(__dirname, 'PD.js'), 'utf8'), native);
const { PD } = native;
PD.NOISE = 0.5;

function makeMatch(id) {
    const other = new native['Logic_' + id]();
    other.addPayoff = () => {};
    const player = {
        play() { return this.next; },
        remember(own, rival) {
            this.pair = [own, rival].map(m => m === PD.COOPERATE ? 'C' : 'D').join('');
        },
        addPayoff() {}
    };
    return ([choice, flipSelf, flipOther]) => {
        player.next = choice === 'C' ? PD.COOPERATE : PD.CHEAT;
        draws = [flipSelf, flipOther].map(flip => flip ? 0.25 : 0.75);
        const [mine, theirs] = PD.playOneGame(player, other);
        return [player.pair, mine, theirs];
    };
}

const matches = process.argv.slice(2).map(makeMatch);
const reader = createInterface({input: process.stdin});
reader.on('line', line => {
    const inputs = JSON.parse(line);
    console.log(JSON.stringify(matches.map((play, i) => play(inputs[i]))));
});
