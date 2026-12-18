import csv
import json
import os

os.makedirs('api', exist_ok=True)

def csv_to_json(csv_path, json_path, list_fields=None, bool_fields=None, int_fields=None):
    if list_fields is None:
        list_fields = []
    if bool_fields is None:
        bool_fields = []
    if int_fields is None:
        int_fields = []
        
    data = []
    if not os.path.exists(csv_path):
        return
        
    with open(csv_path, mode='r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            item = {}
            for k, v in row.items():
                if v == '' or v is None:
                    item[k] = None
                elif k in list_fields:
                    item[k] = [x.strip() for x in v.split(';') if x.strip()]
                elif k in bool_fields:
                    item[k] = v.upper() == 'TRUE'
                elif k in int_fields:
                    item[k] = int(v)
                else:
                    item[k] = v
            data.append(item)
            
    with open(json_path, mode='w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

# Channels API
csv_to_json(
    'data/channels.csv', 
    'api/channels.json', 
    list_fields=['alt_names', 'owners', 'categories'], 
    bool_fields=['is_nsfw']
)

# Feeds API
csv_to_json(
    'data/feeds.csv', 
    'api/feeds.json', 
    list_fields=['alt_names', 'broadcast_area', 'timezones', 'languages'], 
    bool_fields=['is_main']
)

# Logos API
csv_to_json(
    'data/logos.csv', 
    'api/logos.json', 
    list_fields=['tags'], 
    int_fields=['width', 'height']
)

print("API files generated successfully!")
