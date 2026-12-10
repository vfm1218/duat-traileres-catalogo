    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
#!/usr/bin/env python3
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
"""Vigilante del catálogo público de DUAT TRÁILERES.
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")

    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
Descubre los próximos estrenos en Colombia y sus avances oficiales en español latinoamericano,
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
verifica cada vídeo, elimina duplicados, retira lo vencido y publica un catálogo firmado.
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")

    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
Fuentes (solo lectura, públicas):
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
  * Cine Colombia, página pública de próximos estrenos (fecha de estreno en Colombia, sinopsis, póster).
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
  * Canales oficiales de estudios y editoras en YouTube (feed RSS público).
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
  * YouTube Data API v3 (videos.list, 1 unidad por cada 50 vídeos) si existe YT_API_KEY;
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
    sin clave se usa el oEmbed público, que confirma que el vídeo es público e insertable.
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
  * Wikidata (CC0) para fechas de lanzamiento de videojuegos.
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")

    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
Nunca descarga vídeos. Solo publica identificadores de vídeo del reproductor oficial.
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
"""
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
from __future__ import annotations
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")

    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
import base64
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
import datetime as dt
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
import json
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
import os
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
import re
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
import sys
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
import unicodedata
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
import urllib.parse
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
import urllib.request
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
import xml.etree.ElementTree as ET
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
from pathlib import Path
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")

    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
RAIZ = Path(__file__).resolve().parent.parent
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
FUENTES = RAIZ / "fuentes"
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
SALIDA = Path(os.environ.get("SALIDA", RAIZ / "salida"))
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
PAGES_URL = os.environ.get("PAGES_URL", "").rstrip("/")
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
# Wikimedia exige un User-Agent con contacto; se usa la dirección pública del repositorio del catálogo.
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
UA = "DUATVisionCatalogo/1.0 (https://github.com/%s)" % os.environ.get("GITHUB_REPOSITORY", "duat-traileres-catalogo")
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
BOGOTA = dt.timezone(dt.timedelta(hours=-5))
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
HOY = dt.datetime.now(BOGOTA).date()
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
CINE_COLOMBIA = "https://www.cinecolombia.com/films/?vista=estrenos"
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")

    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
AVANCE = re.compile(r"\b(tr[aá]iler|trailer|teaser|avance|adelanto|spot)\b", re.I)
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
LATINO = re.compile(r"\b(doblad[oa]|doblaje|espa[nñ]ol latino|latino)\b", re.I)
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
NO_LATINO = re.compile(r"\b(subtitulad[oa]|legendado|dublado|castellano|\[es\]|english|vose|vos|sub)\b", re.I)
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
# Declaraciones explícitas del editor en la descripción (metadato, no prueba del audio).
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
DESC_LATINO = re.compile(r"(doblad[oa] al espa[nñ]ol latino|doblaje latino|en espa[nñ]ol latino|audio latino)", re.I)
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
DESC_NO_LATINO = re.compile(r"\b(subtitulad[oa]|con subt[ií]tulos|versi[oó]n original|castellano)\b", re.I)
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")

    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")

    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
# ---------------------------------------------------------------- utilidades
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
def obtener(url: str, timeout: int = 25) -> bytes:
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
    if "wikipedia.org" in url or "wikidata.org" in url:
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
        import time
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
        time.sleep(1.0)  # ritmo respetuoso con la API de Wikimedia
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept-Language": "es-CO,es;q=0.9"})
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
    with urllib.request.urlopen(req, timeout=timeout) as r:
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
        return r.read(8 * 1024 * 1024)
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")

    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")

    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
def normal(texto: str) -> str:
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
    t = unicodedata.normalize("NFKD", texto.lower())
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
    t = "".join(c for c in t if not unicodedata.combining(c))
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
    return re.sub(r"[^a-z0-9]+", " ", t).strip()
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")

    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")

    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
def slug(texto: str) -> str:
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
    return normal(texto).replace(" ", "-")[:100] or "sin-titulo"
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")

    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")

    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
