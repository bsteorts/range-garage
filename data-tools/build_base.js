// Builds app/base.json (US land outline, state borders, state label points) from us-atlas.
// Usage: npm i us-atlas@3.0.1 topojson-client@3.1.0 && node build_base.js
const t=require('topojson-client'),fs=require('fs');
const us=JSON.parse(fs.readFileSync(require.resolve('us-atlas/states-10m.json')));
const r=a=>a.map(([x,y])=>[Math.round(x*1000),Math.round(y*1000)]);
const inC=([x,y])=>x>-126&&x<-65&&y>24&&y<50;
const mesh=t.mesh(us,us.objects.states,(a,b)=>a!==b).coordinates.filter(l=>l.some(inC)).map(r);
let nf=t.feature(us,us.objects.nation);nf=nf.features?nf.features[0]:nf;
const nat=nf.geometry.coordinates.flatMap(p=>p).filter(rg=>rg.some(inC)&&rg.length>20).map(r);
const lab=t.feature(us,us.objects.states).features.map(f=>{const big=f.geometry.type==='MultiPolygon'?f.geometry.coordinates.map(p=>p[0]).sort((a,b)=>b.length-a.length)[0]:f.geometry.coordinates[0];let x=0,y=0;big.forEach(p=>{x+=p[0];y+=p[1]});return[f.properties.name,Math.round(x/big.length*1000),Math.round(y/big.length*1000)]}).filter(s=>inC([s[1]/1000,s[2]/1000]));
fs.writeFileSync('../app/base.json',JSON.stringify({b:mesh,l:nat,s:lab}));
