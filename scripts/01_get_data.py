"""Step 1. Download the raw files and write down their fingerprints.

The raw files are never edited. If a file is already in data/raw it is kept,
so the numbers in the project work stay tied to the version of 23 December 2026.
"""
import hashlib
import io
import pathlib
import urllib.request
import zipfile

RAW = pathlib.Path(__file__).resolve().parents[1] / "data" / "raw"
RAW.mkdir(parents=True, exist_ok=True)

SOURCES = {
    # City of Milan, timetable of ATM buses, trams, trolleybuses and metro (GTFS), CC BY 4.0
    "ds929_gtfs.zip": "https://dati.comune.milano.it/dataset/ae3f3db9-de61-45b7-94e7-9395c0e3ef53/"
                      "resource/6251f156-4c74-4a0b-904e-01bcb701a686/download/gtfs.zip",
    # Lombardy Region, timetable of Trenord regional and suburban trains (GTFS), CC BY 4.0
    "trenord_gtfs.zip": "https://www.dati.lombardia.it/download/3z4k-mxz9/application%2Fzip",
    # City of Milan, borders of the 88 neighbourhoods (NIL), CC BY 4.0
    "ds964_nil_wm.geojson": "https://dati.comune.milano.it/dataset/e8e765fc-d882-40b8-95d8-16ff3d39eb7c/"
                            "resource/9c4e0776-56fc-4f3d-8a90-f4992a3be426/download/ds964_nil_wm.geojson",
    # City of Milan, register of residents by neighbourhood, 1999-2025, CC BY 4.0 (used only as a check)
    "ds27_residents_by_neighbourhood.zip": "https://dati.comune.milano.it/dataset/36ee65f6-c1a2-4734-84e9-50135bf63b34/"
                                           "resource/6fd7172e-4c9a-48ee-b866-2c74c401c214/download/ds27_pop_sto_quartiere.zip",
    # Istat, shapes of the census blocks of Lombardy, 2021, CC BY 4.0
    "istat_R03_21.zip": "https://www.istat.it/storage/cartografia/basi_territoriali/2021/R03_21.zip",
    # Istat, residents of each census block of Milan on 31 December 2023, CC BY 4.0
    # (one of the files inside this archive, copied as it is)
    "istat_Milano_2023_sezioni.xlsx": "https://esploradati.istat.it/databrowser/DWL/PERMPOP/SUBCOM/Comuni_2023.zip"
                                      "#Comuni_2023/Milano_2023_sezioni.xlsx",
}

lines = ["file,bytes,sha256"]
for name, url in SOURCES.items():
    path = RAW / name
    if not path.exists():
        request = urllib.request.Request(url.split("#")[0], headers={"User-Agent": "python-urllib (student project)"})
        with urllib.request.urlopen(request, timeout=300) as answer:
            content = answer.read()
        if "#" in url:                                  # take one file out of a larger archive
            content = zipfile.ZipFile(io.BytesIO(content)).read(url.split("#")[1])
        path.write_bytes(content)
    data = path.read_bytes()
    lines.append(f"{name},{len(data)},{hashlib.sha256(data).hexdigest()}")
    print(lines[-1])

(RAW / "checksums.csv").write_text("\n".join(lines) + "\n")
