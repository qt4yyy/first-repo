import csv

SCHICHTEN = {
    "frueh": ("09:00", "17:30"),
    "spaet": ("09:30", "18:00"),
}

with open("personen.csv", encoding="utf-8") as f:
    for zeile in csv.DictReader(f):
        start, ende = SCHICHTEN[zeile["Schicht"]]
        print(f"{zeile['Kuerzel']}: {start} bis {ende}")