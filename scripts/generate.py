import csv, json, os

def read(name):
    with open(f'data/{name}.csv', encoding='utf-8') as f:
        return list(csv.DictReader(f))

channels = read('channels')
feeds = read('feeds')
logos = read('logos')
streams = read('streams')

os.makedirs('api', exist_ok=True)
for name in ['channels','feeds','logos','streams','categories','countries','languages','regions','timezones','subdivisions']:
    with open(f'api/{name}.json','w',encoding='utf-8') as f:
        json.dump(read(name), f, ensure_ascii=False, indent=2)

ch = {c['id']: c for c in channels}
fd = {(f['channel'], f['id']): f for f in feeds}
lg = {(l['channel'], l['feed']): l['url'] for l in logos}
lang = {l['code']: l['name'] for l in read('languages')}
cat = {c['id']: c['name'] for c in read('categories')}

lines = ['#EXTM3U x-tvg-url="https://settop-box.github.io/fta/epg.xml"']
for s in streams:
    c = ch.get(s['channel'])
    f = fd.get((s['channel'], s['feed']))
    if not c or not f:
        continue
    tvg_id = s['channel'] if f['is_main'] == 'TRUE' else f"{s['channel']}@{s['feed']}"
    language = lang.get(f['languages'].split(';')[0], '')
    group = cat.get(c['categories'].split(';')[0], 'General')
    logo = lg.get((s['channel'], s['feed']), '')
    lines.append(f'#EXTINF:-1 tvg-id="{tvg_id}" tvg-name="{s["title"]}" tvg-logo="{logo}" tvg-country="{c["country"]}" tvg-language="{language}" group-title="{group}",{s["title"]}')
    lines.append(s['url'])

with open('api/index.m3u','w',encoding='utf-8') as f:
    f.write('\n'.join(lines) + '\n')
print('Done', len(streams), 'streams')
