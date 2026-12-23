from pathlib import Path
hp = Path('index.html')
h = hp.read_text(encoding='utf-8')

# 1. Significant conditions
old = 'ntfyPublish(`${icao} — significant conditions`,body,[\'zap\'],4);'
new = 'ntfyPublishActive(`${icao} — significant conditions`,body,[\'zap\'],4);'
if old in h:
    h = h.replace(old, new, 1)
    print('significant -> Active')
else:
    print('WARN significant')

# 2. TNCA (multiline)
old = "ntfyPublish(\n          'TNCA — '+(tncaGust&&tsPresent?'gust + TS':(tncaGust?'gust > 35kt':'thunderstorm')),"
new = "ntfyPublishActive(\n          'TNCA — '+(tncaGust&&tsPresent?'gust + TS':(tncaGust?'gust > 35kt':'thunderstorm')),"
if old in h:
    h = h.replace(old, new, 1)
    print('TNCA -> Active')
else:
    print('WARN TNCA')

# 3. SPECI
old = "ntfyPublish('SPECI — '+icao, tStr+' — special report issued.\\n'+(metarLine||parsed.raw||''), ['zap'], 4);"
new = "ntfyPublishActive('SPECI — '+icao, tStr+' — special report issued.\\n'+(metarLine||parsed.raw||''), ['zap'], 4);"
if old in h:
    h = h.replace(old, new, 1)
    print('SPECI -> Active')
else:
    print('WARN SPECI')

# 4. Radiosonde
old = "ntfyPublish('New TNCC radiosonde',"
new = "ntfyPublishActive('New TNCC radiosonde',"
if old in h:
    h = h.replace(old, new, 1)
    print('radiosonde -> Active')
else:
    print('WARN radiosonde')

# 5. SPECI detection: also match raw starting with SPECI
old = '''        const minute=parseInt(sm[3],10);
        const routine=(typeof SPECI_ROUTINE_MIN!=='undefined'&&SPECI_ROUTINE_MIN[icao]!=null)?SPECI_ROUTINE_MIN[icao]:0;
        if(minute!==routine){'''
new = '''        const minute=parseInt(sm[3],10);
        const routine=(typeof SPECI_ROUTINE_MIN!=='undefined'&&SPECI_ROUTINE_MIN[icao]!=null)?SPECI_ROUTINE_MIN[icao]:0;
        const startsWithSpeci=/^SPECI\\b/i.test(String(metarLine||'').trim());
        if(minute!==routine || startsWithSpeci){'''
if old in h:
    h = h.replace(old, new, 1)
    print('SPECI detection expanded')
else:
    print('WARN SPECI detection')

# 6. Desktop METAR table polish
desktop = '''
@media(min-width:1400px){
  td.station{font-size:var(--fs-29);}
  td.time{font-size:var(--fs-20);}
  td.wind{font-size:var(--fs-21);}
  td.clouds{font-size:var(--fs-20);}
}
'''
marker = '@media(min-width:1400px){.page{padding:16px 34px;}}'
if marker in h and 'td.station{font-size:var(--fs-29)' not in h:
    h = h.replace(marker, marker + desktop, 1)
    print('desktop polish added')
else:
    print('WARN desktop')

hp.write_text(h, encoding='utf-8')
print('ntfyPublishActive calls:', h.count('ntfyPublishActive('))
print('startsWithSpeci:', 'startsWithSpeci' in h)
print('desktop:', 'td.station{font-size:var(--fs-29)' in h)
