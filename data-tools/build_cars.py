import csv,json,re,sys
YEARS=tuple(str(y) for y in range(1998,2028))
rows=[x for x in csv.DictReader(open(sys.argv[1],encoding='latin-1')) if x['atvType']=='EV' and x['year'] in YEARS and 'robo' not in x['model'].lower()]
MK={'Vinfast':'VinFast','MINI':'Mini'}
def BODY(v):
    v=v.lower()
    return 'Pickup' if 'pickup' in v else 'Van' if ('van' in v or 'special purpose' in v) else 'SUV' if 'sport utility' in v else 'Wagon' if 'wagon' in v else 'Car'
DR=lambda d:'RWD' if 'Rear' in d else 'FWD' if 'Front' in d else '4WD' if '4' in d else 'AWD'
# Manufacturer-published battery capacity: returns (gross_kWh, usable_kWh) or None
def spec(make,base,model,year,rng):
    b=base.lower(); m=model.lower()
    def gm_truck():
        if year<=2024: return (205,205)
        return (120,119) if rng<300 else (170,170) if rng<430 else (205,205)
    if make=='GMC' and 'sierra' in b: return gm_truck()
    if make=='Chevrolet' and 'silverado' in b: return gm_truck()
    if make=='Chevrolet' and 'equinox' in b: return (85,85)
    if make=='Chevrolet' and 'bolt' in b and year>=2026: return (65,65)
    if make=='Cadillac' and 'lyriq' in b: return (102,102)
    if make=='Cadillac' and 'optiq' in b: return (85,85)
    if make=='Cadillac' and 'vistiq' in b: return (102,102)
    if make=='Honda' and 'prologue' in b: return (85,85)
    if make=='Acura' and 'zdx' in b: return (102,102)
    if make=='Kia' and 'ev9' in b: return (76.1,73) if 'standard' in m else (99.8,96)
    if make=='Kia' and 'ev6' in b:
        if year>=2025: return (63,60) if 'standard' in m else (84,81)
        return (58,54) if 'standard' in m else (77.4,74)
    if make=='Kia' and 'niro' in b: return (64.8,64)
    if make=='Hyundai' and 'ioniq 5' in b:
        if year>=2025: return (63,60) if 'standard' in m else (84,81)
        return (58,54) if 'standard' in m else (77.4,74)
    if make=='Hyundai' and 'ioniq 6' in b:
        if 'standard' in m: return (53,51)
        return (84,81) if year>=2026 else (77.4,74)
    if make=='Hyundai' and 'ioniq 9' in b: return (110.3,106)
    if make=='Hyundai' and 'kona' in b: return (48.6,47) if 'standard' in m else (64.8,62)
    if make=='Genesis' and 'gv60' in b: return (84,81) if year>=2025 else (77.4,74)
    if make=='Ford' and 'mustang mach-e' in b: return (91,91) if ('extended' in m or 'gt' in m or 'rally' in m) else (72,72)
    if make=='Ford' and ('f150' in b.replace('-','') or 'lightning' in m.lower()): return (131,131) if ('extended' in m or rng>250) else (98,98)
    if make=='Rivian' and b=='r2': return (87.9,87.9)
    if make=='Rivian' and b in ('r1s','r1t'):
        if 'max' in m: return (149,140)
        if 'large' in m: return (109,109)
        if 'standard' in m: return (92.5,92.5)
        return None
    if make=='Lucid' and 'air' in b:
        if 'sapphire' in m: return (118,118)
        if 'grand touring' in m or 'g touring' in m: return (112,112)
        if 'touring' in m: return (92,92)
        if 'pure' in m: return (84,84)
    if make=='Volkswagen' and 'id.4' in b.replace(' ',''): return (62,58) if ('standard' in m or rng<230) else (82,77)
    if make=='Volkswagen' and 'buzz' in b: return (91,86)
    if make=='Audi' and 'q4' in b: return (82,77)
    if make=='Audi' and ('q6' in b or 'a6' in b): return (100,94.9)
    if make=='Audi' and ('q8' in b): return (114,106)
    if make=='Audi' and 'e-tron gt' in b: return (105,97)
    if make=='Porsche' and 'macan' in b: return (100,95)
    if make=='Porsche' and 'cayenne' in b: return (113,108)
    if make=='BMW' and b=='i4': return (70.2,66.8) if 'edrive35' in m else (83.9,81.1)
    if make=='BMW' and b=='i5': return (84.3,81.2)
    if make=='BMW' and b=='i7': return (105.7,101.7)
    if make=='BMW' and b=='ix':
        if 'xdrive45' in m: return (100.1,94.8)
        if 'xdrive50' in m: return (111.5,105.2)
        if 'xdrive60' in m or 'm70' in m: return (113.4,108.9)
        if 'm60' in m: return (111.5,105.2)
    if make=='Mercedes-Benz' and 'eqe' in b: return (96,90.6)
    if make=='Mercedes-Benz' and 'eqb' in b: return (70.5,66.5)
    if make=='Mercedes-Benz' and ('g-class' in b or 'g 580' in m or 'g580' in m): return (116,116)
    if make=='Mercedes-Benz' and 'cla' in b: return (85,85)
    if make=='Volvo' and 'ex30' in b: return (69,64)
    if make=='Volvo' and ('ex40' in b or 'ec40' in b or 'xc40' in b or 'c40' in b): return (82,79)
    if make=='Volvo' and 'ex90' in b: return (111,104)
    if make=='Polestar' and b in ('polestar 2','2'): return (69,67) if 'standard' in m else (82,79)
    if make=='Polestar' and b in ('polestar 3','3'): return (111,107)
    if make=='Polestar' and b in ('polestar 4','4'): return (100,94)
    if make=='Nissan' and 'ariya' in b: return (66,63) if rng<250 else (91,87)
    if make=='Nissan' and 'leaf' in b:
        if year>=2026: return (52,52) if rng<220 else (75,75)
        return (40,39) if rng<200 else (62,60)
    if make=='Toyota' and b=='c-hr' and year>=2026: return (74.7,74.7)
    if make=='Toyota' and b=='bz' and year>=2026: return (57.7,57.7) if '200 ah' in m else (74.7,74.7)
    if make=='Dodge' and 'charger' in b: return (100.5,94)
    if make=='Jeep' and 'wagoneer' in b: return (100.5,94)
    if make=='Fiat' and '500' in b: return (42,37.3)
    if make=='Mini' and 'countryman' in b: return (66.5,64.6)
    if make=='Mini' and ('cooper' in b or 'hardtop' in b): return (54.2,49.2)
    return None
