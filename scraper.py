with open("epg.xml", "w", encoding="utf-8") as f:
    f.write(final_xml)

with gzip.open("epg.xml.gz", "wb") as f_gz:
    f_gz.write(final_xml.encode("utf-8"))

print("Successfully saved merged epg.xml and epg.xml.gz!")

# 5. SAB JOD KE - data + api + locales/en AUTO
import csv
import json
import os
import glob

os.makedirs("data", exist_ok=True)
os.makedirs("api", exist_ok=True)
os.makedirs("locales/en", exist_ok=True)

# --- A. guides.csv banao - CHANNELS + EPGSHARE se ---
rows = []
for ch in CHANNELS:
    if "tvgenie.in" in ch["url"]:
        site = "tvgenie.in"
        site_id = ch["url"].split("/")[-1].replace("-schedule", "")
    else:
        site = "intvschedule.com"
        site_id = ch["url"].rstrip("/").split("/")[-1]
    rows.append({"site": site, "lang": "en", "channel": ch["id"], "feed": "", "site_id": site_id, "site_name": ch["name"]})

for source in EPGSHARE_SOURCES:
    for cid in sorted(source["channels"]):
        rows.append({"site": "epgshare01.online", "lang": "en", "channel": cid, "feed": "", "site_id": cid, "site_name": cid})

with open("data/guides.csv", "w", encoding="utf-8", newline="") as f:
    w = csv.DictWriter(f, fieldnames=["site","lang","channel","feed","site_id","site_name"])
    w.writeheader()
    w.writerows(rows)
print(f"data/guides.csv ban gaya: {len(rows)}")

# --- B. data/*.csv -> api/*.json - SAB KA ---
for csv_file in glob.glob("data/*.csv"):
    name = os.path.basename(csv_file).replace(".csv", "")
    with open(csv_file, encoding="utf-8") as f:
        data_rows = list(csv.DictReader(f))
    with open(f"api/{name}.json", "w", encoding="utf-8") as f:
        json.dump(data_rows, f, indent=2, ensure_ascii=False)
    print(f"api/{name}.json ban gaya: {len(data_rows)}")

# --- C. locales/en/*.json - SAB KA ---
# locales me sirf id -> name ka map hota hai
for csv_file in glob.glob("data/*.csv"):
    name = os.path.basename(csv_file).replace(".csv", "")
    # sirf jinme naam wala column hai, unka banao
    with open(csv_file, encoding="utf-8") as f:
        reader = csv.DictReader(f)
        if not reader.fieldnames:
            continue
        # pehla column = id, dusra ya name wala = naam
        id_col = reader.fieldnames[0]
        name_col = None
        for c in ["name", "site_name", "label", "title"]:
            if c in reader.fieldnames:
                name_col = c
                break
        if not name_col:
            continue
        trans = {}
        for r in reader:
            if r.get(id_col):
                trans[r[id_col]] = r.get(name_col, "")
    if trans:
        with open(f"locales/en/{name}.json", "w", encoding="utf-8") as f:
            json.dump(trans, f, indent=2, ensure_ascii=False)
        print(f"locales/en/{name}.json ban gaya: {len(trans)}")

print("SAB HO GAYA - data + api + locales/en")
