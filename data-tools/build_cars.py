import csv,json,re,sys
rows=[x for x in csv.DictReader(open(sys.argv[1],encoding='latin-1')) if x['atvType']=='EV' and x['year'] in ('2025','2026','2027') and 'robo' not in x['model'].lower()]
MK={'Vinfast':'VinFast','MINI':'Mini'}
KW=[('Tesla','cybertruck',325),('Tesla','model s',250),('Tesla','model x',250),('Tesla','',250),
('Rivian','r2',160),('Rivian','',220),('Chevrolet','bolt',150),('Chevrolet','blazer',190),('Chevrolet','equinox',150),('Chevrolet','silverado',300),('Chevrolet','brightdrop',200),
('GMC','',300),('Cadillac','escalade',350),('Cadillac','optiq',150),('Cadillac','celestiq',200),('Cadillac','',190),
('Kia','ev3',128),('Kia','niro',85),('Kia','ev9',230),('Kia','',260),('Hyundai','kona',100),('Hyundai','ioniq 9',230),('Hyundai','',260),('Genesis','',240),
('Ford','lightning',155),('Ford','transit',115),('Ford','',150),('Volkswagen','buzz',200),('Volkswagen','',175),
('Audi','q4',175),('Audi','q8',170),('Audi','e-tron gt',320),('Audi','',270),('Porsche','cayenne',400),('Porsche','macan',270),('Porsche','',320),
('BMW','ix3',400),('BMW','i7',195),('BMW','ix',195),('BMW','',205),('Mercedes-Benz','eqb',100),('Mercedes-Benz','eqe',170),('Mercedes-Benz','cla',320),('Mercedes-Benz','',200),
('Volvo','ex30',153),('Volvo','ex90',250),('Volvo','es90',350),('Volvo','',200),('Polestar','3',250),('Polestar','4',200),('Polestar','',205),
('Lucid','gravity',400),('Lucid','',300),('Toyota','',150),('Lexus','',150),('Subaru','',150),('Nissan','ariya',130),('Nissan','leaf',150),
('Dodge','',183),('Jeep','',160),('Maserati','granturismo',270),('Maserati','grancabrio',270),('Maserati','',150),('Rolls-Royce','',195),('VinFast','',160),
('Mini','countryman',130),('Mini','',95),('Honda','',150),('Acura','',190),('Fiat','',85),('Bugatti Rimac','',500),('Mitsubishi','',100)]
def kw(make,base,usable):
    b=base.lower()
    if make=='Tesla' and usable<68 and 'cyber' not in b: return 170
    if make=='Nissan' and 'leaf' in b and usable<65: return 50
    for m,s,k in KW:
        if m==make and s in b: return k
    return 150
DR=lambda d:'RWD' if 'Rear' in d else 'FWD' if 'Front' in d else '4WD' if '4' in d else 'AWD'
out={};
for x in rows:
    make=MK.get(x['make'],x['make']);base=x['baseModel'].strip();base=base.title() if base.isupper() and len(base)>3 else base
    rng=float(x['range'] or 0);cE=float(x['combE'] or 0);hE=float(x['highwayE'] or 0) or cE
    if not rng or not cE: continue
    usable=round(rng*cE/100*.89,1);eff=round(100/(hE*.89)*.88,2)
    mdl=x['model'];w=mdl.split(' ')[0]
    if w.isupper() and w.lower()==base.lower(): mdl=base+mdl[len(w):]
    x['model']=mdl
    key=(make,base,x['year'],x['model'],DR(x['drive']),int(rng))
    out[key]=[make,base,int(x['year']),x['model'],DR(x['drive']),int(rng),usable,eff,kw(make,base,usable)]
L=sorted(out.values(),key=lambda r:(r[0],r[1],-r[2],r[3],-r[5]))
json.dump(L,open(sys.argv[2],'w'),separators=(',',':'))
print(len(L))
for r in L:
    if any(s in (r[0]+' '+r[3]) for s in ['Sierra','EV9','Model Y','R2','Lightning','Cybertruck','Escalade','Ioniq 5']) and r[2]>=2026: print(r)
