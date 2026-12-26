"""Genera las imágenes optimizadas de la web.

Entradas:
  src/photos/*.jpg   fotos del book (las que figuran en data/site.json > photos)
  src/posters/*.jpg  fotogramas de los vídeos, con el ID de YouTube como nombre
  src/brand/         logo y sello de Bugueados

Salida en docs/img (AVIF + JPG/WebP por tamaño) y docs/descargas (JPG en alta para el kit).
Solo se regeneran las imágenes que han cambiado, así que añadir una foto o un vídeo es rápido.
"""
import io, json, hashlib
from pathlib import Path
from PIL import Image, ImageCms, ImageOps, ImageEnhance

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "src"
OUT = ROOT / "docs" / "img"
DL = ROOT / "docs" / "descargas"
OUT.mkdir(parents=True, exist_ok=True)
DL.mkdir(parents=True, exist_ok=True)
KIT = ROOT / "static" / "kit"   # fotos que solo van en el kit: no se publican sueltas
SRGB = ImageCms.createProfile("sRGB")
MANIFEST = OUT / "manifest.json"


def load(path):
    im = Image.open(path)
    im = ImageOps.exif_transpose(im)
    if im.mode in ("RGBA", "LA"):
        return im.convert("RGBA")
    icc = im.info.get("icc_profile")
    if icc:
        try:
            im = ImageCms.profileToProfile(im, ImageCms.ImageCmsProfile(io.BytesIO(icc)), SRGB, outputMode="RGB")
        except Exception:
            pass
    return im.convert("RGB")


def crop_ratio(im, ratio, cx=0.5, cy=0.5):
    W, H = im.size
    nw, nh = (round(H * ratio), H) if W / H > ratio else (W, round(W / ratio))
    x0 = min(max(round(cx * W - nw / 2), 0), W - nw)
    y0 = min(max(round(cy * H - nh / 2), 0), H - nh)
    return im.crop((x0, y0, x0 + nw, y0 + nh))


def bn(im):
    """Blanco y negro con contraste de cine (modo drama)."""
    g = ImageOps.grayscale(im)
    g = ImageEnhance.Contrast(g).enhance(1.22)
    g = ImageEnhance.Brightness(g).enhance(0.74)
    return g.convert("RGB")


def save_set(im, base, widths, avif_q=50, jpg_q=80, alpha=False):
    made = []
    for w in dict.fromkeys(min(w, im.width) for w in widths):
        h = round(im.height * w / im.width)
        r = im.resize((w, h), Image.LANCZOS)
        r.save(OUT / f"{base}-{w}.avif", quality=avif_q, speed=6)
        if alpha:
            r.save(OUT / f"{base}-{w}.webp", quality=88, method=6)
        else:
            r.save(OUT / f"{base}-{w}.jpg", quality=jpg_q, progressive=True, optimize=True)
        made.append((w, h))
    return made


def digest(*parts):
    h = hashlib.sha1()
    for p in parts:
        h.update(p.read_bytes() if isinstance(p, Path) else str(p).encode())
    return h.hexdigest()[:12]


