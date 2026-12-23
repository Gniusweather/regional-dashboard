from pathlib import Path
hp = Path('index.html')
h = hp.read_text(encoding='utf-8')

# 1. Route operational alerts through quiet-hours wrapper
# Significant conditions
old = "ntfyPublish(`${icao} — significant conditions`,body,['zap'],4);"
new = "ntfyPublishActive(`${icao} — significant conditions`,body,['zap'],4);"
if old in h:
    h = h.replace(old, new, 1)
    print('significant -> Active')
else:
    print('WARN significant')

# TNCA gust/TS
old = "ntfyPublish(\n          'TNCA — '+(tncaGust&&tsPresent?'gust + TS':(tncaGust?'gust > 35kt':'thunderstorm')),"
new = "ntfyPublishActive(\n          'TNCA — '+(tncaGust&&tsPresent?'gust + TS':(tncaGust?'gust > 35kt':'thunderstorm')),"
if old in h:
    h = h.replace(old, new, 1)
    print('TNCA -> Active')
else:
    # try single line form
    old2 = "ntfyPublish('TNCA — '+(tncaGust&&tsPresent?'gust + TS':(tncaGust?'gust > 35kt':'thunderstorm')),"
    if old2 in h:
        h = h.replace(old2, old2.replace('ntfyPublish(', 'ntfyPublishActive('), 1)
        print('TNCA single -> Active')
    else:
        print('WARN TNCA')

# SPECI
old = "ntfyPublish('SPECI — '+icao, tStr+' — special report issued.\\n'+(metarLine||parsed.raw||''), ['zap'], 4);"
new = "ntfyPublishActive('SPECI — '+icao, tStr+' — special report issued.\\n'+(metarLine||parsed.raw||''), ['zap'], 4);"
if old in h:
    h = h.replace(old, new, 1)
    print('SPECI -> Active')
else:
    print('WARN SPECI ntfy')

# New radiosonde
old = "ntfyPublish('New TNCC radiosonde',"
new = "ntfyPublishActive('New TNCC radiosonde',"
if old in h:
    h = h.replace(old, new, 1)
    print('radiosonde -> Active')
else:
    print('WARN radiosonde')

# 2. SPECI detection: also treat raw starting with SPECI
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

# 3. Desktop polish for METAR table
desktop = '''
@media(min-width:1400px){
  td.station{font-size:var(--fs-29);}
  td.time{font-size:var(--fs-20);}
  td.wind{font-size:var(--fs-21);}
  td.clouds{font-size:var(--fs-20);}
  td.vis, td.wx, td.qnh{font-size:var(--fs-18);}
}
'''
marker = '@media(min-width:1400px){.page{padding:16px 34px;}}'
if marker in h and 'td.station{font-size:var(--fs-29)' not in h:
    h = h.replace(marker, marker + desktop, 1)
    print('desktop table polish added')
else:
    print('WARN desktop marker or already present')

hp.write_text(h, encoding='utf-8')
print('done')
print('ntfyPublishActive uses:', h.count('ntfyPublishActive('))
