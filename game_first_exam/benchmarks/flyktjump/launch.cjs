const vm = require('node:vm');
const source = require('node:fs').readFileSync(process.argv[2], 'utf8').split('<script>').pop().split('</script>')[0];

function setup(level) {
  const page = source.split('const[_A,At]=')[0]
    .replace('return{body:e,update(A,t)', 'globalThis.motion=n;return{body:e,update(A,t)');
  const canvas = {style:{},addEventListener(){},getContext(){return {canvas:this}}};
  return vm.runInNewContext([
    page,
    `l=()=>{};t=fn=>fn(null);
    zA.start(); lvl.n(level);
    const map=eA(), offset=272-16*map.height;
    const terrain=Array.from({length:map.height},(_,j)=>
      Array.from(map.tiles.slice(j*map.width,(j+1)*map.width)).join(''));
    const round=n=>Math.round(n*100)/100;
    const pos=obj=>obj?[round(obj.x),round(obj.y-offset),obj.o]:null;
    function state() {
      const body=jA.body, center=BA(body);
      return {x:round(center.cx),y:round(center.cy-offset),vx:round(body.vel.x),vy:round(body.vel.y),
        angle:round(motion._*180/Math.PI), charge:round(motion.V),grounded:!!body.grounded,
        flying:HA.Q.map(q=>[q.k,round(q.hx),round(q.hy-offset),Math.ceil((q.th-q.t)*60),!!q.ban]),A:pos(HA.A),B:pos(HA.B),cool:HA.cool,dead:!!XA.D,won:!!VA};
    }
    function tick(key,down=false) {
      w[32]=key!==undefined; w[65]=key===1; w[68]=key===-1; w[83]=down;
      zA.update();
    }
    function step(action) {
      const direction=Number(action.slice(1))*Math.PI/180;
      if(action[0]==='A'||action[0]==='B'){
        const {cx,cy}=BA(jA.body);
        HA.spawn(action[0],cx,cy,Math.cos(direction),-Math.sin(direction),map,272);
      } else if (action[0]==='J' || action[0]==='M'||action[0]==='L') {
        const power=action[0]==='J'?6.5:action[0]==='M'?4.25:2.1;
        for(let i=0;i<110&&jA.body.grounded&&!VA&&!XA.D;i++){
          const delta=direction-motion._;
          const turn= Math.abs(delta)<.0175 ? 0 : Math.sign(delta);
          tick(turn, motion.V>power);
          if(Math.abs(direction-motion._)<.035 && Math.abs(motion.V-power)<.111)break;
        }
      }
      for(let i=0;i<(action==="rest"?90:12)&&!VA&&!XA.D;i++) {
        tick();

      }
      return state();
    }
    for(let i=0;i<120&&!VA&&!XA.D;i++)tick();
    ({state,step,terrain})`
  ].join('\n'), {level,atob,Image:class {},window:{},performance:{now:()=>0},CustomEvent:class {},
    document:{createElement:()=>canvas,body:{appendChild(){}}},
    AudioContext:class {createGain(){return {gain:{},connect(){}}}},
    addEventListener(){},dispatchEvent(){}}, {filename:'launch',timeout:3000});
}
module.exports=setup;
if (require.main===module) {
  const game = setup(Number(process.argv[3]));
  console.log(JSON.stringify({...game.state(),terrain:game.terrain}));
  require('node:readline').createInterface({input:process.stdin}).on('line',line=>{
    console.log(JSON.stringify(game.step(line)));
  });
}