def kw(make,base,model,usable,rng,year):
    b=base.lower();m=model.lower()
    if make in('GMC','Chevrolet') and ('sierra' in b or 'silverado' in b): return 220 if (year>=2025 and rng<300) else 300 if (year>=2025 and rng<430) else 350
    T=[('Tesla','cybertruck',325),('Tesla','',250),('Rivian','r2',160),('Rivian','',220),('Chevrolet','bolt',150),('Chevrolet','blazer',190),('Chevrolet','equinox',150),
    ('GMC','',300),('Cadillac','escalade',350),('Cadillac','optiq',150),('Cadillac','',190),('Kia','niro',85),('Kia','ev9',230),('Kia','',260),('Hyundai','kona',100),('Hyundai','ioniq 9',230),('Hyundai','',260),('Genesis','',240),
    ('Ford','lightning',155),('Ford','f150',155),('Ford','transit',115),('Ford','',150),('Volkswagen','buzz',200),('Volkswagen','',175),('Audi','q4',175),('Audi','q8',170),('Audi','e-tron gt',320),('Audi','',270),
    ('Porsche','cayenne',400),('Porsche','macan',270),('Porsche','',320),('BMW','ix3',400),('BMW','i7',195),('BMW','ix',195),('BMW','',205),('Mercedes-Benz','eqb',100),('Mercedes-Benz','eqe',170),('Mercedes-Benz','cla',320),('Mercedes-Benz','',200),
    ('Volvo','ex30',153),('Volvo','ex90',250),('Volvo','',200),('Polestar','3',250),('Polestar','4',200),('Polestar','',205),('Lucid','gravity',400),('Lucid','',300),('Toyota','',150),('Lexus','',150),('Subaru','',150),('Nissan','ariya',130),('Nissan','leaf',150),
    ('Dodge','',183),('Jeep','',160),('Maserati','granturismo',270),('Maserati','',150),('Rolls-Royce','',195),('VinFast','',160),('Mini','countryman',130),('Mini','',95),('Honda','',150),('Acura','',190),('Fiat','',85),('Bugatti Rimac','',500)]
    if make=='Tesla' and usable<68 and 'cyber' not in b: return 170
    if make=='Kia' and b=='ev9': return 210 if ('standard' in m or 'rwd' in m) else 230
    if make=='Nissan' and 'leaf' in b and year<2026: return 50
    for mk,s,k in T:
        if mk==make and s in b.replace('-',''): return k
    return 150
