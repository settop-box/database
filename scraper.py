import requests
from bs4 import BeautifulSoup
from datetime import datetime, timezone, timedelta
import re
import gzip
import html
import xml.etree.ElementTree as ET
import io
import csv
import json
import os

# ==========================================
# 1. TVGENIE + INTV CHANNELS
# ==========================================
CHANNELS = [
    {"id": "RishteyCineplex.in", "name": "Rishtey Cineplex", "logo": "https://b-cdn.net", "url": "https://tvgenie.in/rishtey-cineplex-schedule"},
    {"id": "SonyMax.in", "name": "Sony Max", "logo": "https://imagekit.io", "url": "https://tvgenie.in/sony-max-schedule"},
    {"id": "SonyMax2.in", "name": "Sony Max 2", "logo": "https://imagekit.io", "url": "https://tvgenie.in/sony-max-2-schedule"},
    {"id": "ZeeCinema.in", "name": "Zee Cinema", "logo": "https://imagekit.io", "url": "https://tvgenie.in/zee-cinema-schedule"},
    {"id": "ZeeBollywood.in", "name": "Zee Bollywood", "logo": "https://imagekit.io", "url": "https://tvgenie.in/zee-bollywood-schedule"},
    {"id": "ZeeAnmolCinema.in", "name": "Zee Anmol Cinema", "logo": "https://imagekit.io", "url": "https://tvgenie.in/zee-anmol-cinema-schedule"},
    {"id": "StarGold.in", "name": "Star Gold", "logo": "https://imagekit.io", "url": "https://tvgenie.in/star-gold-schedule"},
    {"id": "StarGold2.in", "name": "Star Gold 2", "logo": "https://imagekit.io", "url": "https://tvgenie.in/star-gold-2-schedule"},
    {"id": "StarPlus.in", "name": "Star Plus", "logo": "https://imagekit.io", "url": "https://tvgenie.in/star-plus-schedule"},
    {"id": "ZeeTV.in", "name": "Zee TV", "logo": "https://imagekit.io", "url": "https://tvgenie.in/zee-tv-schedule"},
    {"id": "Colors.in", "name": "Colors TV", "logo": "https://imagekit.io", "url": "https://tvgenie.in/colors-schedule"},
    {"id": "SonySAB.in", "name": "Sony SAB", "logo": "https://imagekit.io", "url": "https://tvgenie.in/sony-sab-schedule"},
    {"id": "MTVHD.in", "name": "MTV HD", "logo": "https://imagekit.io", "url": "https://tvgenie.in/mtv-hd-schedule"},
    {"id": "CartoonNetwork.in", "name": "Cartoon Network", "logo": "https://imagekit.io", "url": "https://tvgenie.in/cartoon-network-schedule"},
    {"id": "Pogo.in", "name": "Pogo", "logo": "https://imagekit.io", "url": "https://tvgenie.in/pogo-schedule"},
    {"id": "Hungama.in", "name": "Hungama", "logo": "https://imagekit.io", "url": "https://tvgenie.in/hungama-schedule"},
    {"id": "AndPictures.in", "name": "And Pictures", "logo": "https://ik.imagekit.io/settopboxfta/And_Pictures.png", "url": "https://intvschedule.com/channel/and-pictures/"},
    {"id": "AndFlixHD.in", "name": "And Flix HD", "logo": "https://ik.imagekit.io/settopboxfta/And_Flix_HD.png", "url": "https://intvschedule.com/channel/and-flix-hd/"},
    {"id": "AndTV.in", "name": "And TV", "logo": "https://ik.imagekit.io/settopboxfta/And_TV.png", "url": "https://intvschedule.com/channel/and-tv/"},
    {"id": "10TV.in", "name": "10TV", "logo": "https://ik.imagekit.io/settopboxfta/10_TV.png", "url": "https://intvschedule.com/channel/10tv/"},
    {"id": "4TVNews.in", "name": "4TV News", "logo": "https://ik.imagekit.io/settopboxfta/4_TV_News.png", "url": "https://intvschedule.com/channel/4tv-news/"},
    {"id": "9XJhakaas.in", "name": "9X Jhakaas", "logo": "https://ik.imagekit.io/settopboxfta/9X_Jhakaas.png", "url": "https://intvschedule.com/channel/9x-jhakaas/"},
    {"id": "9XTashan.in", "name": "9X Tashan", "logo": "https://ik.imagekit.io/settopboxfta/9X_Tashan.png", "url": "https://intvschedule.com/channel/9x-tashan/"},
    {"id": "9XM.in", "name": "9XM", "logo": "https://ik.imagekit.io/settopboxfta/9XM.png", "url": "https://intvschedule.com/channel/9xm/"},
    {"id": "Aadinath.in", "name": "Aadinath", "logo": "https://ik.imagekit.io/settopboxfta/Aadinath_TV.png", "url": "https://intvschedule.com/channel/aadinath/"},
    {"id": "AajKiKhabar.in", "name": "Aaj Ki Khabar", "logo": "https://ik.imagekit.io/settopboxfta/Aaj_Ki_Khabar.png", "url": "https://intvschedule.com/channel/aaj-ki-khabar/"},
    {"id": "AajTakHD.in", "name": "Aaj Tak HD", "logo": "https://ik.imagekit.io/settopboxfta/Aaj_Tak_HD.png", "url": "https://intvschedule.com/channel/aaj-tak/"},
    {"id": "AajTak.in", "name": "Aaj Tak", "logo": "https://ik.imagekit.io/settopboxfta/Aaj_Tak.png", "url": "https://intvschedule.com/channel/aaj-tak/"},
    {"id": "AakashAath.in", "name": "Aakash Aath", "logo": "https://ik.imagekit.io/settopboxfta/Aakash_Aath.png", "url": "https://intvschedule.com/channel/aakash-aath/"},
    {"id": "AasthaBhajan.in", "name": "Aastha Bhajan", "logo": "https://ik.imagekit.io/settopboxfta/Aastha_Bhajan.png", "url": "https://intvschedule.com/channel/aastha-bhajan/"},
    {"id": "AasthaGujarati.in", "name": "Aastha Gujarati", "logo": "https://ik.imagekit.io/settopboxfta/Aastha_Gujarati.png", "url": "https://intvschedule.com/channel/aastha-gujarati/"},
    {"id": "AasthaKannada.in", "name": "Aastha Kannada", "logo": "https://ik.imagekit.io/settopboxfta/Aastha_Kannada.png", "url": "https://intvschedule.com/channel/aastha-kannada/"},
    {"id": "AasthaTelugu.in", "name": "Aastha Telugu", "logo": "https://ik.imagekit.io/settopboxfta/Aastha_Telugu.png", "url": "https://intvschedule.com/channel/aastha-telugu/"},
    {"id": "AasthaTVHD.in", "name": "Aastha TV HD", "logo": "https://ik.imagekit.io/settopboxfta/Aastha_TV_HD.png", "url": "https://intvschedule.com/channel/aastha/"},
    {"id": "AasthaTV.in", "name": "Aastha TV", "logo": "https://ik.imagekit.io/settopboxfta/Aastha_TV.png", "url": "https://intvschedule.com/channel/aastha/"},
    {"id": "ABCAustralia.in", "name": "ABC Australia", "logo": "https://ik.imagekit.io/settopboxfta/ABC_News_Australia.png", "url": "https://intvschedule.com/channel/abc-australia/"},
    {"id": "ABNAndhraJyothy.in", "name": "ABN Andhra Jyothy", "logo": "https://ik.imagekit.io/settopboxfta/ABN_Andhra_Jyoti.png", "url": "https://intvschedule.com/channel/abn-andhra-jyothy/"},
    {"id": "ABPAnanda.in", "name": "ABP Ananda", "logo": "https://ik.imagekit.io/settopboxfta/ABP_Ananda.png", "url": "https://intvschedule.com/channel/abp-ananda/"},
    {"id": "ABPAsmita.in", "name": "ABP Asmita", "logo": "https://ik.imagekit.io/settopboxfta/ABP_Asmita.png", "url": "https://intvschedule.com/channel/abp-asmita/"},
    {"id": "ABPMajha.in", "name": "ABP Majha", "logo": "https://ik.imagekit.io/settopboxfta/ABP_Majha.png", "url": "https://intvschedule.com/channel/abp-majha/"},
    {"id": "ABPNews.in", "name": "ABP News", "logo": "https://ik.imagekit.io/settopboxfta/ABP_News.png", "url": "https://intvschedule.com/channel/abp-news/"},
    {"id": "AdithyaTV.in", "name": "Adithya TV", "logo": "https://ik.imagekit.io/settopboxfta/Adithya_TV.png", "url": "https://intvschedule.com/channel/adithya-tv/"},
    {"id": "AlJazeeraEnglish.in", "name": "Al Jazeera English", "logo": "https://ik.imagekit.io/settopboxfta/Aljazeera.png", "url": "https://intvschedule.com/channel/al-jazeera-english/"},
    {"id": "Alankar.in", "name": "Alankar", "logo": "https://ik.imagekit.io/settopboxfta/Alankar.png", "url": "https://intvschedule.com/channel/alankar/"},
    {"id": "AllTimeMovies.in", "name": "All Time Movies", "logo": "https://ik.imagekit.io/settopboxfta/ALL_Time_MOVIES.png", "url": "https://intvschedule.com/channel/all-time-movies/"},
    {"id": "AmritaTV.in", "name": "Amrita TV", "logo": "https://ik.imagekit.io/settopboxfta/Amrita_TV.png", "url": "https://intvschedule.com/channel/amrita-tv/"},
    {"id": "AssamTalks.in", "name": "Assam Talks", "logo": "https://ik.imagekit.io/settopboxfta/Assam_Talks.png", "url": "https://intvschedule.com/channel/assam-talks/"},
    {"id": "DY365.in", "name": "DY365", "logo": "https://ik.imagekit.io/settopboxfta/DY_365.png", "url": "https://intvschedule.com/channel/dy365/"},
    {"id": "GoodNewsToday.in", "name": "Good News Today", "logo": "https://ik.imagekit.io/settopboxfta/Good_News_Today.png", "url": "https://intvschedule.com/channel/good-news/"},
    {"id": "IndiaToday.in", "name": "India Today", "logo": "https://ik.imagekit.io/settopboxfta/India_Today.png", "url": "https://intvschedule.com/channel/india-today/"},
    {"id": "JonackTV.in", "name": "Jonack TV", "logo": "https://imagekit.io", "url": "https://intvschedule.com"},
]