def leer_json(ruta: Path, defecto):
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
    try:
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
        return json.loads(ruta.read_text(encoding="utf-8"))
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
    except FileNotFoundError:
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
        return defecto
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")

    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")

    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
def limpio(texto: str, limite: int) -> str:
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
    texto = re.sub(r"\s+", " ", str(texto or "")).strip()
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
    texto = "".join(c for c in texto if unicodedata.category(c)[0] != "C")
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
    return texto[:limite].rstrip()
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")

    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")

    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
# ---------------------------------------------------------------- Cine Colombia
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
def estrenos_cine_colombia() -> list[dict]:
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
    html = obtener(CINE_COLOMBIA).decode("utf-8", "replace").replace('\\"', '"').replace("\\\\", "\\")
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
    dec = json.JSONDecoder()
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
    vistos, peliculas = set(), []
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
    for m in re.finditer(r'\{"id":"HO\d+","slug":"', html):
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
        try:
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
            obj, _ = dec.raw_decode(html, m.start())
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
        except ValueError:
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
            continue
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
        sl, fecha = obj.get("slug"), str(obj.get("releaseDate") or "")[:10]
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
        if not sl or sl in vistos or not re.fullmatch(r"\d{4}-\d{2}-\d{2}", fecha):
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
            continue
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
        vistos.add(sl)
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
        if dt.date.fromisoformat(fecha) <= HOY:
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
            continue  # ya estrenada: se retira
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
        peliculas.append({
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
            "filmId": sl,
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
            "title": limpio(obj.get("titleEs") or obj.get("title"), 120),
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
            "titleAlt": limpio(obj.get("title"), 120),
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
            "release": fecha,
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
            "synopsis": limpio(obj.get("shortSynopsis") or obj.get("synopsis"), 600),
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
            "genre": limpio(", ".join(obj.get("genres") or []), 100),
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
            # El CDN de pósteres de Cine Colombia exige su propio Referer (protección contra uso externo): no se usa.
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
            "poster": "",
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
            "releaseReference": f"https://www.cinecolombia.com/peliculas/{sl}",
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
            "dateEvidence": f"Fecha de estreno publicada por Cine Colombia · verificada el {HOY.isoformat()}",
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
            "releaseKind": "theatrical",
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
            "attribution": "Cine Colombia (cartelera)",
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
        })
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
    if len(peliculas) < 5:
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
        raise RuntimeError(f"Cine Colombia devolvió solo {len(peliculas)} estrenos: estructura cambiada")
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
    return peliculas
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")

    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")

    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
# ---------------------------------------------------------------- YouTube
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
def videos_canal(canal_id: str) -> list[dict]:
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
    """Con YT_API_KEY recorre la lista de subidas del canal (hasta 200 vídeos, 1 unidad por cada 50);
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
    sin clave usa el feed RSS público (solo los 15 más recientes)."""
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
    clave = os.environ.get("YT_API_KEY", "").strip()
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
    if clave and canal_id.startswith("UC"):
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
        salida, token = [], ""
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
        for _ in range(4):
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
            q = {"part": "snippet", "playlistId": "UU" + canal_id[2:], "maxResults": 50, "key": clave}
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
            if token:
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
                q["pageToken"] = token
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
            r = json.loads(obtener("https://www.googleapis.com/youtube/v3/playlistItems?" + urllib.parse.urlencode(q)))
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
            for it in r.get("items", []):
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
                sn = it.get("snippet", {})
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
                vid = sn.get("resourceId", {}).get("videoId", "")
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
                if re.fullmatch(r"[A-Za-z0-9_-]{11}", vid):
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
                    salida.append({"id": vid, "titulo": sn.get("title", ""), "publicado": sn.get("publishedAt", "")})
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
            token = r.get("nextPageToken", "")
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
            if not token:
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
                break
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
        return salida
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
    xml =obtener(f"https://www.youtube.com/feeds/videos.xml?channel_id={canal_id}")
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
    ns = {"a": "http://www.w3.org/2005/Atom", "yt": "http://www.youtube.com/xml/schemas/2015"}
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
    salida = []
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
    for e in ET.fromstring(xml).findall("a:entry", ns):
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
        vid = e.findtext("yt:videoId", default="", namespaces=ns)
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
        if re.fullmatch(r"[A-Za-z0-9_-]{11}", vid):
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
            salida.append({"id": vid, "titulo": e.findtext("a:title", default="", namespaces=ns),
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
                           "publicado": e.findtext("a:published", default="", namespaces=ns)})
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
    return salida
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")

    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")

    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
