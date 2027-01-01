const B=.7; // beat
const SC=[['sea',0,6],['deck',6,3],['face',9,3],['isl',12,5],['road',17,5],['shore',22,5],['house',27,5],['rits',32,8],['pine',40,6],['tea',46,4],['pull',50,5],['card',55,8]].map(([k,a,n])=>[k,Math.round(a*B*24)/24,Math.round((a+n)*B*24)/24]);
const FN={sea:S_sea,deck:S_deck,face:S_face,isl:S_isl,road:S_road,shore:S_shore,house:S_house,rits:S_rits,pine:S_pine,tea:S_tea,pull:S_pull,card:S_card};
const LAB={deck:['Seto Inland Sea',.25],road:['Naoshima, Teshima, Shodoshima',.35],rits:['Ritsurin Garden, Takamatsu',3.9]};
const DUR=SC[SC.length-1][2],FPS=24;
function label(txt,t){const a=clamp(t/.25);if(a<=0)return;ctx.save();ctx.globalAlpha=a;ctx.font='500 38px BG';ctx.fillStyle=C.CREAM;ctx.textBaseline='alphabetic';const w=ctx.measureText(txt).width;
  ctx.fillStyle=C.INK;const Q=rough(smooth(box(84,946,w+56,70),true),2.4,5);trace(Q);ctx.fill();ctx.fillStyle=C.CREAM;ctx.fillText(txt,112,993);ctx.restore()}
// pictures change on twos (12 per second); the line boil changes every second picture
window.renderFrame=function(f){const c=document.getElementById('c');ctx=c.getContext('2d');const sc=SC.find(s=>f/FPS<s[2]-1e-6)||SC[SC.length-1];const f0=Math.round(sc[1]*FPS),smoothMove=sc[0]=='card';
  const lf=f-f0,hold=smoothMove?lf:Math.floor(lf/2)*2,t=hold/FPS;BOIL=Math.floor((f0+lf)/4)%4;ctx.setTransform(1,0,0,1,0,0);ctx.globalAlpha=1;
  ctx.save();FN[sc[0]](t,sc[2]-sc[1]);ctx.restore();const L=LAB[sc[0]];if(L)label(L[0],t-L[1]);grain(sc[0]=='card'?.75:1)};
window.META={SC,DUR,FPS};
window.ready=(async()=>{await Promise.all([document.fonts.load('500 40px BG','Ag'),document.fonts.load('700 40px BG','Ag'),document.fonts.load('40px YJ','香川')]);initGrain();return META})();