def main():
    data = json.loads((ROOT / "data" / "site.json").read_text())
    old = json.loads(MANIFEST.read_text()) if MANIFEST.exists() else {}
    man = {}

    def job(key, src, make, extra=""):
        sig = digest(src, extra, "v3")
        if key in old and old[key].get("sig") == sig and (OUT / f"{key}-{old[key]['sizes'][-1][0]}.avif").exists():
            man[key] = old[key]
            return
        info = make()
        info["sig"] = sig
        man[key] = info
        print("imagen", key)

    # Book y descargas en alta
    visibles = [p for p in data["photos"] if not p.get("solo_kit")]
    for p in data["photos"]:
        if not p.get("solo_kit"):
            continue
        f = KIT / f"jose-jorge-{p['id']}.jpg"
        if not f.exists():
            KIT.mkdir(parents=True, exist_ok=True)
            im = load(SRC / "photos" / f"{p['id']}.jpg")
            im.thumbnail((2400, 2400), Image.LANCZOS)
            im.save(f, quality=86, progressive=True, optimize=True)
            print("solo kit", f.name)
    ok = {f"jose-jorge-{p['id']}.jpg" for p in visibles}
    for f in DL.glob("jose-jorge-*.jpg"):
        if f.name not in ok:
            f.unlink()
            print("retirada", f.name)
    for p in visibles:
        src = SRC / "photos" / f"{p['id']}.jpg"
        def make(src=src, p=p):
            im = load(src)
            dl = im.copy(); dl.thumbnail((2400, 2400), Image.LANCZOS)
            dl.save(DL / f"jose-jorge-{p['id']}.jpg", quality=86, progressive=True, optimize=True)
            return {"sizes": save_set(im, p["id"], [480, 960, 1440]), "ratio": im.width / im.height}
        job(p["id"], src, make)
        # Encuadre para la cuadrícula: [x0, y0, x1, y1] en tanto por uno. El visor y la descarga dan la foto entera.
        if p.get("recorte"):
            def make_rec(src=src, p=p):
                im = load(src); W, H = im.size; x0, y0, x1, y1 = p["recorte"]
                im = im.crop((round(x0 * W), round(y0 * H), round(x1 * W), round(y1 * H)))
                return {"sizes": save_set(im, p["id"] + "-rec", [480, 960]), "ratio": im.width / im.height}
            job(p["id"] + "-rec", src, make_rec, extra=str(p["recorte"]))

    # Portada drama: Pelo Largo 1 en blanco y negro
    src = SRC / "photos" / "largo-1.jpg"
    job("hero", src, lambda: {"sizes": save_set(bn(load(src)), "hero", [640, 1000, 1400, 1900], avif_q=55, jpg_q=82), "ratio": None})

    # Pósters de vídeo (16:9). Drama en blanco y negro.
    want = {}
    for v in data["videos"]:
        want[(v["poster"], v["cat"] == "drama")] = True
    for e in data["bugueados"]["episodes"]:
        want[("yt:" + e["yt"], False)] = True
    want[("yt:" + data["bugueados"]["hero_card"], False)] = True
    for (poster, is_bn) in want:
        if poster.startswith("photo:"):
            src = SRC / "photos" / f"{poster[6:]}.jpg"; key = "v-" + poster[6:]; cy = 0.3
        else:
            name = poster[3:] if poster.startswith("yt:") else None
            if name is None:
                continue
            src = SRC / "posters" / f"{name}.jpg"; key = "v-" + name; cy = 0.45
        if not src.exists():
            print("AVISO: falta el fotograma", src.relative_to(ROOT))
            continue
        key += "-bn" if is_bn else ""
        def make(src=src, key=key, cy=cy, is_bn=is_bn):
            im = crop_ratio(load(src), 16 / 9, cx=0.5, cy=cy)
            if is_bn:
                im = bn(im)
            return {"sizes": save_set(im, key, [480, 960]), "ratio": 16 / 9}
        job(key, src, make)
    # Los vídeos con poster "yt" usan su propio ID
    for v in data["videos"]:
        if v["poster"] == "yt":
            src = SRC / "posters" / f"{v['yt']}.jpg"
            is_bn = v["cat"] == "drama"
            key = "v-" + v["yt"] + ("-bn" if is_bn else "")
            if src.exists():
                def make(src=src, key=key, is_bn=is_bn):
                    im = crop_ratio(load(src), 16 / 9, cy=0.45)
                    if is_bn:
                        im = bn(im)
                    return {"sizes": save_set(im, key, [480, 960]), "ratio": 16 / 9}
                job(key, src, make)

    # Marca Bugueados
    src = SRC / "brand" / "bug-logo.png"
    job("bug-logo", src, lambda: {"sizes": save_set(load(src), "bug-logo", [520, 1040], alpha=True), "ratio": None})
    src2 = SRC / "brand" / "bug-sticker.jpg"
    job("bug-sticker", src2, lambda: {"sizes": save_set(load(src2), "bug-sticker", [560, 1080]), "ratio": 1})

    # Borra imágenes que ya no usa la web (fotos o vídeos retirados)
    import re as _re
    for f in OUT.iterdir():
        m = _re.match(r"(.+)-(\d+)\.(avif|jpg|webp)$", f.name)
        if m and m.group(1) not in man and not f.name.startswith("og-"):
            f.unlink()
            print("borrada", f.name)
    MANIFEST.write_text(json.dumps(man, indent=1))
    print("imágenes:", len(man))


if __name__ == "__main__":
    main()
