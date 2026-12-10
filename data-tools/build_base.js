// Builds app/base.json: North America land, US state borders, country borders, state label points.
// Usage: npm i us-atlas@3.0.1 world-atlas@2.0.2 topojson-client@3.1.0 && node build_base.js
const t=require('topojson-client'),fs=require('fs');
const us=JSON.parse(fs.readFileSync(require.resolve('us-atlas/states-10m.json')));
const w=JSON.parse(fs.readFileSync(require.resolve('world-atlas/countries-50m.json')));
const r=a=>a.map(([x,y])=>[Math.round(x*1000),Math.round(y*1000)]);
const inB=([x,y])=>x>-170&&x<-50&&y>10&&y<75;
const land=t.feature(w,w.objects.land);
const polys=(land.features?land.features:[land]).flatMap(f=>f.geometry.type==='MultiPolygon'?f.geometry.coordinates:[f.geometry.coordinates]);
const L=polys.map(p=>p[0]).filter(rg=>rg.some(inB)&&rg.length>8).map(r);
const stB=t.mesh(us,us.objects.states,(a,b)=>a!==b).coordinates.filter(l=>l.some(inB)).map(r);
const cB=t.mesh(w,w.objects.countries,(a,b)=>a!==b).coordinates.filter(l=>l.some(inB)).map(r);
const lab=t.feature(us,us.objects.states).features.map(f=>{const big=f.geometry.type==='MultiPolygon'?f.geometry.coordinates.map(p=>p[0]).sort((a,b)=>b.length-a.length)[0]:f.geometry.coordinates[0];let x=0,y=0;big.forEach(p=>{x+=p[0];y+=p[1]});return[f.properties.name,Math.round(x/big.length*1000),Math.round(y/big.length*1000)]});
fs.writeFileSync('../app/base.json',JSON.stringify({b:stB,c:cB,l:L,s:lab}));
