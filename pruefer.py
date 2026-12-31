import csv

SCHICHTEN = {"frueh": ("09:00", "17:30"), "spaet": ("09:30", "18:00")}


def minuten(zeit):
    stunde, minute = zeit.split(":")
    return int(stunde) * 60 + int(minute)


def main():
    with open("personen.csv", encoding="utf-8") as f:
        schicht_von = {z["Kuerzel"]: z["Schicht"] for z in csv.DictReader(f)}

    with open("plan.csv", encoding="utf-8") as f:
        zeilen = list(csv.DictReader(f))

    personen = [name for name in zeilen[0] if name != "Zeit"]
    meldungen = []
    hinweise = []

    for name in personen:
        if any(z[name] == "U" for z in zeilen):
            print(f"{name}: abwesend")
            continue
        start, ende = SCHICHTEN[schicht_von[name]]
        pausen = 0
        arbeitszeit = 0.0
        for z in zeilen:
            status = z[name]
            im_dienst = minuten(start) <= minuten(z["Zeit"]) < minuten(ende)
            if im_dienst and status == "Frei":
                meldungen.append(f"{z['Zeit']} {name}: im Dienst, aber Frei")
            if not im_dienst and status != "Frei":
                meldungen.append(f"{z['Zeit']} {name}: außerhalb der Schicht, aber {status}")
            if status == "Pause":
                pausen += 1
            elif status != "Frei":
                arbeitszeit += 0.5
        if pausen != 1:
            meldungen.append(f"{name}: {pausen} Pausen statt 1")
        print(f"{name}: {arbeitszeit} Stunden Arbeitszeit")

    for z in zeilen:
        online = sum("Online" in z[p] for p in personen)
        chat = sum("Chat" in z[p] for p in personen)
        if online < 1:
            meldungen.append(f"{z['Zeit']}: niemand online")
        if chat < 1:
            meldungen.append(f"{z['Zeit']}: niemand im Chat")

    # Empfehlung bei voller Besetzung: kein Urlaub am Tag
    voll_besetzt = not any(z[p] == "U" for z in zeilen for p in personen)
    if voll_besetzt:
        for z in zeilen:
            if not (minuten("09:00") <= minuten(z["Zeit"]) < minuten("18:00")):
                continue
            online = sum("Online" in z[p] for p in personen)
            if online < 2:
                hinweise.append(f"{z['Zeit']}: nur {online} online (Empfehlung: 2)")

    print()
    if meldungen:
        print("Regelverletzungen:")
        for m in meldungen:
            print(" -", m)
    else:
        print("Keine Regelverletzungen gefunden.")

    if hinweise:
        print()
        print("Hinweise (Empfehlung, keine Pflicht):")
        for h in hinweise:
            print(" -", h)


main()