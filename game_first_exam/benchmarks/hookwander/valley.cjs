'use strict';
// Run the pinned browser release without audio and the WebGL renderer.
const vm = require('node:vm');
const source = require('node:fs').readFileSync(process.argv[2], 'utf8')
  .split(/<script[^>]*>/).pop().split('</script>')[0];
const head = source.indexOf('var e=(e,r,i)=>Math.min');
const game = source.slice(head, source.indexOf('t=window.AudioContext', head))
  + 'P=()=>{},C={},M={},F={};'
  + source.slice(source.indexOf('for(var A,D,j'), source.indexOf('{ambient:s,directional:m}'))
    .replace('y&&x&&(P(F.a2)', 'y&&x&&(falls++,P(F.a2)');
const context = {
  window: {}, seed:42, spawn:Number(process.argv[3] || 0), falls:0,
  c:{getContext(){return {clearColor(){},enable(){},getExtension(){}}}},
  document:{addEventListener(){},querySelector(){return {style:{setProperty(){}}}}}
};
const explorer = vm.runInNewContext([
  'Math.random=()=>((seed=(1664525*seed+1013904223)>>>0)/4294967296);',
  game,
  `{p,g,L,c,B,I:()=>I,charge:()=>_,roof:T,scene:a}})(vi,di,fi);
   const v=ui, player=v.g.position;
   const bodies=Ur(v.scene).filter(b=>b!==v.p.body && b.parent!==v.roof);
   const xyz=point=>[point.x,point.y,point.z];
   const coords=point=>xyz(point).map(n=>Math.round(n*100)/100);
   const islands=bodies.map(({parent,boundingBox},i)=>[i,
      ...xyz(N(V(parent.position),boundingBox.min)).map(Math.round),
      ...xyz(N(V(parent.position),boundingBox.max)).map(Math.round)]);
   const crystals=v.B.map(xyz);
   const tick=()=>be(di,node=>De(node,1/60,di));
   Object.assign(player,v.B[spawn]);
   Le(di);
   tick();
   const visited=[spawn], landings=[];
   let casts=0;
   function platform(){
     if(!v.p.walking)return -1;
     const {x,y,z}=player;
     return bodies.findIndex(({parent,boundingBox:{min,max}})=>{
       const q=parent.position;
       return Math.abs(y-28-q.y-max.y)<0.4 &&
         x+15>q.x+min.x && x-15<q.x+max.x &&
         z+15>q.z+min.z && z-15<q.z+max.z;
     });
   }
   function view(){
     const p=v.p;
     const hook=p.movementFlags&3072;
     return {position:coords(player),velocity:coords(p.body.velocity),
       platform:platform(),landings:[...landings],charge:Math.floor(v.charge()*100)/100,
       rope:hook===1024?'flying':hook===2048?'pulling':'free',
       anchor:hook?coords(p.grapplePoint):null,casts,checkpoint:v.I(),
       visited:[...visited],falls,crystals,islands};
   }
   function step(action){
     const isCast=action.startsWith('aim')||action.startsWith('top');
     const moving=action.startsWith('run')||action.startsWith('hop')||action.startsWith('tow');
     const key=v.c;
     key.KeyW=moving;
     key.Space=action.startsWith('hop');
     key.ShiftLeft=isCast||Boolean(v.p.movementFlags&3072)&&(action==='hold'||action.startsWith('tow'));
     if(isCast||moving){
       const index=Number(action.slice(3));
       const target=isCast?V(bodies[index].parent.position):
          W(player.x+Math.sin(index*Math.PI/8),player.y,player.z-Math.cos(index*Math.PI/8));
       if(action.startsWith("top"))target.y+=0.71*bodies[index].boundingBox.max.y;
       Object.assign(fi.position,player);
       we(fi,U(V(player),K(V(player),target),1));
       fi.position=W();
       if(isCast&&!(v.p.movementFlags&3072))casts++;
     }
     for(let frame=0;frame<18;frame++){
       tick();
       if(!visited.includes(v.I()))visited.push(v.I());
       const pad=platform();
       if(pad>=0&&!landings.includes(pad))landings.push(pad);
       if(falls)break;
     }
     return view();
   }
   ({view,step})`
].join('\n'),context,{filename:'valley',timeout:4000});
module.exports=explorer;
if (require.main===module){
  console.log(JSON.stringify(explorer.view()));
  require('node:readline').createInterface({input:process.stdin}).on('line',line=>{
    console.log(JSON.stringify(explorer.step(line)));
  });
}
