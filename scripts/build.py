#!/usr/bin/env python3
"""Processa as mídias e gera desdobramentos.html a partir de content/desdobramentos.json.

Uso:
  scripts/build.py --source "/caminho/Obras"   # processa mídias novas (pula as já feitas) e gera o HTML
  scripts/build.py --html-only                 # só regera o HTML (ex.: depois de editar textos)

Item do manifesto pode ser {"file": "x.mp4", "low": true, "poster_at": 1, "alt": "...", "caption": "..."} para vídeos longos (960 px, qualidade menor).

Mídias (saída em assets/media/<slug>/), sem metadados (EXIF/GPS removidos):
  imagem -> <stem>.jpg (lado maior <= 1800 px) + <stem>-thumb.jpg (480x480, recorte)
  vídeo  -> <stem>.mp4 (H.264/AAC, faststart) + <stem>.webm (VP9/Opus) + <stem>-poster.jpg
            (lado maior <= 1280 px)
"""
import argparse, html, json, subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MANIFEST = ROOT / "content" / "desdobramentos.json"
OUT = ROOT / "assets" / "media"
IMG_EXT = {".jpg", ".jpeg", ".png"}
VID_EXT = {".mp4", ".mov", ".m4v"}

def run(cmd):
    subprocess.run(cmd, check=True, stdin=subprocess.DEVNULL)

def ff(*args):
    run(["ffmpeg", "-loglevel", "error", "-y", *args])

def probe(path):
    out = subprocess.check_output(
        ["ffprobe", "-v", "error", "-select_streams", "v:0",
         "-show_entries", "stream=width,height", "-of", "csv=p=0", str(path)], text=True)
    w, h = out.strip().split(",")[:2]
    return int(w), int(h)

def fit(n):  # limita o lado maior a n px, mantendo proporção
    return f"scale='if(gt(iw,ih),min({n},iw),-2)':'if(gt(iw,ih),-2,min({n},ih))'"

def process(src: Path, dst: Path, low=False, poster_at=1):
    stem, ext = src.stem, src.suffix.lower()
    dst.mkdir(parents=True, exist_ok=True)
    if ext in IMG_EXT:
        full, thumb = dst / f"{stem}.jpg", dst / f"{stem}-thumb.jpg"
        if not full.exists():
            ff("-i", str(src), "-map_metadata", "-1", "-vf", fit(1800), "-q:v", "4", str(full))
        if not thumb.exists():
            ff("-i", str(src), "-map_metadata", "-1",
               "-vf", "scale=480:480:force_original_aspect_ratio=increase,crop=480:480",
               "-q:v", "5", str(thumb))
    elif ext in VID_EXT:
        mp4, webm, poster = dst / f"{stem}.mp4", dst / f"{stem}.webm", dst / f"{stem}-poster.jpg"
        vf = fit(960 if low else 1280) + ",format=yuv420p"
        if not mp4.exists():
            ff("-i", str(src), "-map_metadata", "-1", "-vf", vf, "-c:v", "libx264",
               "-profile:v", "high", "-level", "4.1", "-preset", "slow", "-crf", "28" if low else "24",
               "-c:a", "aac", "-b:a", "128k", "-movflags", "+faststart", str(mp4))
        if not webm.exists():
            ff("-i", str(mp4), "-map_metadata", "-1", "-c:v", "libvpx-vp9", "-crf", "38" if low else "34", "-b:v", "0",
               "-row-mt", "1", "-cpu-used", "2", "-c:a", "libopus", "-b:a", "96k", str(webm))
        if not poster.exists():
            ff("-ss", str(poster_at), "-i", str(mp4), "-frames:v", "1", "-q:v", "3", str(poster))
    else:
        sys.exit(f"formato não suportado: {src}")

def is_video(name): return Path(name).suffix.lower() in VID_EXT

def build_media(manifest, source: Path):
    for s in manifest["sections"]:
        for item in [s["featured"], *s["gallery"]]:
            item = as_item(item); name = item["file"]
            src = source / s["folder"] / name
            if not src.exists():
                sys.exit(f"não encontrado: {src}")
            print("→", s["slug"], name, flush=True)
            process(src, OUT / s["slug"], item.get("low", False), item.get("poster_at", 1))

def esc(t): return html.escape(t, quote=True)

def rel(p): return p.relative_to(ROOT).as_posix()

