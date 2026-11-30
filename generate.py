#!/usr/bin/env python3
"""
TURF-PRONOSTICS — générateur RSS + affiche quotidienne.
Dépendances : pip install requests beautifulsoup4 pillow
Lancer : python generate.py
Le script lit la page source, extrait les informations visibles, puis écrit
feed.xml et affiche-quinte.png dans le même dossier.
"""
from datetime import datetime
from email.utils import format_datetime
from pathlib import Path
from xml.etree.ElementTree import Element, SubElement, ElementTree
from urllib.parse import urljoin
import re
import requests
from bs4 import BeautifulSoup
from PIL import Image, ImageDraw, ImageFont

SOURCE = "https://www.turf-pronostics.com/pronostics-quinte-du-jour-pmu/"
OUT = Path(__file__).resolve().parent
BRAND = "TURF-PRONOSTICS"

def clean(s):
    return re.sub(r"\s+", " ", s or "").strip()

def extract():
    r = requests.get(SOURCE, timeout=30, headers={
        "User-Agent": "Mozilla/5.0 (compatible; TurfPronosticsFeed/1.0)"
    })
    r.raise_for_status()
    soup = BeautifulSoup(r.text, "html.parser")
    text = clean(soup.get_text(" ", strip=True))

    title = clean(soup.find("h1").get_text(" ", strip=True)) if soup.find("h1") else "Pronostic Quinté du jour"
    # La page affiche les sélections sous les libellés « 1ère chance »,
    # « Seconde chance » et « Base solide ». On lit les blocs voisins.
    def after_label(label):
        node = soup.find(string=re.compile(re.escape(label), re.I))
        if not node:
            return ""
        parent = node.parent
        candidates = [parent.get_text(" ", strip=True)]
        if parent.parent:
            candidates.append(parent.parent.get_text(" ", strip=True))
        for candidate in candidates:
            candidate = clean(candidate)
            candidate = re.sub(re.escape(label), "", candidate, flags=re.I).strip(" :-")
            m = re.search(r"\b(?:\d{1,2}\s*){1,8}", candidate)
            if m:
                return clean(m.group(0))
        return ""

    first = after_label("1ère chance")
    second = after_label("Seconde chance")
    base = after_label("Base solide")

    # Fallback adapté au texte de la page si la structure HTML évolue.
    def fallback(label):
        m = re.search(re.escape(label) + r"\s+((?:\d{1,2}\s*){1,8})", text, re.I)
        return clean(m.group(1)) if m else ""
    first = first or fallback("1ère chance")
    second = second or fallback("Seconde chance")
    base = base or fallback("Base solide")

    date_match = re.search(r"\b(20\d{2}-\d{2}-\d{2})\b", title + " " + text)
    race_date = date_match.group(1) if date_match else datetime.now().strftime("%Y-%m-%d")
    # Extraction simple de l'hippodrome et du nom de course depuis le H1.
    venue, race = "", title
    m = re.search(r"—\s*(.*?)\s*—\s*(.*?)\s*—", title)
    if m:
        venue, race = clean(m.group(1)), clean(m.group(2))
    link = r.url
    return {
        "title": title, "date": race_date, "venue": venue, "race": race,
        "first": first, "second": second, "base": base, "link": link
    }

def write_rss(data):
    rss = Element("rss", version="2.0")
    channel = SubElement(rss, "channel")
    SubElement(channel, "title").text = BRAND + " — Pronostic Quinté du jour"
    SubElement(channel, "link").text = SOURCE
    SubElement(channel, "description").text = "Sélection quotidienne issue de la page source, avec lien vers le pronostic original."
    SubElement(channel, "language").text = "fr-FR"
    item = SubElement(channel, "item")
    SubElement(item, "title").text = f"Quinté du {data['date']} — {data['venue']} — {data['race']}"
    SubElement(item, "link").text = data["link"]
    SubElement(item, "guid", isPermaLink="true").text = data["link"]
    SubElement(item, "pubDate").text = format_datetime(datetime.now().astimezone())
    desc = (
        f"Date : {data['date']} | Hippodrome : {data['venue']} | Course : {data['race']}\\n"
        f"1ère chance : {data['first']}\\nSeconde chance : {data['second']}\\n"
        f"Base solide : {data['base']}\\nSource : {data['link']}\\n"
        "Les paris comportent des risques. Réservé aux personnes majeures. Jouez avec modération."
    )
    SubElement(item, "description").text = desc
    ElementTree(rss).write(OUT / "feed.xml", encoding="utf-8", xml_declaration=True)

def font(size, bold=False):
    candidates = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "C:/Windows/Fonts/arialbd.ttf" if bold else "C:/Windows/Fonts/arial.ttf",
        "/System/Library/Fonts/Supplemental/Arial Bold.ttf" if bold else "/System/Library/Fonts/Supplemental/Arial.ttf",
    ]
    for p in candidates:
        try: return ImageFont.truetype(p, size)
        except: pass
    return ImageFont.load_default()

def write_poster(d):
    im = Image.new("RGB", (1080, 1080), (12, 45, 34))
    dr = ImageDraw.Draw(im)
    dr.rounded_rectangle((36,36,1044,1044), radius=34, outline=(211,173,79), width=7)
    dr.text((540,105), BRAND, font=font(54, True), fill=(239,205,111), anchor="mm")
    dr.text((540,190), "PRONOSTIC QUINTÉ+ DU JOUR", font=font(42, True), fill="white", anchor="mm")
    dr.line((110,245,970,245), fill=(211,173,79), width=4)
    dr.text((100,300), f"DATE : {d['date']}", font=font(32, True), fill=(239,205,111))
    dr.text((100,365), f"HIPPODROME : {d['venue'] or 'Voir la source'}", font=font(29), fill="white")
    dr.text((100,420), f"COURSE : {d['race'][:42]}", font=font(27), fill="white")
    sections = [
        ("1ÈRE CHANCE", d["first"]),
        ("SECONDE CHANCE", d["second"]),
        ("BASE SOLIDE", d["base"]),
    ]
    y = 520
    for label, value in sections:
        dr.rounded_rectangle((85,y-42,995,y+90), radius=18, fill=(20,72,53), outline=(211,173,79), width=3)
        dr.text((125,y-10), label, font=font(27, True), fill=(239,205,111))
        dr.text((125,y+48), value or "Consulter la source", font=font(36, True), fill="white")
        y += 155
    dr.text((540,1000), "Source : turf-pronostics.com • 18+ • Jouez avec modération",
            font=font(18), fill=(230,230,230), anchor="mm")
    im.save(OUT / "affiche-quinte.png")

def main():
    data = extract()
    write_rss(data)
    write_poster(data)
    print("Fichiers créés : feed.xml et affiche-quinte.png")
    print("Course :", data["title"])
    print("Vérifiez les sélections extraites avant toute publication.")

if __name__ == "__main__":
    main()
