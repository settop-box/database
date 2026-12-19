import requests
from bs4 import BeautifulSoup
from datetime import datetime, timezone, timedelta
import re
import gzip
import html
import os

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

headers = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
}
ist = timezone(timedelta(hours=5, minutes=30))
default_date = datetime.now(ist).date()
channel_tags = []
programme_tags = []

for ch in CHANNELS:
    channel_tags.append(f'  <channel id="{safe_xml(ch["id"])}">')
    channel_tags.append(f'    <display-name>{safe_xml(ch["name"])}</display-name>')
    channel_tags.append(f'    <icon src="{safe_xml(ch["logo"])}" />')
    channel_tags.append('  </channel>')

for ch in CHANNELS:
    try:
        res = requests.get(ch["url"], headers=headers, timeout=15)
        soup = BeautifulSoup(res.text, "html.parser")
        full_text = "\n".join([line.strip() for line in soup.get_text("\n").split("\n") if line.strip()])
        count = 0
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
        print(f"Total {count} programs added for {ch['name']}")
    except Exception as e:
        print(f"Error fetching {ch['name']}: {e}")

os.makedirs("india", exist_ok=True)
final_xml = "\n".join(
    ['<?xml version="1.0" encoding="UTF-8"?>', '<tv generator-info-name="TVGenieEPG">']
    + channel_tags
    + programme_tags
    + ['</tv>']
)

with open("india/tvgenie.xml", "w", encoding="utf-8") as f:
    f.write(final_xml)

with gzip.open("india/tvgenie.xml.gz", "wb") as f_gz:
    f_gz.write(final_xml.encode("utf-8"))

print("Successfully saved india/tvgenie.xml and india/tvgenie.xml.gz!")
