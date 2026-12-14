const vm=require("node:vm");
const page=require("node:fs").readFileSync(process.argv[2],"utf8");
const mod=page.slice(page.indexOf("var r=window.jsfxr,o=window.AFRAME;"),page.indexOf("var p={};function g(t,e)"));
if(!mod.includes("function b()"))throw Error("Unknown release");
function game(seed,level){
 const ids=new Map(),components={},timers=new Set();
 class Element{
   constructor(id){this.attrs={};this.childNodes=[];this.classList={add(){}};if(id)this.id=id}
   set id(k){this.name=k;ids.set(k,this)}
   get id(){return this.name}
   set innerHTML(t){this.childNodes=[]}
   setAttribute(k,v){if(k==="id")this.id=v;this.attrs[k]=v==="false"?false:v==="true"?true:v}
   getAttribute(k){return this.attrs[k]??(k==="rotation"?{y:0}:null)}
   removeAttribute(k){delete this.attrs[k]}
   appendChild(node){node.parentNode=this;this.childNodes.push(node)}
   addEventListener(name,fn){this[name]=fn}
   removeEventListener(){}
 }
 const by=id=>ids.get(id)||new Element(id);
 const math=Object.create(Math);
 math.random=()=>((seed=(1664525*seed+1013904223)>>>0)/4294967296);
 const context=vm.createContext({document:{getElementById:by,createElement:()=>new Element()},
  window:{AFRAME:{registerComponent:(k,obj)=>components[k]=obj}},Math:math,
  setInterval:fn=>{timers.add(fn);return fn},clearInterval:fn=>timers.delete(fn),setTimeout:fn=>fn()});
 vm.runInContext(mod+';function _(){}',context);
 const init=(id,el)=>components[id+"-listener"].init.call({el});
 init("back",new Element());
 const docks=["france","germany","italy"];
 for(const id of docks){
   let el=by("dock"+id);
   by(id).appendChild(el);
   init("dock",el);
 }
 context.level=level;context.b();
 const tick=()=>[...timers].forEach(fn=>fn());
 for(let i=0;i<5;i++)tick();
 let rack=0;
 function state(){
   let held=context.in_hand?Number(context.in_hand.slice(4)):null;
   return {rack,parcels:context.boxs.slice(rack*6,rack*6+6).map((b,j)=>by("box_"+(6*rack+j)).getAttribute("visible")?b.key:null),
     held:held===null?null:context.boxs[held].key,orders:context.orders.slice(context.nb_order_completed,context.nb_order_completed+4).map(b=>b.key),
     done:context.nb_order_completed,total:context.nb_orders,score:context.score,seconds:context.timer_countdown};
 }
 function step(a){
   if(a.startsWith("rack"))rack=Number(a.slice(4));
   if(a.startsWith("pick"))by("box_"+(6*rack+Number(a.slice(4)))).click();
   if(docks.includes(a))by("dock"+a).click();
   tick();
   return state();
 }
 return {state,step};
}
if(require.main===module){
 let g=game(...JSON.parse(process.argv[3]));
 console.log(JSON.stringify(g.state()));
 require('node:readline').createInterface({input:process.stdin}).on('line',a=>console.log(JSON.stringify(g.step(a))));
}
module.exports=game;
