const {chromium}=require('playwright'),fs=require('fs');const [,,out,k,n]=process.argv;fs.mkdirSync(out,{recursive:true});
(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:640,height:360}});p.on('pageerror',e=>{console.log('ERR',e.message);process.exitCode=1});
await p.goto('file://'+__dirname+'/film/index.html');const M=await p.evaluate(()=>window.ready);const N=Math.round(M.DUR*24);const L=[];
for(let f=0;f<N;f++){const s=M.SC.find(s=>f/24<s[2]-1e-6)||M.SC[M.SC.length-1],lf=f-Math.round(s[1]*24);L.push([f,s[0]!='card'&&lf%2==1])}
const name=f=>`${out}/${String(f).padStart(5,'0')}.jpg`;const U=L.filter(x=>!x[1]);
for(let i=+k;i<U.length;i+=+n){const f=U[i][0];const d=await p.evaluate(f=>{renderFrame(f);return document.getElementById('c').toDataURL('image/jpeg',.95)},f);fs.writeFileSync(name(f),Buffer.from(d.split(',')[1],'base64'));
 if(f+1<N&&L[f+1][1]){try{fs.unlinkSync(name(f+1))}catch{}fs.linkSync(name(f),name(f+1))}}
await b.close();if(k==0)console.log('frames',N)})()