def t1080(make,base,model,year,rng):
    b=base.lower();m=model.lower()
    if make=='Kia' and b=='ev9': return 20 if 'standard' in m else 24
    if make=='Kia' and b=='ev6': return 18 if year<=2024 else 20
    if make=='Hyundai' and b=='ioniq 5': return 18 if year<=2024 else 20
    if make=='Hyundai' and b=='ioniq 6': return 18
    if make=='Hyundai' and b=='ioniq 9': return 24
    if make=='Genesis' and b=='gv60': return 18
    if make=='Rivian' and b=='r2': return 29
    return 0
def alias(make,base,model,rng):
    b=base.lower();m=model.lower()
    if make=='Kia' and b=='ev9':
        if 'standard' in m: return 'Light'
        if 'gt-line' in m: return 'GT-Line'
        if 'long range rwd' in m: return 'Light Long Range'
        if 'long range awd' in m: return 'Wind / Land'
    if make=='GMC' and 'sierra' in b:
        return 'Elevation or Denali, Standard Range' if rng<300 else 'Elevation, AT4 or Denali, Extended Range' if rng<430 else 'AT4 or Denali, Max Range'
    if make=='Chevrolet' and 'silverado' in b:
        return 'Standard Range' if rng<300 else 'Extended Range' if rng<430 else 'Max Range'
    return ''
out={}
for x in rows:
    make=MK.get(x['make'],x['make']);base=x['baseModel'].strip();base=base.title() if base.isupper() and len(base)>3 else base
    mdl=x['model'];w=mdl.split(' ')[0]
    if w.isupper() and w.lower()==base.lower(): mdl=base+mdl[len(w):]
    rng=float(x['range'] or 0);cE=float(x['combE'] or 0);yr=int(x['year'])
    if not rng or not cE: continue
    sp=spec(make,base,mdl,yr,rng)
    if sp: gross,usable,est=sp[0],sp[1],0
    else: usable=round(rng*cE/100*.89,1);gross=None;est=1
    eff=round(.92*rng/usable,2)
    key=(make,base,yr,mdl,DR(x['drive']),int(rng))
    out[key]=[make,base,yr,mdl,DR(x['drive']),int(rng),usable,eff,kw(make,base,mdl,usable,rng,yr),gross,est,alias(make,base,mdl,rng),t1080(make,base,mdl,yr,rng),BODY(x['VClass'])]
