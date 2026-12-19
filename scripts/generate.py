import csv, json, os

def load(n):
    with open(f'data/{n}.csv', encoding='utf-8') as f:
        return list(csv.DictReader(f))

os.makedirs('api', exist_ok=True)
os.makedirs('locales/en', exist_ok=True)

for name in ['channels', 'feeds', 'streams', 'logos', 'categories', 'countries', 'languages', 'regions', 'subdivisions', 'timezones', 'guides', 'blocklist']:
    data = load(name)
    with open(f'api/{name}.json', 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    with open(f'locales/en/{name}.json', 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

print('API Done')
