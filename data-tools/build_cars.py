import csv,json,re,sys
YEARS=('2024','2025','2026','2027')
rows=[x for x in csv.DictReader(open(sys.argv[1],encoding='latin-1')) if x['atvType']=='EV' and x['year'] in YEARS and 'robo' not in x['model'].lower()]
MK={'Vinfast':'VinFast','MINI':'Mini'}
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
        if 'grand touring' in m: return (112,112)
        if 'touring' in m: return (92,92)
        if 'pure' in m: return (84,84)
    if make=='Volkswagen' and 'id.4' in b.replace(' ',''): return (62,58) if 'standard' in m else (82,77)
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
    out[key]=[make,base,yr,mdl,DR(x['drive']),int(rng),usable,eff,kw(make,base,mdl,usable,rng,yr),gross,est,alias(make,base,mdl,rng),t1080(make,base,mdl,yr,rng)]
L=sorted(out.values(),key=lambda r:(r[0],r[1],-r[2],r[3],-r[5]))
json.dump(L,open(sys.argv[2],'w'),separators=(',',':'))
print(len(L),'with published battery',sum(1 for r in L if not r[10]))
for r in L:
    if (r[1] in('Sierra','EV9') and r[2]==2026): print(r)