# ==========================================
# 2 & 3. EPGSHARE01 SOURCES (ALL REGIONS)
# ==========================================
EPGSHARE_SOURCES = [
    {"name": "HK1", "url": "https://epgshare01.online/epgshare01/epg_ripper_HK1.xml.gz", "channels": {"COLORS.hk", "Sony.MAX.hk", "Sony.SAB.hk", "Sony.TV.(India).hk", "Star.Bharat.hk", "Star.Gold.hk", "STAR.PLUS.hk", "Zee.Cinema.International.hk", "Zee.TV.hk"}},
    {"name": "IN1", "url": "https://epgshare01.online/epgshare01/epg_ripper_IN1.xml.gz", "channels": {"22Scope.News.in"}},
    {"name": "IN2", "url": "https://epgshare01.online/epgshare01/epg_ripper_IN2.xml.gz", "channels": {"And.Pictures.Tv.Channel.Today.in2"}},
    {"name": "IN4", "url": "https://epgshare01.online/epgshare01/epg_ripper_IN4.xml.gz", "channels": {"10.TV.in", "24.GHANTA.in", "7S.MUSIC.in", "9X.Jalwa.in", "9X.JHAKAAS.in", "9XM.in", "9X.TASHAN.in"}},
    {"name": "SG1", "url": "https://epgshare01.online/epgshare01/epg_ripper_SG1.xml.gz", "channels": {"Colors.sg", "Colors.Tamil.HD.sg", "MTV.India.sg", "SAB.TV.sg", "SET.(HINDI).sg", "SONY.MAX.sg", "Sony.YAY!.sg", "Star.Bharat.sg", "STAR.Gold.sg", "Star.Maa.sg", "STAR.Plus.sg", "Sun.Life.sg", "Sun.Music.sg", "Sun.News.sg", "Sun.TV.sg", "TVBS.Asia.sg", "TVBS.News.sg", "Vijay.sg", "Zee.Tamil.sg", "Zee.Thirai.sg", "ZEE.TV.sg", "Zoom.TV.sg"}},
    {"name": "UK1", "url": "https://epgshare01.online/epgshare01/epg_ripper_UK1.xml.gz", "channels": {"Aastha.uk", "B4U.Movies.uk", "B4U.Music.uk", "ColorsCineplex.uk", "ColorsGujarati.uk", "COLORS.HD.uk", "ColorsRishtey.uk", "Sanskar.uk", "SONY.MAX.2.uk", "SONY.MAX.HD.uk", "SONY.SAB.uk", "SONY.TV.HD.uk", "Travelxp.uk", "Utsav.Bharat.uk", "Utsav.Gold.HD.uk", "Utsav.GOLD.uk", "Utsav.Plus.HD.uk", "UTV.uk", "WildEarth.uk", "Zee.Cinema.uk", "Zee.TV.HD.uk"}},
    {"name": "US2", "url": "https://epgshare01.online/epgshare01/epg_ripper_US2.xml.gz", "channels": {"Sony.KAL.us2", "and.TV.us2", "Zee.TV.us2"}},
]