def render_featured(s, item):
    d = OUT / s["slug"]; stem = Path(item["file"]).stem
    alt = item.get("alt") or f'{s["title"]}'
    if is_video(item["file"]):
        w, h = probe(d / f"{stem}.mp4")
        cls = "featured portrait" if h > w else "featured"
        media = (f'<video controls preload="metadata" playsinline width="{w}" height="{h}" '
                 f'poster="{rel(d / (stem + "-poster.jpg"))}" aria-label="{esc(alt)}">\n'
                 f'          <source src="{rel(d / (stem + ".mp4"))}" type="video/mp4">\n'
                 f'          <source src="{rel(d / (stem + ".webm"))}" type="video/webm">\n'
                 f'          Seu navegador não suporta vídeo HTML5. <a href="{rel(d / (stem + ".mp4"))}">Baixar o vídeo</a>.\n'
                 f'        </video>')
    else:
        w, h = probe(d / f"{stem}.jpg")
        cls = "featured portrait" if h > w else "featured"
        media = f'<img src="{rel(d / (stem + ".jpg"))}" alt="{esc(alt)}" width="{w}" height="{h}">'
    cap = item.get("caption")
    figcap = f'\n        <figcaption>{esc(cap)}</figcaption>' if cap else ""
    return f'      <figure class="{cls}">\n        {media}{figcap}\n      </figure>'

def render_gallery(s, items):
    if not items: return ""
    d = OUT / s["slug"]; lis = []
    for i, item in enumerate(items, 1):
        stem = Path(item["file"]).stem
        alt = item.get("alt") or f'{s["title"]} — mídia {i}'
        if is_video(item["file"]):
            w, h = probe(d / f"{stem}.mp4")
            a = (f'<a href="{rel(d / (stem + ".mp4"))}" data-type="video" data-w="{w}" data-h="{h}" '
                 f'data-webm="{rel(d / (stem + ".webm"))}" data-poster="{rel(d / (stem + "-poster.jpg"))}" '
                 f'aria-label="Reproduzir vídeo: {esc(alt)}"><img src="{rel(d / (stem + "-thumb.jpg"))}" '
                 f'alt="" width="480" height="480" loading="lazy"><span class="play" aria-hidden="true">▶</span></a>')
        else:
            a = (f'<a href="{rel(d / (stem + ".jpg"))}" data-type="image" data-alt="{esc(alt)}">'
                 f'<img src="{rel(d / (stem + "-thumb.jpg"))}" alt="{esc(alt)}" width="480" height="480" loading="lazy"></a>')
        lis.append(f"        <li>{a}</li>")
    return '      <ul class="gallery" aria-label="Galeria: ' + esc(s["title"]) + '">\n' + "\n".join(lis) + "\n      </ul>"

def as_item(x): return x if isinstance(x, dict) else {"file": x}

TEMPLATE = (ROOT / "scripts" / "desdobramentos.template.html").read_text(encoding="utf-8")

def build_html(manifest):
    parts = []
    for s in manifest["sections"]:
        text = s.get("text", "").strip()
        if not text: print(f'aviso: sem texto em "{s["title"]}"', file=sys.stderr)
        paras = "".join(f"      <p>{esc(p)}</p>\n" for p in text.split("\n\n") if p.strip())
        parts.append(
            f'    <section class="work{" band" if s.get("band") else ""}" id="{s["slug"]}">\n      <h2>{esc(s["title"])}</h2>\n{paras}'
            f'{render_featured(s, as_item(s["featured"]))}\n'
            f'{render_gallery(s, [as_item(g) for g in s["gallery"]])}\n    </section>')
    intro = manifest.get("intro", "").strip()
    intro_html = "".join(f'    <p class="lead">{esc(p)}</p>\n' for p in intro.split("\n\n") if p.strip())
    out = TEMPLATE.replace("<!--INTRO-->", intro_html).replace("<!--SECTIONS-->", "\n\n".join(parts))
    (ROOT / "desdobramentos.html").write_text(out, encoding="utf-8")
    print("desdobramentos.html gerado")

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--source", type=Path)
    ap.add_argument("--html-only", action="store_true")
    a = ap.parse_args()
    m = json.loads(MANIFEST.read_text(encoding="utf-8"))
    if not a.html_only:
        if not a.source: ap.error("--source é obrigatório (ou use --html-only)")
        build_media(m, a.source)
    build_html(m)
