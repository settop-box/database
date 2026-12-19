import requests
from bs4 import BeautifulSoup
from datetime import datetime, timezone, timedelta
import re
import gzip
import html
import os

CHANNELS = [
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

def safe_xml(text):
    return html.escape(str(text), quote=True)

headers = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
}
ist = timezone(timedelta(hours=5, minutes=30))
default_date = datetime.now(ist).date()
channel_tags = []
programme_tags = []
page_cache = {}

for ch in CHANNELS:
    channel_tags.append(f'  <channel id="{safe_xml(ch["id"])}">')
    channel_tags.append(f'    <display-name>{safe_xml(ch["name"])}</display-name>')
    channel_tags.append(f'    <icon src="{safe_xml(ch["logo"])}" />')
    channel_tags.append('  </channel>')

for ch in CHANNELS:
    try:
        url = ch["url"]
        if url not in page_cache:
            res = requests.get(url, headers=headers, timeout=15)
            page_cache[url] = res.text
        soup = BeautifulSoup(page_cache[url], "html.parser")
        full_text = "\n".join([line.strip() for line in soup.get_text("\n").split("\n") if line.strip()])
        count = 0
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

os.makedirs("india", exist_ok=True)
final_xml = "\n".join(
    ['<?xml version="1.0" encoding="UTF-8"?>', '<tv generator-info-name="IndiaTVIN">']
    + channel_tags
    + programme_tags
    + ['</tv>']
)

with open("india/tvin.xml", "w", encoding="utf-8") as f:
    f.write(final_xml)

with gzip.open("india/tvin.xml.gz", "wb") as f_gz:
    f_gz.write(final_xml.encode("utf-8"))

print("Successfully saved india/tvin.xml and india/tvin.xml.gz!")
