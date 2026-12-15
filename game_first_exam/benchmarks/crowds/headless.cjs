// Use the original simulation and its synchronous decisions; drain visual timers
// only after nextStep has visited every person in the current round.
const fs = require('fs'), path = require('path'), vm = require('vm');
const events=[];
const noop=()=>{};
const sound={volume:noop,play:noop};
const surface={style:{},getContext:()=>({}),clientWidth:640,clientHeight:360};
const ctx={window:{addEventListener:noop},cloneObject:x=>JSON.parse(JSON.stringify(x)),
    createCanvas:()=>surface,$:()=>surface,_getBoundingClientRect:()=>({x:0,y:0}),
    ConnectorCutter:function(){}, Sprite:function(){},subscribe:noop,
    SOUNDS:{contagion:sound,bonk:sound},setTimeout:(fn,ms)=>events.push([ms,fn]),
    tweenPosition:noop,easeLinear:noop};
vm.createContext(ctx);
const dir=process.env.CROWDS_ENGINE_DIR || __dirname;
for(const name of ['Peep','Connection','Simulations']){
    vm.runInContext(fs.readFileSync(path.join(dir,name+'.js'),'utf8'),ctx);
}
module.exports = { ctx, events, surface };
