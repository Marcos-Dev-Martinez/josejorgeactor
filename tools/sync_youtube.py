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


def a_segundos(txt):
    """«1:02:03» -> 3723"""
    n = 0
    for p in txt.split(":"):
        n = n * 60 + int(p)
    return n


def leer_canal(html):
    """Duración de cada vídeo según la página del canal: {id: segundos}. La etiqueta va siempre tras la miniatura del vídeo."""
    out, vid = {}, None
    for m in re.finditer(r'ytimg\.com(?:/|\\/)vi(?:/|\\/)([\w-]{11})|"(?:text|simpleText)":"((?:\d+:)?\d+:\d{2})"', html):
        if m.group(1):
            vid = m.group(1)
        elif vid:
            out.setdefault(vid, a_segundos(m.group(2)))
    return out


CANAL = {}


def duracion(vid, channel_id):
    """Segundos que dura el vídeo, o 0 si YouTube no lo dice (se vuelve a intentar en la siguiente ejecución)."""
    try:
        html = get(f"https://www.youtube.com/watch?v={vid}")
        m = re.search(r'"lengthSeconds":"(\d+)"', html)
        if m:
            return int(m.group(1))
        m = re.search(r'itemprop="duration" content="PT(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?"', html)
        if m and any(m.groups()):
            h, mi, se = (int(x or 0) for x in m.groups())
            return h * 3600 + mi * 60 + se
    except Exception as e:
        print("aviso: la página del vídeo no responde:", vid, e)
    if not CANAL:
        try:
            CANAL.update(leer_canal(get(f"https://www.youtube.com/channel/{channel_id}/videos")))
            print("duraciones leídas de la página del canal:", len(CANAL))
        except Exception as e:
            print("aviso: la página del canal no responde:", e)
        CANAL.setdefault("", 0)  # no repetir la consulta
    return CANAL.get(vid, 0)


def guardar(d):
    DATA.write_text(json.dumps(d, ensure_ascii=False, indent=2) + "\n")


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
    ignorados = len(bug.get("ignorar", []))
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
        ep = {"yt": vid, "title": limpiar_titulo(titulo), "dur": duracion(vid, bug["channel_id"]), "date": fecha}
        if not dry:
            fotograma(vid)
        nuevos.append(ep)
        print("nuevo:", ep)
    # Vídeos que entraron sin duración: se vuelve a intentar
    completados = 0
    for e in bug["episodes"]:
        if not e.get("dur"):
            e["dur"] = duracion(e["yt"], bug["channel_id"])
            completados += bool(e["dur"])
            print("duración de", e["yt"], "->", e["dur"] or "sigue sin saberse")
    if not dry:
        if nuevos:
            bug["episodes"] = sorted(bug["episodes"] + nuevos, key=lambda e: e["date"], reverse=True)
            d["updated"] = datetime.date.today().isoformat()
        if nuevos or completados or len(bug.get("ignorar", [])) != ignorados:
            guardar(d)
    print(f"{len(nuevos)} vídeo(s) nuevo(s)")


if __name__ == "__main__":
    main()