# ---- dealer trim names (what's on the window sticker), mapped from EPA configurations
import re as _r2
def dealer(mk,b,y,m,dr,rng,gross):
    b=b.lower();m=m.lower();w=lambda x:_r2.search(r'\b'+x+r'\b',m)
    if mk=='Ford' and b=='mustang mach-e' and y>=2024:
        if 'rally' in m: return ['Rally']
        if w('gt'): return ['GT']
        ext='extended' in m
        if dr=='RWD': return ['Premium RWD Extended Range'] if ext else ['Select RWD','Premium RWD']
        return ['Premium AWD Extended Range'] if ext else ['Select AWD','Premium AWD']
    if mk=='Ford' and 'lightning' in b and y>=2024:
        if 'platinum' in m or 'er2' in m: return ['Platinum']
        if 'pro' in m: return ['Pro Extended Range'] if (gross or 0)>100 else ['Pro Standard Range']
        return ['Pro Standard Range','XLT Standard Range'] if (gross or 0)<100 else ['XLT Extended Range','Flash','Lariat']
    if mk=='Chevrolet' and b=='equinox' and y>=2024: return ['LT '+dr,'RS '+dr]
    if mk=='Chevrolet' and b=='blazer' and y>=2024:
        if w('ss'): return ['SS']
        if dr=='RWD': return ['RS RWD']
        if dr=='FWD': return ['RS FWD'] if '22' in m else ['LT FWD']
        return ['LT AWD','RS AWD']
    if mk=='Chevrolet' and b=='silverado':
        c=m.replace(' ','')
        if y==2024: return ['WT Max Range'] if rng>=440 else ['RST First Edition']
        if y==2025:
            if '2wt' in c: return ['WT Standard Range']
            if '5wt' in c: return ['WT Extended Range']
            if '8wt' in c: return ['WT Max Range']
            return ['LT Extended Range'] if '11kw' in c else ['RST Extended Range','Trail Boss Extended Range']
        if 'maxrangewt' in c: return ['WT Max Range']
        if 'extrangewt' in c: return ['WT Extended Range']
        if 'stdrangewt' in c: return ['WT Standard Range']
        if 'stdrange' in c: return ['LT Standard Range']
        if 'extrange' in c:
            if y>=2027: return ['LT Extended Range','RST Extended Range','Trail Boss Extended Range']
            return ['LT Extended Range'] if '11kw' in c else ['RST Extended Range','Trail Boss Extended Range']
    if mk=='Hyundai' and b=='ioniq 5' and y>=2025:
        if 'standard' in m: return ['SE Standard Range RWD']
        if 'xrt' in m: return ['XRT AWD']
        if m.endswith(' n') or w('n'): return ['N']
        if dr=='RWD': return ['SE RWD','SEL RWD','Limited RWD']
        return ['Limited AWD'] if '20' in m else ['SE AWD','SEL AWD']
    if mk=='Hyundai' and b=='ioniq 6' and y>=2025:
        if 'standard' in m: return ['SE Standard Range RWD']
        if m.endswith(' n') or w('n'): return ['N']
        if dr=='RWD': return ['SEL RWD','Limited RWD'] if '20' in m else ['SE RWD']
        return ['SEL AWD','Limited AWD'] if '20' in m else ['SE AWD']
    if mk=='Hyundai' and b=='ioniq 9':
        if dr=='RWD': return ['S RWD']
        if 'performance' in m: return ['Performance Limited AWD','Performance Calligraphy AWD']
        return ['SE AWD','SEL AWD']
    if mk=='Hyundai' and b=='kona' and y>=2024:
        if 'standard' in m: return ['SE']
        return ['Limited'] if '19' in m else ['SEL']
    if mk=='Kia' and b=='ev6' and y>=2025:
        if 'standard' in m: return ['Light RWD']
        if 'long range rwd' in m: return ['Light Long Range RWD']
        if w('gt') and 'gt-line' not in m: return ['GT']
        return ['GT-Line AWD'] if '20' in m else ['Wind AWD']
    if mk=='Kia' and b=='niro' and y>=2023: return ['Wind','Wave']
    if mk=='Honda' and b=='prologue':
        if 'elite' in m: return ['Elite AWD']
        return ['EX AWD','Touring AWD'] if dr=='AWD' else ['EX FWD','Touring FWD']
    if mk=='Acura' and b=='zdx':
        if 'type s' in m: return ['Type S AWD']
        return ['A-Spec AWD'] if dr=='AWD' else ['A-Spec RWD']
    if mk=='Cadillac' and b=='lyriq' and y>=2024:
        if 'v series' in m or 'v-series' in m: return ['Lyriq-V']
        if 'hearse' in m or 'pawd' in m: return None
        return ['Luxury '+dr,'Sport '+dr]
    if mk=='Cadillac' and b=='optiq':
        if 'v series' in m or 'v-series' in m: return ['Optiq-V']
        return ['Luxury '+dr,'Sport '+dr]
    if mk=='Cadillac' and b=='vistiq': return ['Luxury','Sport','Platinum']
    if mk=='Volkswagen' and 'buzz' in b: return ['Pro S 4Motion','Pro S Plus 4Motion'] if '4motion' in m else ['Pro S RWD','Pro S Plus RWD']
    if mk=='Volkswagen' and 'id.4' in b.replace(' ','') and (gross or 99)<70: return ['Standard RWD']
    if mk=='Toyota' and b=='bz' and y>=2026:
        if 'woodland' in m: return ['Woodland AWD']
        if 'limited' in m: return 'SKIP' if '200 ah' in m else ['Limited '+dr]
        if dr=='AWD': return ['XLE AWD']
        return ['XLE FWD'] if '200 ah' in m else ['XLE Plus FWD']
    if mk=='Toyota' and b=='c-hr' and y>=2026: return ['XSE AWD'] if '20' in m else ['SE AWD']
    if mk=='Nissan' and b=='ariya':
        if 'platinum' in m: return ['Platinum+ e-4ORCE']
        small=(gross or 99)<80
        if 'e-4orce' in m: return ['Engage e-4ORCE'] if small else ['Evolve+ e-4ORCE','Empower+ e-4ORCE']
        return ['Engage FWD'] if small else ['Venture+ FWD','Evolve+ FWD']
    if mk=='Nissan' and b=='leaf' and y>=2026:
        if 'steel' in m: return ['S+']
        if 'alloy' in m: return ['SV+']
        if '19' in m: return ['Platinum+']
    return None