def verificar_videos(ids: list[str]) -> dict[str, dict]:
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
    """Devuelve por vídeo: insertable, publico, bloqueado_co, audio. API si hay clave; si no, oEmbed."""
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
    clave = os.environ.get("YT_API_KEY", "").strip()
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
    datos: dict[str, dict] = {}
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
    if clave:
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
        for i in range(0, len(ids), 50):
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
            q = urllib.parse.urlencode({"part": "status,contentDetails,snippet", "id": ",".join(ids[i:i + 50]), "key": clave})
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
            for it in json.loads(obtener(f"https://www.googleapis.com/youtube/v3/videos?{q}")).get("items", []):
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
                rr = it.get("contentDetails", {}).get("regionRestriction", {})
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
                bloqueado = "CO" in rr.get("blocked", []) or ("allowed" in rr and "CO" not in rr["allowed"])
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
                datos[it["id"]] = {
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
                    "insertable": it.get("status", {}).get("embeddable", False),
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
                    "publico": it.get("status", {}).get("privacyStatus") == "public",
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
                    "bloqueado_co": bloqueado,
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
                    "audio": it.get("snippet", {}).get("defaultAudioLanguage", ""),
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
                    "desc": it.get("snippet", {}).get("description", "")[:1500],
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
                }
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
        audios: dict[str, int] = {}
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
        for d in datos.values():
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
            audios[d["audio"] or "sin dato"] = audios.get(d["audio"] or "sin dato", 0) + 1
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
        print(f"Verificación: YouTube Data API v3 · {len(datos)}/{len(ids)} vídeos · defaultAudioLanguage {audios}")
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
        return datos
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
    print(f"Verificación: oEmbed público (sin YT_API_KEY) · {len(ids)} vídeos")
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
    for vid in ids:
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
        try:
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
            obtener(f"https://www.youtube.com/oembed?format=json&url=https://www.youtube.com/watch?v={vid}", 15)
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
            datos[vid] = {"insertable": True, "publico": True, "bloqueado_co": False, "audio": ""}
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
        except Exception:
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
            datos[vid] = {"insertable": False, "publico": False, "bloqueado_co": False, "audio": ""}
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
    return datos
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")

    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")

    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
def idioma_latino(titulo: str, audio: str, desc: str = "") -> bool | None:
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
    """True = español latino confirmado; False = descartado; None = dudoso."""
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
    if NO_LATINO.search(titulo):
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
        return False
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
    if audio.lower() in ("es-419", "es-mx", "es-us", "es-co"):
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
        return True
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
    if LATINO.search(titulo):
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
        return True
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
    a = audio.lower()
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
    if a and not a.startswith("es"):
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
        return False  # el editor declara otro idioma de audio (inglés, japonés...)
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
    # Audio «es» genérico o sin dato: solo una declaración explícita del editor en la descripción lo confirma.
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
    if DESC_LATINO.search(desc) and not DESC_NO_LATINO.search(desc):
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
        return True
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
    return None
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")

    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")

    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
