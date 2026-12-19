import xml.etree.ElementTree as ET
import gzip
import os

SOURCE_FILES = [
    "epgshere01/epg.xml",
    "epgshere01/epg.xml.gz",
    "hong-kong/epg.xml",
    "hong-kong/epg.xml.gz",
    "india/epg.xml",
    "india/epg.xml.gz",
    "india/tvin.xml",
    "india/tvin.xml.gz",
    "india/tvgenie.xml",
    "india/tvgenie.xml.gz",
    "united-kingdom/epg.xml",
    "united-kingdom/epg.xml.gz",
    "united-states-of-america/epg.xml",
    "united-states-of-america/epg.xml.gz",
    "singapore/epg.xml",
    "singapore/epg.xml.gz",
]

seen_channels = set()
channel_tags = []
programme_tags = []

for file_path in SOURCE_FILES:
    if not os.path.exists(file_path):
        print(f"Skipping missing file: {file_path}")
        continue
    try:
        print(f"Merging {file_path}...")
        context = ET.iterparse(file_path, events=("end",))
        for event, elem in context:
            if elem.tag == "channel":
                ch_id = elem.get("id")
                if ch_id and ch_id not in seen_channels:
                    seen_channels.add(ch_id)
                    ET.indent(elem, space="  ", level=1)
                    channel_tags.append("  " + ET.tostring(elem, encoding="unicode").strip())
                elem.clear()
            elif elem.tag == "programme":
                ET.indent(elem, space="  ", level=1)
                programme_tags.append("  " + ET.tostring(elem, encoding="unicode").strip())
                elem.clear()
    except Exception as e:
        print(f"Error parsing {file_path}: {e}")

final_xml = "\n".join(
    ['<?xml version="1.0" encoding="UTF-8"?>', '<tv generator-info-name="MasterMergedEPG">']
    + channel_tags
    + programme_tags
    + ['</tv>']
)

with open("epg.xml", "w", encoding="utf-8") as f:
    f.write(final_xml)

with gzip.open("epg.xml.gz", "wb") as f_gz:
    f_gz.write(final_xml.encode("utf-8"))

print(f"Successfully merged {len(seen_channels)} channels and {len(programme_tags)} programmes into epg.xml and epg.xml.gz!")
