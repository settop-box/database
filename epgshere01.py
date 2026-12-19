import requests
import gzip
import xml.etree.ElementTree as ET
import io
import os

EPGSHARE_SOURCES = [
    {"name": "HK1", "url": "https://epgshare01.online/epgshare01/epg_ripper_HK1.xml.gz", "channels": {"COLORS.hk", "Sony.MAX.hk", "Sony.SAB.hk", "Sony.TV.(India).hk", "Star.Bharat.hk", "Star.Gold.hk", "STAR.PLUS.hk", "Zee.Cinema.International.hk", "Zee.TV.hk"}},
    {"name": "IN1", "url": "https://epgshare01.online/epgshare01/epg_ripper_IN1.xml.gz", "channels": {"22Scope.News.in"}},
    {"name": "IN2", "url": "https://epgshare01.online/epgshare01/epg_ripper_IN2.xml.gz", "channels": {"And.Pictures.Tv.Channel.Today.in2"}},
    {"name": "IN4", "url": "https://epgshare01.online/epgshare01/epg_ripper_IN4.xml.gz", "channels": {"10.TV.in", "24.GHANTA.in", "7S.MUSIC.in", "9X.Jalwa.in", "9X.JHAKAAS.in", "9XM.in", "9X.TASHAN.in"}},
    {"name": "SG1", "url": "https://epgshare01.online/epgshare01/epg_ripper_SG1.xml.gz", "channels": {"Colors.sg", "Colors.Tamil.HD.sg", "MTV.India.sg", "SAB.TV.sg", "SET.(HINDI).sg", "SONY.MAX.sg", "Sony.YAY!.sg", "Star.Bharat.sg", "STAR.Gold.sg", "Star.Maa.sg", "STAR.Plus.sg", "Sun.Life.sg", "Sun.Music.sg", "Sun.News.sg", "Sun.TV.sg", "TVBS.Asia.sg", "TVBS.News.sg", "Vijay.sg", "Zee.Tamil.sg", "Zee.Thirai.sg", "ZEE.TV.sg", "Zoom.TV.sg"}},
    {"name": "UK1", "url": "https://epgshare01.online/epgshare01/epg_ripper_UK1.xml.gz", "channels": {"Aastha.uk", "B4U.Movies.uk", "B4U.Music.uk", "ColorsCineplex.uk", "ColorsGujarati.uk", "COLORS.HD.uk", "ColorsRishtey.uk", "Sanskar.uk", "SONY.MAX.2.uk", "SONY.MAX.HD.uk", "SONY.SAB.uk", "SONY.TV.HD.uk", "Travelxp.uk", "Utsav.Bharat.uk", "Utsav.Gold.HD.uk", "Utsav.GOLD.uk", "Utsav.Plus.HD.uk", "UTV.uk", "WildEarth.uk", "Zee.Cinema.uk", "Zee.TV.HD.uk"}},
    {"name": "US2", "url": "https://epgshare01.online/epgshare01/epg_ripper_US2.xml.gz", "channels": {"Sony.KAL.us2", "and.TV.us2", "Zee.TV.us2"}},
]

headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"}
channel_tags = []
programme_tags = []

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

os.makedirs("epgshere01", exist_ok=True)
final_xml = "\n".join(
    ['<?xml version="1.0" encoding="UTF-8"?>', '<tv generator-info-name="EPGShare01">']
    + channel_tags
    + programme_tags
    + ['</tv>']
)

with open("epgshere01/epg.xml", "w", encoding="utf-8") as f:
    f.write(final_xml)

with gzip.open("epgshere01/epg.xml.gz", "wb") as f_gz:
    f_gz.write(final_xml.encode("utf-8"))

print("Successfully saved epgshere01/epg.xml and epgshere01/epg.xml.gz!")