# ---------------------------------------------------------------- Wikidata (videojuegos)
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
def fecha_videojuego(nombre: str) -> str | None:
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
    try:
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
        q = urllib.parse.urlencode({"action": "wbsearchentities", "search": nombre, "language": "es",
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
                                    "type": "item", "limit": 3, "format": "json"})
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
        for r in json.loads(obtener(f"https://www.wikidata.org/w/api.php?{q}")).get("search", []):
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
            ent = json.loads(obtener(f"https://www.wikidata.org/wiki/Special:EntityData/{r['id']}.json"))["entities"][r["id"]]
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
            claims = ent.get("claims", {})
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
            es_juego = any(c["mainsnak"].get("datavalue", {}).get("value", {}).get("id") in ("Q7889", "Q4393107")
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
                           for c in claims.get("P31", []))
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
            if not es_juego:
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
                continue
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
            fechas = sorted(c["mainsnak"]["datavalue"]["value"]["time"][1:11] for c in claims.get("P577", [])
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
                            if c["mainsnak"].get("datavalue") and c["mainsnak"]["datavalue"]["value"].get("precision", 0) >= 11)
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
            futuras = [f for f in fechas if f > HOY.isoformat()]
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
            if futuras:
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
                return futuras[0]
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
    except Exception:
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
        return None
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
    return None
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")

    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")

    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
# ---------------------------------------------------------------- pósteres (Wikipedia)
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
def poster_wikipedia(titulos: list[str], anio: str) -> tuple[str, str] | None:
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
    """Póster oficial identificado en el artículo de Wikipedia de la película (cuadro de información)."""
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
    api = "https://en.wikipedia.org/w/api.php?"
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
    for titulo in [t for t in titulos if t]:
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
        try:
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
            q = urllib.parse.urlencode({"action": "query", "list": "search", "srsearch": f"{titulo} {anio} film",
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
                                        "srlimit": 3, "format": "json"})
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
            for hit in json.loads(obtener(api + q)).get("query", {}).get("search", []):
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
                if normal(titulo) not in normal(hit["title"]):
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
                    continue
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
                q = urllib.parse.urlencode({"action": "parse", "page": hit["title"], "prop": "wikitext",
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
                                            "section": 0, "format": "json", "redirects": 1})
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
                texto = json.loads(obtener(api + q)).get("parse", {}).get("wikitext", {}).get("*", "")
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
                m = re.search(r"\|\s*image\s*=\s*([^|\n}]+\.(?:jpe?g|png))", texto, re.I)
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
                if not m or "film" not in texto.lower():
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
                    continue
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
                archivo = m.group(1).strip().replace(" ", "_")
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
                q = urllib.parse.urlencode({"action": "query", "titles": f"File:{archivo}", "prop": "imageinfo",
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
                                            "iiprop": "url", "format": "json"})
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
                for pagina in json.loads(obtener(api + q)).get("query", {}).get("pages", {}).values():
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
                    info = (pagina.get("imageinfo") or [{}])[0]
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
                    if info.get("url", "").startswith("https://upload.wikimedia.org/"):
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
                        return info["url"].split("?")[0], info.get("descriptionurl", info["url"]).split("?")[0]
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
        except Exception:
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
            continue
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
    return None
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")

    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")

    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
# ---------------------------------------------------------------- emparejamiento
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
def emparejar(titulo_video: str, peliculas: list[dict]) -> tuple[dict | None, bool]:
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
    """Película del vídeo por título. Devuelve (película, ambiguo)."""
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
    base = normal(titulo_video.split("|")[0]) + " "
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
    completo = normal(titulo_video) + " "
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
    candidatos = []
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
    for p in peliculas:
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
        for nombre in {p["title"], p.get("titleAlt", "")} | set(p.get("aliases", [])):
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
            n = normal(nombre)
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
            if len(n) >= 3 and (base.startswith(n + " ") or f" {n} " in f" {completo}"):
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
                candidatos.append((len(n), p))
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
    if not candidatos:
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
        return None, False
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
    candidatos.sort(key=lambda x: -x[0])
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
    mejores = {id(p) for l, p in candidatos if l == candidatos[0][0]}
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
    return candidatos[0][1], len(mejores) > 1
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")

    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")

    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
def edicion(titulo: str) -> str:
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
    t = normal(titulo)
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
    if "teaser" in t:
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
        return "Teaser oficial doblado"
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
    if "final" in t:
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
        return "Tráiler final doblado"
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
    m = re.search(r"(trailer|avance)\s*(\d)", t)
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
    if m:
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
        return f"Tráiler oficial {m.group(2)} doblado"
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
    return "Tráiler oficial doblado"
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")

    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")

    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
