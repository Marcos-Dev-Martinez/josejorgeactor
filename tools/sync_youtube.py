#!/usr/bin/env python3
"""Añade a la web los vídeos nuevos del canal de Bugueados.

Lee el feed público del canal en YouTube, y por cada vídeo que aún no esté en data/site.json:
  - limpia el título (sin emojis ni mayúsculas de grito),
  - guarda la fecha y la duración,
  - descarga un fotograma del vídeo a src/posters/<id>.jpg,
  - lo añade a la lista de episodios.
Los shorts se ignoran. No toca nada más.

Uso:  python3 tools/sync_youtube.py          (lo ejecuta GitHub Actions cada día)
      python3 tools/sync_youtube.py --dry    (muestra lo que haría, sin guardar)
"""
import json, re, sys, datetime, urllib.request, urllib.error
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data" / "site.json"
POSTERS = ROOT / "src" / "posters"
UA = {"User-Agent": "Mozilla/5.0 (compatible; josejorge-web-sync/1.0)", "Accept-Language": "es-ES,es;q=0.9"}
NS = {"a": "http://www.w3.org/2005/Atom", "yt": "http://www.youtube.com/xml/schemas/2015", "media": "http://search.yahoo.com/mrss/"}

# Nombres que deben escribirse siempre así (se aplican tras pasar el título a minúsculas)
NOMBRES = ["Jose Jorge", "Bugueados", "Susurros Irreverentes", "Luces, Cámara, Radio", "Russafa Ràdio",
           "Valencia", "Moncada", "Cheste", "Hyundai", "MotoGP", "Estela", "Disney", "Halloween", "Óscar",
           "Plaza de la Reina", "Mercado Artesanal", "España", "Madrid", "Netflix", "Marvel",
           "La Bella y la Bestia", "El Rey León", "Aladdín", "Náufrago", "Gladiator", "Pretty Woman", "El Padrino",
           "Drácula", "Wilson", "Corleone", "Star Wars", "Harry Potter", "Titanic", "Torrente"]
VARIANTES = {"josé jorge": "Jose Jorge", "luces cámara radio": "Luces, Cámara, Radio", "luces, cámara, radio": "Luces, Cámara, Radio",
             "russafa radio": "Russafa Ràdio"}
SIGLAS = {"TV", "UE", "EEUU", "RR", "PP", "VIP", "DJ", "GP"}

def get(url, binary=False, timeout=20):
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=timeout) as r:
        data = r.read()
        return data if binary else data.decode("utf-8", "replace")


def limpiar_titulo(t):
    t = re.sub(r"\s*\|\s*BUGUEADOS\s*$", "", t, flags=re.I)
    t = re.sub(r"#\S*", "", t)
    t = "".join(ch for ch in t if ch.isalnum() or ch.isspace() or ch in "¿?¡!.,:;…'\"«»()-–—&/%+ºª")
    t = re.sub(r"([!?])(?=[^\s!?.,:;)»])", r"\1 ", t)          # «¡QUÉ!José» -> «¡QUÉ! José»
    t = re.sub(r"\s+", " ", t).strip(" -–—|")
    # Palabras en MAYÚSCULAS -> minúsculas (salvo siglas)
    def palabra(m):
        w = m.group(0)
        letras = [c for c in w if c.isalpha()]
        if len(letras) > 1 and all(c.isupper() for c in letras) and w not in SIGLAS:
            return w.lower()
        if w in ("A", "O", "Y", "E", "U"):
            return w.lower()
        return w
    t = re.sub(r"[^\W\d_]+", palabra, t)
    for k, v in VARIANTES.items():
        t = re.sub(re.escape(k), v, t, flags=re.I)
    for n in NOMBRES:
        t = re.sub(r"(?<![\w])" + re.escape(n) + r"(?![\w])", n, t, flags=re.I)
    # Mayúscula al empezar frase (también tras ¿ o ¡ si abren frase)
    t = re.sub(r"(^|[.!?]\s+)([¿¡«\"]*)([a-záéíóúñü])", lambda m: m.group(1) + m.group(2) + m.group(3).upper(), t)
    return t.strip()


def es_short(vid):
    try:
        req = urllib.request.Request(f"https://www.youtube.com/shorts/{vid}", headers=UA, method="HEAD")
        opener = urllib.request.build_opener(NoRedirect())
        r = opener.open(req, timeout=15)
        return r.status == 200
    except urllib.error.HTTPError as e:
        return False if e.code in (301, 302, 303, 307, 308) else False
    except Exception:
        return False


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *a, **k):
        return None


def duracion(vid):
    try:
        html = get(f"https://www.youtube.com/watch?v={vid}")
        m = re.search(r'"lengthSeconds":"(\d+)"', html)
        return int(m.group(1)) if m else 0
    except Exception:
        return 0


def fotograma(vid):
    POSTERS.mkdir(parents=True, exist_ok=True)
    dest = POSTERS / f"{vid}.jpg"
    if dest.exists():
        return True
    for q in ("maxres2", "hq2", "maxresdefault", "hqdefault"):
        try:
            img = get(f"https://i.ytimg.com/vi/{vid}/{q}.jpg", binary=True)
            if len(img) > 5000:
                dest.write_bytes(img)
                return True
        except Exception:
            continue
    return False


def main():
    dry = "--dry" in sys.argv
    d = json.loads(DATA.read_text())
    bug = d["bugueados"]
    known = {e["yt"] for e in bug["episodes"]} | set(bug.get("ignorar", []))
    feed = get(f"https://www.youtube.com/feeds/videos.xml?channel_id={bug['channel_id']}")
    root = ET.fromstring(feed)
    nuevos = []
    for entry in root.findall("a:entry", NS):
        vid = entry.find("yt:videoId", NS).text
        if vid in known:
            continue
        titulo = entry.find("a:title", NS).text or ""
        fecha = (entry.find("a:published", NS).text or "")[:10]
        if es_short(vid):
            bug.setdefault("ignorar", []).append(vid)
            print("short, se ignora:", vid, titulo)
            continue
        ep = {"yt": vid, "title": limpiar_titulo(titulo), "dur": duracion(vid), "date": fecha}
        if not dry:
            fotograma(vid)
        nuevos.append(ep)
        print("nuevo:", ep)
    if nuevos and not dry:
        bug["episodes"] = sorted(bug["episodes"] + nuevos, key=lambda e: e["date"], reverse=True)
        d["updated"] = datetime.date.today().isoformat()
        DATA.write_text(json.dumps(d, ensure_ascii=False, indent=1))
    elif not dry and bug.get("ignorar"):
        DATA.write_text(json.dumps(d, ensure_ascii=False, indent=1))
    print(f"{len(nuevos)} vídeo(s) nuevo(s)")


if __name__ == "__main__":
    main()
