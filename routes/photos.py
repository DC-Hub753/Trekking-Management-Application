"""Local licensed destination photos. Custom uploads always take priority."""
import json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
SOURCES=json.loads((ROOT/"static/destinations/sources.json").read_text(encoding="utf8"))
DESTINATIONS={"vetal":"vetal","nandi":"nandi","nag tibba":"nag-tibba","sinhagad":"sinhagad",
              "ananthagiri":"ananthagiri","dayara":"dayara","goecha":"goecha",
              "hampta":"hampta","valley of flowers":"valley"}

def photo(trek):
    if trek.cover:
        return {"url":"/covers/"+trek.cover,"alt":trek.name+" cover","credit":None}
    for name,key in DESTINATIONS.items():
        if name in trek.name.casefold():
            return {"url":"/static/destinations/"+key+".webp","alt":SOURCES[key]["description"],
                    "credit":SOURCES[key]}
    return {"url":"/static/neutral-cover.svg","alt":"Destination photograph not available","credit":None}