# ---------------------------------------------------------------- firma
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
def firmar(datos: bytes) -> str:
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
    pem = os.environ.get("CATALOG_SIGNING_KEY", "").strip()
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
    if not pem:
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
        raise RuntimeError("Falta CATALOG_SIGNING_KEY: no se publica un catálogo sin firma")
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
    from cryptography.hazmat.primitives import hashes, serialization
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
    from cryptography.hazmat.primitives.asymmetric import ec
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
    clave = serialization.load_pem_private_key(pem.encode(), password=None)
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
    return base64.b64encode(clave.sign(datos, ec.ECDSA(hashes.SHA256()))).decode()
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")

    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")

    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
# ---------------------------------------------------------------- principal
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
def main() -> int:
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
    canales = leer_json(FUENTES / "canales.json", {"canales": []})["canales"]
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
    ajustes = leer_json(FUENTES / "ajustes.json", {})
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
    bloqueados = set(ajustes.get("videos_bloqueados", []))
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
    pendientes: list[dict] = []
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")

    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
    # 1. Estrenos: Cine Colombia + ajustes manuales (los ajustes prevalecen).
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
    peliculas = {p["filmId"]: p for p in estrenos_cine_colombia()}
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
    por_titulo = {normal(p["title"]): p for p in peliculas.values()}
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
    for extra in ajustes.get("peliculas", []):
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
        destino = peliculas.get(extra["filmId"]) or por_titulo.get(normal(extra.get("title", "")))
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
        if destino:
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
            destino.update({k: v for k, v in extra.items() if k != "filmId" and v})
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
        elif extra.get("release", "") > HOY.isoformat():
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
            peliculas[extra["filmId"]] = dict(extra)
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
    lista = list(peliculas.values())
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")

    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
    # 2. Catálogo anterior publicado: conserva los avances ya validados (el RSS solo trae los últimos 15).
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
    previos: dict[str, list[dict]] = {}
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
    if PAGES_URL:
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
        try:
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
            anterior = json.loads(obtener(f"{PAGES_URL}/catalogo.json"))
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
            for row in anterior.get("trailers", []):
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
                if row.get("poster") and row["filmId"] in peliculas and not peliculas[row["filmId"]].get("poster"):
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
                    peliculas[row["filmId"]].update(poster=row["poster"],
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
                                                    posterRightsReference=row.get("posterRightsReference", row["poster"]))
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
                if row.get("youtubeId"):
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
                    previos.setdefault(row["filmId"], []).append(row)
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
        except Exception as error:
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
            print(f"Sin catálogo anterior ({error}); se parte de cero.")
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")

    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
    # 2b. Pósteres que faltan (como máximo 25 búsquedas por ejecución, para ser respetuosos con Wikipedia).
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
    busquedas = 0
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
    for p in lista:
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
        if not p.get("poster") and busquedas < 25:
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
            busquedas += 1
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
            hallado = poster_wikipedia([p.get("titleAlt", ""), p["title"]], p["release"][:4])
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
            if hallado:
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
                p["poster"], p["posterRightsReference"] = hallado
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")

    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
    # 3. Avances nuevos de los canales oficiales.
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
    candidatos = []
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
    for canal in canales:
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
        try:
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
            for v in videos_canal(canal["id"]):
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
                if AVANCE.search(v["titulo"]) and v["id"] not in bloqueados:
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
                    candidatos.append({**v, "canal": canal})
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
        except Exception as error:
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
            print(f"Canal {canal['nombre']} no disponible: {error}")
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
    aprobados = {a["videoId"]: a["filmId"] for a in ajustes.get("videos_aprobados", [])}
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
    ids = sorted({c["id"] for c in candidatos} | set(aprobados))
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
    verif = verificar_videos(ids) if ids else {}
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")

    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
    videos: dict[str, list[dict]] = {}
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
    consultas_juego, juegos_sin_fecha = [0], [0]
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
    print(f"Candidatos de canales oficiales: {len(candidatos)}")
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
    for c in candidatos:
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
        v, canal = verif.get(c["id"], {}), c["canal"]
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
        if not (v.get("insertable") and v.get("publico")) or v.get("bloqueado_co"):
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
            continue
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
        latino = True if c["id"] in aprobados else idioma_latino(c["titulo"], v.get("audio", ""), v.get("desc", ""))
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
        if latino is False:
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
            continue
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
        pelicula = None
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
        if c["id"] in aprobados:
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
            pelicula = peliculas.get(aprobados[c["id"]])
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
        else:
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
            pelicula, ambiguo = emparejar(c["titulo"], lista)
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
            if ambiguo:
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
                pendientes.append({"videoId": c["id"], "titulo": c["titulo"], "motivo": "coincide con varias películas"})
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
                continue
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
        if pelicula is None and canal.get("tipo") == "videojuegos":
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
            nombre = c["titulo"].split("|")[0].split(" - ")[0].strip()
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
            # Con 200 subidas por canal, Wikidata solo se consulta para avances latinos (máx. 40 por ejecución).
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
            if not latino or consultas_juego[0] >= 40:
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
                continue
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
            consultas_juego[0] += 1
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
            fecha = fecha_videojuego(nombre)
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
            if fecha and latino:
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
                fid = "juego-" + slug(nombre)
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
                pelicula = peliculas.setdefault(fid, {
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
                    "filmId": fid, "title": limpio(nombre, 120), "release": fecha, "releaseKind": "game",
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
                    "synopsis": "Próximo lanzamiento de videojuego.", "genre": "Videojuego",
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
                    "releaseReference": f"https://www.wikidata.org/w/index.php?search={urllib.parse.quote(nombre)}",
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
                    "dateEvidence": f"Fecha de lanzamiento según Wikidata · verificada el {HOY.isoformat()}",
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
                    "attribution": canal["nombre"], "poster": ""})
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
                lista.append(pelicula)
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
            else:
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
                pendientes.append({"videoId": c["id"], "titulo": c["titulo"], "motivo": "videojuego sin fecha verificable"})
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
                continue
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
        if pelicula is None:
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
            continue  # avance de algo que no está en la cartelera colombiana
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
        if latino is None or canal.get("confianza") != "alta":
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
            pendientes.append({"videoId": c["id"], "titulo": c["titulo"], "filmId": pelicula["filmId"],
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
                               "audioMetadato": v.get("audio", "") or "sin dato",
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
                               "motivo": "idioma sin confirmar" if latino is None else "canal en revisión"})
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
            continue
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
        videos.setdefault(pelicula["filmId"], []).append({
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
            "youtubeId": c["id"], "channel": canal["nombre"], "edition": edicion(c["titulo"]),
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
            "published": (c["publicado"][:19] + "Z") if len(c["publicado"]) >= 19 else ""})
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
    for fid, filas in previos.items():
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
        for row in filas:
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
            if row["youtubeId"] not in bloqueados and verif.get(row["youtubeId"], {"insertable": True}).get("insertable", True):
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
                videos.setdefault(fid, []).append({k: row[k] for k in ("youtubeId", "channel", "edition", "published") if k in row})
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
    for vid, fid in aprobados.items():
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
        canal = ajustes.get("canal_aprobados", {}).get(vid, "Canal oficial")
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
        if fid in peliculas and verif.get(vid, {}).get("insertable"):
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
            videos.setdefault(fid, []).append({"youtubeId": vid, "channel": canal, "edition": "Tráiler oficial doblado"})
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")

    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
    # 4. Catálogo: una fila por avance, o una ficha si la película aún no tiene avances. Sin duplicados.
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
    ahora = dt.datetime.now(dt.timezone.utc)
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
    filas, usados = [], set()
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
    for p in sorted(peliculas.values(), key=lambda x: (x["release"], x["title"])):
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
        if p["release"] <= HOY.isoformat():
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
            continue  # retiro automático
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
        comun = {
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
            "filmId": p["filmId"][:120], "title": p["title"], "status": "scheduled", "release": p["release"],
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
            "releaseKind": p.get("releaseKind", "theatrical"), "releaseRegion": "CO",
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
            "releaseReference": p["releaseReference"], "dateEvidence": p.get("dateEvidence", "")[:160],
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
            "published": ahora.strftime("%Y-%m-%dT%H:%M:%SZ"),
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
            "synopsis": p.get("synopsis") or "Próximo estreno en Colombia.", "genre": p.get("genre", ""),
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
        }
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
        if p.get("poster", "").startswith("https://"):
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
            comun.update(poster=p["poster"], posterUseApproved=True,
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
                         posterRightsReference=p.get("posterRightsReference", p["releaseReference"]))
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
        # Duplicados: mismo vídeo, o la misma pieza (misma edición) subida por otro canal regional.
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
        # Los avances aprobados a mano van primero y siempre se conservan.
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
        propios, ediciones = [], set()
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
        lista_videos = sorted(videos.get(p["filmId"], []), key=lambda v: v["youtubeId"] not in aprobados)
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
        for v in lista_videos:
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
            ed = normal(v.get("edition", ""))
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
            if v["youtubeId"] in usados or (v["youtubeId"] not in aprobados and ed in ediciones):
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
                continue
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
            usados.add(v["youtubeId"])
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
            ediciones.add(ed)
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
            propios.append(v)
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
        if not propios:
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
            filas.append({**comun, "attribution": p.get("attribution", "Cine Colombia (cartelera)")})
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
        for v in propios:
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
            fila = {**comun, "youtubeId": v["youtubeId"], "channel": v["channel"], "audio": "es-419",
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
                    "edition": v.get("edition", "Tráiler oficial doblado")}
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
            if re.fullmatch(r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z", v.get("published", "")):
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
                fila["published"] = v["published"]
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
            filas.append(fila)
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")

    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
    con_avance = len({f["filmId"] for f in filas if "youtubeId" in f})
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
    manifiesto = {"version": 2, "revision": int(ahora.strftime("%Y%m%d%H%M")), "region": "CO",
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
                  "generated": ahora.strftime("%Y-%m-%dT%H:%M:%SZ"), "trailers": filas}
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
    datos = json.dumps(manifiesto, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
    if len(datos) > 512 * 1024:
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
        raise RuntimeError("Catálogo mayor de 512 KB")
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")

    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
    SALIDA.mkdir(parents=True, exist_ok=True)
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
    (SALIDA / "catalogo.json").write_bytes(datos)
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
    (SALIDA / "catalogo.json.sig").write_text(firmar(datos), encoding="ascii")
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
    (SALIDA / "pendientes.json").write_text(json.dumps({"generated": manifiesto["generated"], "pendientes": pendientes},
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
                                                       ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
    (SALIDA / ".nojekyll").write_text("")
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
    (SALIDA / "index.html").write_text(
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
        "<!doctype html><meta charset=utf-8><title>Catálogo DUAT TRÁILERES</title>"
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
        "<p>Catálogo público y firmado de próximos estrenos en Colombia y avances oficiales "
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
        "(reproductor oficial de YouTube). <a href=catalogo.json>catalogo.json</a> · "
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
        "<a href=pendientes.json>pendientes de revisión</a></p>", encoding="utf-8")
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
    resumen = (f"Estrenos: {len({f['filmId'] for f in filas})} · con avance: {con_avance} · "
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
               f"avances: {len(usados)} · pendientes: {len(pendientes)} · {len(datos)//1024} KB")
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
    print(resumen)
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
    if os.environ.get("GITHUB_STEP_SUMMARY"):
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
        with open(os.environ["GITHUB_STEP_SUMMARY"], "a", encoding="utf-8") as f:
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
            f.write(f"### Catálogo DUAT TRÁILERES\n\n{resumen}\n")
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
    return 0
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")

    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")

    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
if __name__ == "__main__":
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
    sys.exit(main())