CURATED=set()
# ---- simple display names: [.., 13 trim label]
RENAME={('GMC','Sierra'):'Sierra EV',('Chevrolet','Silverado'):'Silverado EV',('Chevrolet','Equinox'):'Equinox EV',('Chevrolet','Blazer'):'Blazer EV'}
import re as _re
def clean(t):
    t=_re.sub(r'\(?\s*\d+(\.\d+)?\s*kW\s*(Charger|Chgr|charger)\s*\)?','',t)
    t=_re.sub(r'\(?(\d\d)\s*-?\s*(inch|in\.?|in)\s*(alloy|steel)?\s*(Wheels|wheels|Wheel)?\)?',lambda m:'('+m.group(1)+'-inch '+((m.group(3)+' ') if m.group(3) else '')+'wheels)',t)
    t=_re.sub(r'\(energy capacity[^)]*\)','',t)
    t=_re.sub(r'\b(\d{3})/(\d{2})[A-Z]*R(\d{2})\b[^)]*','',t)
    t=_re.sub(r'All-Season \(M\+S\)|Aero-Design wheel \(\d+/\d+\)|\bwith\s*(?=\()','',t)
    t=t.replace('wheels)AT)','wheels, all-terrain tires)').replace('wheels) AT)','wheels, all-terrain tires)').replace('wheels)UHP)','wheels, performance tires)').replace('wheels) UHP)','wheels, performance tires)')
    t=t.replace('Perf Battery Plus','Performance Battery Plus').replace('G Touring','Grand Touring')
    def _wt(m):
        x=m.group(2).strip().strip(',').strip()
        x=_re.sub(r'(?i)^tires?$','',x).replace(' Tires','').replace(' tires','').strip()
        return '('+m.group(1)+'-inch wheels'+(', '+x.lower()+' tires' if x else '')+')'
    t=_re.sub(r'\((\d\d)-inch wheels\)\s*([^()]*?)\)',_wt,t)
    t=_re.sub(r'(\S)\(',r'\1 (',t)
    t=_re.sub(r'^EV\s+','',t.strip())
    words=[]
    for w in t.split():
        if w.isupper() and len(w)>4 and w not in('AWD','RWD','FWD','4WD','GT-LINE','XRT','EQ') and not any(ch.isdigit() for ch in w): w=w.title()
        words.append(w)
    t=' '.join(words).replace('V Series','V-Series').replace('( ','(').replace(' )',')').replace('()','')
    t=_re.sub(r'\)(?=[A-Za-z])',') ',t).replace(', - tires','').replace(', -','')
    return _re.sub(r'\s+',' ',t).strip(' -,')
def trim_label(r):
    t=r[3]
    for pre in (r[1]+' ',RENAME.get((r[0],r[1]),'@@')+' ',r[1].replace('-',' ')+' '):
        if t.lower().startswith(pre.lower()): t=t[len(pre):]
    t=clean(t)
    if not t or t.lower()==r[1].lower(): t='Base'
    return t
rows2=[]
for r in out.values():
    r=r[:13]+[trim_label(r),r[13]]
    if r[0]=='Kia' and r[1]=='EV9':
        m=r[3].lower()
        if 'gt-line' in m: r[13]='GT-Line'
        elif 'ev9 gt' in m: r[13]='GT'
        elif 'standard' in m: r[13]='Light'
        elif 'long range rwd' in m: r[13]='Light Long Range'
        elif 'long range awd' in m:
            rows2.append(r[:13]+['Wind',r[14]]);r=r[:13]+['Land',r[14]]
        r[11]=''
    if r[0]=='GMC' and r[1]=='Sierra': continue   # replaced below with GMC's real trims
    dn=dealer(r[0],r[1],r[2],r[3],r[4],r[5],r[9])
    if dn=='SKIP': continue
    if dn:
        r[1]=RENAME.get((r[0],r[1]),r[1])
        for n in dn:
            q=r[:13]+[n,r[14]];CURATED.add(id(q));rows2.append(q)
        continue
    r[1]=RENAME.get((r[0],r[1]),r[1])
    rows2.append(r)
def gm(year,trim,rng,pack,kwp):
    g,u={'std':(120,119),'ext':(170,170),'max':(205,205)}[pack]
    return ['GMC','Sierra EV',year,'Sierra EV '+trim,'4WD',rng,u,round(.92*rng/u,2),kwp,g,0,'',0,trim,'Pickup']