def safe_xml(text):
    return html.escape(str(text), quote=True)

def parse_duration(dur_str):
    hours = 0
    mins = 0
    h_match = re.search(r"(\d+)\s*h", dur_str, re.IGNORECASE)
    m_match = re.search(r"(\d+)\s*m", dur_str, re.IGNORECASE)
    if h_match:
        hours = int(h_match.group(1))
    if m_match:
        mins = int(m_match.group(1))
    return timedelta(hours=hours, minutes=mins)

headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"}
ist = timezone(timedelta(hours=5, minutes=30))
default_date = datetime.now(ist).date()
channel_tags = []
programme_tags = []

# 1. TVGenie + INTV Channel Tags
for ch in CHANNELS:
    channel_tags.append(f'  <channel id="{safe_xml(ch["id"])}">')
    channel_tags.append(f'    <display-name>{safe_xml(ch["name"])}</display-name>')
    channel_tags.append(f'    <icon src="{safe_xml(ch["logo"])}" />')
    channel_tags.append('  </channel>')

page_cache = {}

# 2. TVGenie + INTV Schedule Scrape
for ch in CHANNELS:
    try:
        url = ch["url"]
        if url not in page_cache:
            res = requests.get(url, headers=headers, timeout=15)
            page_cache[url] = res.text
        soup = BeautifulSoup(page_cache[url], "html.parser")
        full_text = "\n".join([line.strip() for line in soup.get_text("\n").split("\n") if line.strip()])
        count = 0
        if "tvgenie.in" in url:
            date_match = re.search(r"Last updated:\s*([A-Za-z]+\s+\d{1,2},\s+\d{4})", full_text)
            if date_match:
                try:
                    base_date = datetime.strptime(date_match.group(1), "%b %d, %Y").date()
                except ValueError:
                    base_date = datetime.strptime(date_match.group(1), "%B %d, %Y").date()
            else:
                base_date = default_date
            seen_times = set()
            for tr in soup.find_all("tr"):
                cols = [td.get_text(strip=True) for td in tr.find_all("td")]
                if len(cols) >= 3:
                    title, air_time, dur_text = cols[0], cols[1], cols[2]
                    if re.match(r"^\d{1,2}:\d{2}\s*[AP]M$", air_time, re.IGNORECASE) and air_time not in seen_times:
                        seen_times.add(air_time)
                        t_start_obj = datetime.strptime(air_time.upper(), "%I:%M %p").time()
                        dt_start = datetime.combine(base_date, t_start_obj)
                        dur_delta = parse_duration(dur_text)
                        if dur_delta.total_seconds() == 0:
                            dur_delta = timedelta(minutes=30)
                        dt_end = dt_start + dur_delta
                        programme_tags.append(f'  <programme start="{dt_start.strftime("%Y%m%d%H%M%S")} +0530" stop="{dt_end.strftime("%Y%m%d%H%M%S")} +0530" channel="{safe_xml(ch["id"])}">')
                        programme_tags.append(f'    <title>{safe_xml(title)}</title>')
                        programme_tags.append(f'    <icon src="{safe_xml(ch["logo"])}" />')
                        programme_tags.append('  </programme>')
                        count += 1
        else:
            prog_pics = {}
            for img in soup.find_all("img"):
                alt = img.get("alt", "").strip()
                src = img.get("src", "").strip()
                if alt and "downloaded-images" in src:
                    prog_pics[alt] = src
            date_match = re.search(r"Schedule\s*\(\s*([A-Za-z]+\s+\d{1,2},\s+\d{4})\s*\)", full_text)
            base_date = datetime.strptime(date_match.group(1), "%B %d, %Y").date() if date_match else default_date
            pattern = re.compile(r"(\d{2}:\d{2}\s*[AP]M)\s*-\s*(\d{2}:\d{2}\s*[AP]M)\s*\n+([^\n]+)")
            matches = pattern.findall(full_text)
            for start_raw, end_raw, title in matches:
                try:
                    s_clean = re.sub(r"\s+", " ", start_raw.strip())
                    e_clean = re.sub(r"\s+", " ", end_raw.strip())
                    t_start_obj = datetime.strptime(s_clean, "%I:%M %p").time()
                    t_end_obj = datetime.strptime(e_clean, "%I:%M %p").time()
                    dt_start = datetime.combine(base_date, t_start_obj)
                    dt_end = datetime.combine(base_date, t_end_obj)
                    if dt_end <= dt_start:
                        dt_end += timedelta(days=1)
                    pic_url = safe_xml(prog_pics.get(title.strip(), ch["logo"]))
                    programme_tags.append(f'  <programme start="{dt_start.strftime("%Y%m%d%H%M%S")} +0530" stop="{dt_end.strftime("%Y%m%d%H%M%S")} +0530" channel="{safe_xml(ch["id"])}">')
                    programme_tags.append(f'    <title>{safe_xml(title.strip())}</title>')
                    programme_tags.append(f'    <icon src="{pic_url}" />')
                    programme_tags.append('  </programme>')
                    count += 1
                except Exception:
                    continue
        print(f"Total {count} programs added for {ch['name']}")
    except Exception as e:
        print(f"Error fetching {ch['name']}: {e}")

