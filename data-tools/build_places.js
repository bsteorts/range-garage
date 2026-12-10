// Builds places_na.json (every US, Canada and Mexico city/town with population >= 1000, from GeoNames via all-the-cities)
// Usage: npm i all-the-cities && node build_places.js > places_na.json
const c=require('all-the-cities');
const CA={'01':'AB','02':'BC','03':'MB','04':'NB','05':'NL','07':'NS','08':'ON','09':'PE','10':'QC','11':'SK','12':'YT','13':'NT','14':'NU'};
console.log(JSON.stringify(c.filter(x=>['US','CA','MX'].includes(x.country)).map(x=>({name:x.name,st:x.country==='US'?x.adminCode:x.country==='CA'?(CA[x.adminCode]||'CA'):'MX',lon:+x.loc.coordinates[0].toFixed(3),lat:+x.loc.coordinates[1].toFixed(3),pop:x.population}))));