SIERRA={2024:[('Denali Edition 1 Max Range',440,'max',350)],
 2025:[('Denali Extended Range',390,'ext',350),('Denali Max Range',440,'max',350)],
 2026:[('Elevation Standard Range',283,'std',220),('Elevation Extended Range',410,'ext',300),('AT4 Extended Range',385,'ext',350),('AT4 Max Range',478,'max',350),('Denali Standard Range',283,'std',220),('Denali Extended Range',385,'ext',350),('Denali Max Range',478,'max',350)],
 2027:[('Elevation Standard Range',283,'std',220),('Elevation Extended Range',396,'ext',300),('AT4 Extended Range',396,'ext',350),('AT4 Max Range',478,'max',350),('Denali Extended Range',396,'ext',350),('Denali Max Range',478,'max',350)]}
for y,lst in SIERRA.items():
    for t,rg,pk,k in lst: rows2.append(gm(y,t,rg,pk,k))
# vehicles exempt from EPA testing (over 8,500 lb GVWR): maker-published specs
def man(make,base,year,trim,drive,rng,kwh,kwp,body,t=0):
    return [make,base,year,base+' '+trim,drive,rng,kwh,round(.92*rng/kwh,2),kwp,kwh,0,'',t,trim,body]
for y in (2025,2026,2027):
    for t in ('Luxury','Sport','Premium Luxury','Premium Sport'):
        rows2.append(man('Cadillac','Escalade IQ',y,t,'AWD',460 if y==2025 else 465,205,350,'SUV'))
        if y>=2026: rows2.append(man('Cadillac','Escalade IQL',y,t,'AWD',460,205,350,'SUV'))
for y in (2022,2023): rows2.append(man('Ford','E-Transit',y,'Cargo Van','RWD',126,68,115,'Van'))
for y in (2024,2025,2026,2027): rows2.append(man('Ford','E-Transit',y,'Cargo Van','RWD',159,89,176,'Van'))
for y in (2025,2026): rows2.append(man('Ram','ProMaster EV',y,'Cargo Van','FWD',162,110,150,'Van'))
for y in (2024,2025,2026):
    rows2.append(man('Rivian','Commercial Van',y,'Delivery 500','FWD',161,100,100,'Van'))
    rows2.append(man('Rivian','Commercial Van',y,'Delivery 700','FWD',160,100,100,'Van'))
# LiveWire motorcycles (SAE J2982 ranges; planner uses ~65 mph highway range)
def moto(make,model,y,r65,usable,gross,kwp,t,dc):
    return [make,model,y,model,'RWD',r65,usable,round(r65/usable,2),kwp,gross,0,'',t,model,'Motorcycle',dc]
for y in (2020,2021): rows2.append(moto('Harley-Davidson','LiveWire',y,78,14,15.5,25,0,1))
for y in (2022,2023,2024,2025): rows2.append(moto('LiveWire','LiveWire ONE',y,78,14,15.4,25,0,1))
for y in (2024,2025,2026): rows2.append(moto('LiveWire','S2 Del Mar',y,50,10,10.5,6,91,0))
for y in (2024,2025,2026): rows2.append(moto('LiveWire','S2 Mulholland',y,52,10,10.5,6,91,0))
for y in (2025,2026): rows2.append(moto('LiveWire','S2 Alpinista',y,51,10,10.5,6,91,0))
# drive in name when a model-year mixes drivetrains; merge duplicates (keep best range)
import collections as _c
drives=_c.defaultdict(set)
for r in rows2: drives[(r[0],r[1],r[2])].add(r[4])
best={}
for r in rows2:
    lab=r[13]
    if id(r) not in CURATED and (r[0],r[1]) not in (('Kia','EV9'),('GMC','Sierra EV')) and len(drives[(r[0],r[1],r[2])])>1 and not _re.search(r'\b(AWD|RWD|FWD|4WD|e-4ORCE|4motion|xDrive|Dual|Tri|Quad|Performance)\b',lab,_re.I): lab=(lab+' '+r[4]) if lab!='Base' else r[4]
    r[13]=lab
    k=(r[0],r[1],r[2],lab.lower(),r[9] or round(r[6]/5))
    if k not in best or r[5]>best[k][5]: best[k]=r
rows2=list(best.values())
L=sorted(rows2,key=lambda r:(r[0],r[1],-r[2],r[13]))
json.dump(L,open(sys.argv[2],'w'),separators=(',',':'))
print(len(L),'with published battery',sum(1 for r in L if not r[10]))
for r in L:
    if (r[1] in('Sierra EV','EV9') and r[2]==2026): print(r[13],r[9],r[5],r[8])
