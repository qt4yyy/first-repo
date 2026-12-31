import csv

SCHICHTEN = {"frueh": ("09:00", "17:30"), "spaet": ("09:30", "18:00")}
ZEITEN = [f"{h:02d}:{m:02d}" for h in range(9, 18) for m in (0, 30)]


def minuten(zeit):
    stunde, minute = zeit.split(":")
    return int(stunde) * 60 + int(minute)


def im_dienst(schicht, zeit):
    start, ende = SCHICHTEN[schicht]
    return minuten(start) <= minuten(zeit) < minuten(ende)


def main():
    with open("personen.csv", encoding="utf-8") as f:
        personen = list(csv.DictReader(f))

    namen = [p["Kuerzel"] for p in personen]
    schicht_von = {p["Kuerzel"]: p["Schicht"] for p in personen}
    abwesend = {p["Kuerzel"] for p in personen if p["Abwesend"] == "ja"}
    anwesend = [n for n in namen if n not in abwesend]

    # Pausen gestaffelt um die Tagesmitte (Zeitfenster 13:00)
    mitte = 8
    pause_index = {name: mitte + (i - len(anwesend) // 2) for i, name in enumerate(anwesend)}

    chats = {name: 0 for name in namen}
    zeilen = []

    for index, zeit in enumerate(ZEITEN):
        zeile = {"Zeit": zeit}
        verfuegbar = []

        for name in namen:
            if name in abwesend:
                zeile[name] = "U"
            elif not im_dienst(schicht_von[name], zeit):
                zeile[name] = "Frei"
            elif index == pause_index[name]:
                zeile[name] = "Pause"
            else:
                verfuegbar.append(name)

        if verfuegbar:
            chat = min(verfuegbar, key=lambda n: chats[n])
            chats[chat] += 1
            zeile[chat] = "BO-Chat"

            rest = [n for n in verfuegbar if n != chat]
            for i, name in enumerate(rest):
                zeile[name] = "Online" if i < 2 else "BO"

        zeilen.append(zeile)

    with open("plan.csv", "w", newline="", encoding="utf-8") as f:
        schreiber = csv.DictWriter(f, fieldnames=["Zeit"] + namen)
        schreiber.writeheader()
        schreiber.writerows(zeilen)

    print("plan.csv wurde erstellt.")


main()