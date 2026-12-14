const fs = require('node:fs');
const vm = require('node:vm');
const src = fs.readFileSync(process.argv[2], 'utf8').split('<script>')[1].split('</script>')[0];
// Extract only the published board, robot, and level definitions. Omit the DOM editor.
const section = (start,end) => {
  const a = src.indexOf(start), b = src.indexOf(end,a);
  if (a < 0 || b <= a) throw Error('Unsupported source');
  return src.slice(a,b);
};
const {Board,Robot,levels} = vm.runInNewContext([
  'const g={play(){}};',
  section('function s(t){this.grid','function r(t,e,i)'),
  section('s.prototype.getStart','r.prototype.showError') + 'g.play;',
  section('var w=[{title:"Tutorial"','if(location.hash)'),
  '({Board:s,Robot:o,levels:w.flatMap(group=>group.levels)})'
].join('\n'));
function run(index,code) {
  const board = new Board(levels[index].map);
  const bot = new Robot(board);
  bot.setCode(code);
  let error = null;
  while(bot.codePos < code.length) {
    try { bot.step(); } catch(e) {
      if(typeof e !== 'string') throw e;
      error = e;
      break;
    }
  }
  return {grid:board.grid.map(row=>row.join('')),robot:bot.getPos(),held:bot.item||'',
          executed:bot.codePos,error,won:!error && board.allDone()};
}
if(require.main===module) {
  const index = Number(process.argv[3]);
  const send = code=>console.log(JSON.stringify(run(index,code)));
  send('');
  require('node:readline').createInterface({input:process.stdin}).on('line',send);
}
module.exports={Board,Robot,levels,run};