# 3. EPGSHARE01 SOURCES
for source in EPGSHARE_SOURCES:
    try:
        print(f"Downloading {source['name']} EPG from {source['url']}...")
        res = requests.get(source["url"], headers=headers, stream=True, timeout=60)
        res.raise_for_status()
        gz_file = gzip.GzipFile(fileobj=io.BytesIO(res.content))
        target_channels = source["channels"]
        counts = {ch: 0 for ch in target_channels}
        context = ET.iterparse(gz_file, events=("end",))
        for event, elem in context:
            if elem.tag == "channel":
                ch_id = elem.get("id")
                if ch_id in target_channels:
                    ET.indent(elem, space="  ", level=1)
                    channel_tags.append("  " + ET.tostring(elem, encoding="unicode").strip())
                elem.clear()
            elif elem.tag == "programme":
                ch_id = elem.get("channel")
                if ch_id in target_channels:
                    ET.indent(elem, space="  ", level=1)
                    programme_tags.append("  " + ET.tostring(elem, encoding="unicode").strip())
                    counts[ch_id] += 1
                elem.clear()
        for ch_id, cnt in counts.items():
            print(f"Total {cnt} programs added for {ch_id}")
    except Exception as e:
        print(f"Error fetching {source['name']} EPG: {e}")

# 4. Final XML Combine
final_xml = "\n".join(
    ['<?xml version="1.0" encoding="UTF-8"?>', '<tv generator-info-name="MergedEPG">']
    + channel_tags
    + programme_tags
    + ['</tv>']
)

with open("epg.xml", "w", encoding="utf-8") as f:
    f.write(final_xml)

with gzip.open("epg.xml.gz", "wb") as f_gz:
    f_gz.write(final_xml.encode("utf-8"))

print("Successfully saved merged epg.xml and epg.xml.gz!")

# 5. guides.csv + guides.json AUTO BANANA
os.makedirs("data", exist_ok=True)
os.makedirs("api", exist_ok=True)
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
    w = csv.DictWriter(f, fieldnames=["site", "lang", "channel", "feed", "site_id", "site_name"])
    w.writeheader()
    w.writerows(rows)

with open("api/guides.json", "w", encoding="utf-8") as f:
    json.dump(rows, f, indent=2, ensure_ascii=False)

print(f"Guides ban gaye: {len(rows)} channels")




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
