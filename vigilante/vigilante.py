#!/usr/bin/env python3
"""Vigilante del catálogo público de DUAT TRÁILERES.

Descubre los próximos estrenos en Colombia y sus avances oficiales en español latinoamericano,
verifica cada vídeo, elimina duplicados, retira lo vencido y publica un catálogo firmado.

Fuentes (solo lectura, públicas):
  * Cine Colombia, página pública de próximos estrenos (fecha de estreno en Colombia, sinopsis, póster).
  * Canales oficiales de estudios y editoras en YouTube (feed RSS público).
  * YouTube Data API v3 (videos.list, 1 unidad por cada 50 vídeos) si existe YT_API_KEY;
    sin clave se usa el oEmbed público, que confirma que el vídeo es público e insertable.
  * Wikidata (CC0) para fechas de lanzamiento de videojuegos.

Nunca descarga vídeos. Solo publica identificadores de vídeo del reproductor oficial.
"""
from __future__ import annotations

import base64
import datetime as dt
import json
import os
import re
import sys
import unicodedata
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
FUENTES = RAIZ / "fuentes"
SALIDA = Path(os.environ.get("SALIDA", RAIZ / "salida"))
PAGES_URL = os.environ.get("PAGES_URL", "").rstrip("/")
# Wikimedia exige un User-Agent con contacto; se usa la dirección pública del repositorio del catálogo.
UA = "DUATVisionCatalogo/1.0 (https://github.com/%s)" % os.environ.get("GITHUB_REPOSITORY", "duat-traileres-catalogo")
BOGOTA = dt.timezone(dt.timedelta(hours=-5))
HOY = dt.datetime.now(BOGOTA).date()
CINE_COLOMBIA = "https://www.cinecolombia.com/films/?vista=estrenos"

AVANCE = re.compile(r"\b(tr[aá]iler|trailer|teaser|avance|adelanto|spot)\b", re.I)
# 12-dic (propietario): solo tráileres; nada de partidas, misiones, entrevistas, documentales, explicaciones, recopilaciones,
# remezclas ni recreaciones.
NO_AVANCE = re.compile(r"\b(gameplay|walkthrough|let'?s play|playthrough|misiones|missions|partida|reacci[oó]n|reaction|review|rese[nñ]a|"
                       r"an[aá]lisis|breakdown|explicad[oa]|explained|entrevista|interview|documental|documentary|making of|"
                       r"behind the scenes|recopilaci[oó]n|compilation|remix|mashup|recreaci[oó]n|recreation|fan ?made|parodia|parody|"
                       r"full movie|pel[ií]cula completa|episodio completo|full episode)\b", re.I)
LATINO = re.compile(r"\b(doblad[oa]|doblaje|espa[nñ]ol latino|latino)\b", re.I)
# Doblaje de España o versiones portuguesas: nunca. Versiones subtituladas: solo con pista oficial confirmada.
NO_LATINO = re.compile(r"\b(legendado|dublado|castellano|\[es\])\b", re.I)
SUBTITULADO = re.compile(r"\b(subtitulad[oa]|subt[ií]tulos|english|vose|vos|sub|original)\b", re.I)
# Declaraciones explícitas del editor en la descripción (metadato, no prueba del audio).
DESC_LATINO = re.compile(r"(doblad[oa] al espa[nñ]ol latino|doblaje latino|en espa[nñ]ol latino|audio latino)", re.I)
DESC_NO_LATINO = re.compile(r"\b(subtitulad[oa]|con subt[ií]tulos|versi[oó]n original|castellano)\b", re.I)


# ---------------------------------------------------------------- utilidades
def obtener(url: str, timeout: int = 25) -> bytes:
    if "wikipedia.org" in url or "wikidata.org" in url:
        import time
        time.sleep(1.0)  # ritmo respetuoso con la API de Wikimedia
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept-Language": "es-CO,es;q=0.9"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read(8 * 1024 * 1024)


def normal(texto: str) -> str:
    t = unicodedata.normalize("NFKD", texto.lower())
    t = "".join(c for c in t if not unicodedata.combining(c))
    return re.sub(r"[^a-z0-9]+", " ", t).strip()


def slug(texto: str) -> str:
    return normal(texto).replace(" ", "-")[:100] or "sin-titulo"


def leer_json(ruta: Path, defecto):
    try:
        return json.loads(ruta.read_text(encoding="utf-8"))
    except FileNotFoundError:
        return defecto


def limpio(texto: str, limite: int) -> str:
    texto = re.sub(r"\s+", " ", str(texto or "")).strip()
    texto = "".join(c for c in texto if unicodedata.category(c)[0] != "C")
    return texto[:limite].rstrip()


# ---------------------------------------------------------------- Cine Colombia
def estrenos_cine_colombia() -> list[dict]:
    html = obtener(CINE_COLOMBIA).decode("utf-8", "replace").replace('\\"', '"').replace("\\\\", "\\")
    dec = json.JSONDecoder()
    vistos, peliculas = set(), []
    for m in re.finditer(r'\{"id":"HO\d+","slug":"', html):
        try:
            obj, _ = dec.raw_decode(html, m.start())
        except ValueError:
            continue
        sl, fecha = obj.get("slug"), str(obj.get("releaseDate") or "")[:10]
        if not sl or sl in vistos or not re.fullmatch(r"\d{4}-\d{2}-\d{2}", fecha):
            continue
        vistos.add(sl)
        if dt.date.fromisoformat(fecha) <= HOY:
            continue  # ya estrenada: se retira
        peliculas.append({
            "filmId": sl,
            "title": limpio(obj.get("titleEs") or obj.get("title"), 120),
            "titleAlt": limpio(obj.get("title"), 120),
            "release": fecha,
            "synopsis": limpio(obj.get("shortSynopsis") or obj.get("synopsis"), 600),
            "genre": limpio(", ".join(obj.get("genres") or []), 100),
            # El CDN de pósteres de Cine Colombia exige su propio Referer (protección contra uso externo): no se usa.
            "poster": "",
            "releaseReference": f"https://www.cinecolombia.com/peliculas/{sl}",
            "dateEvidence": f"Fecha de estreno publicada por Cine Colombia · verificada el {HOY.isoformat()}",
            "releaseKind": "theatrical",
            "attribution": "Cine Colombia (cartelera)",
        })
    if len(peliculas) < 5:
        raise RuntimeError(f"Cine Colombia devolvió solo {len(peliculas)} estrenos: estructura cambiada")
    return peliculas


# ---------------------------------------------------------------- YouTube
def videos_canal(canal_id: str) -> list[dict]:
    """Con YT_API_KEY recorre la lista de subidas del canal (hasta 200 vídeos, 1 unidad por cada 50);
    sin clave usa el feed RSS público (solo los 15 más recientes)."""
    clave = os.environ.get("YT_API_KEY", "").strip()
    if clave and canal_id.startswith("UC"):
        salida, token = [], ""
        for _ in range(4):
            q = {"part": "snippet", "playlistId": "UU" + canal_id[2:], "maxResults": 50, "key": clave}
            if token:
                q["pageToken"] = token
            r = json.loads(obtener("https://www.googleapis.com/youtube/v3/playlistItems?" + urllib.parse.urlencode(q)))
            for it in r.get("items", []):
                sn = it.get("snippet", {})
                vid = sn.get("resourceId", {}).get("videoId", "")
                if re.fullmatch(r"[A-Za-z0-9_-]{11}", vid):
                    salida.append({"id": vid, "titulo": sn.get("title", ""), "publicado": sn.get("publishedAt", "")})
            token = r.get("nextPageToken", "")
            if not token:
                break
        return salida
    xml =obtener(f"https://www.youtube.com/feeds/videos.xml?channel_id={canal_id}")
    ns = {"a": "http://www.w3.org/2005/Atom", "yt": "http://www.youtube.com/xml/schemas/2015"}
    salida = []
    for e in ET.fromstring(xml).findall("a:entry", ns):
        vid = e.findtext("yt:videoId", default="", namespaces=ns)
        if re.fullmatch(r"[A-Za-z0-9_-]{11}", vid):
            salida.append({"id": vid, "titulo": e.findtext("a:title", default="", namespaces=ns),
                           "publicado": e.findtext("a:published", default="", namespaces=ns)})
    return salida


def duracion_s(iso: str) -> int | None:
    m = re.fullmatch(r"PT(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?", iso or "")
    return (int(m[1] or 0) * 3600 + int(m[2] or 0) * 60 + int(m[3] or 0)) if m and iso != "PT" else None


def verificar_videos(ids: list[str]) -> dict[str, dict]:
    """Devuelve por vídeo: insertable, publico, bloqueado_co, audio. API si hay clave; si no, oEmbed."""
    clave = os.environ.get("YT_API_KEY", "").strip()
    datos: dict[str, dict] = {}
    if clave:
        for i in range(0, len(ids), 50):
            q = urllib.parse.urlencode({"part": "status,contentDetails,snippet", "id": ",".join(ids[i:i + 50]), "key": clave})
            for it in json.loads(obtener(f"https://www.googleapis.com/youtube/v3/videos?{q}")).get("items", []):
                rr = it.get("contentDetails", {}).get("regionRestriction", {})
                bloqueado = "CO" in rr.get("blocked", []) or ("allowed" in rr and "CO" not in rr["allowed"])
                datos[it["id"]] = {
                    "insertable": it.get("status", {}).get("embeddable", False),
                    "publico": it.get("status", {}).get("privacyStatus") == "public",
                    "infantil": bool(it.get("status", {}).get("madeForKids")),
                    "bloqueado_co": bloqueado,
                    "audio": it.get("snippet", {}).get("defaultAudioLanguage", ""),
                    "desc": it.get("snippet", {}).get("description", "")[:1500],
                    "titulo": it.get("snippet", {}).get("title", ""),
                    "duracion": duracion_s(it.get("contentDetails", {}).get("duration", "")),
                }
        audios: dict[str, int] = {}
        for d in datos.values():
            audios[d["audio"] or "sin dato"] = audios.get(d["audio"] or "sin dato", 0) + 1
        print(f"Verificación: YouTube Data API v3 · {len(datos)}/{len(ids)} vídeos · defaultAudioLanguage {audios}")
        return datos
    print(f"Verificación: oEmbed público (sin YT_API_KEY) · {len(ids)} vídeos")
    for vid in ids:
        try:
            obtener(f"https://www.youtube.com/oembed?format=json&url=https://www.youtube.com/watch?v={vid}", 15)
            datos[vid] = {"insertable": True, "publico": True, "bloqueado_co": False, "audio": ""}
        except Exception:
            datos[vid] = {"insertable": False, "publico": False, "bloqueado_co": False, "audio": ""}
    return datos


def idioma_latino(titulo: str, audio: str, desc: str = "") -> bool | None:
    """True = español latino confirmado; False = descartado; None = dudoso."""
    if NO_LATINO.search(titulo) or SUBTITULADO.search(titulo):
        return False   # no es audio latino (las subtituladas pueden aceptarse con subtítulos oficiales confirmados)
    if audio.lower() in ("es-419", "es-mx", "es-us", "es-co"):
        return True
    if LATINO.search(titulo):
        return True
    a = audio.lower()
    if a and not a.startswith("es"):
        return False  # el editor declara otro idioma de audio (inglés, japonés...)
    # Audio «es» genérico o sin dato: solo una declaración explícita del editor en la descripción lo confirma.
    if DESC_LATINO.search(desc) and not DESC_NO_LATINO.search(desc):
        return True
    return None


LATAM = {"es-419", "es-mx", "es-us", "es-ar", "es-co", "es-cl", "es-pe", "es-ve", "es-uy", "es-ec", "es-gt", "es-cr",
         "es-bo", "es-py", "es-do", "es-pr", "es-pa", "es-hn", "es-ni", "es-sv", "es-cu"}


def pistas_youtube(vid: str, clave: str) -> dict:
    """captions.list (50 u.): idioma ASR (audio hablado) y pistas subidas por el editor (standard/forced, nunca ASR).
    Solo lee metadatos: no descarga subtítulos ni vídeo."""
    q = urllib.parse.urlencode({"part": "snippet", "videoId": vid, "key": clave})
    items = [x.get("snippet", {}) for x in json.loads(obtener(f"https://www.googleapis.com/youtube/v3/captions?{q}")).get("items", [])]
    return {"a": next((x.get("language", "") for x in items if x.get("trackKind", "").lower() == "asr"), ""),
            "s": sorted({x.get("language", "") for x in items if x.get("trackKind", "").lower() in ("standard", "forced")
                         and x.get("language")})}


def subtitulo_oficial(pistas: list[str] | None) -> tuple[str, str] | None:
    """(categoría, pista exacta): primero español latinoamericano ('es-419'), después español ('es')."""
    pistas = pistas or []
    latam = [p for p in pistas if p.lower() in LATAM]
    if latam:
        return "es-419", sorted(latam, key=lambda p: p.lower() != "es-419")[0]
    es = [p for p in pistas if p.lower() == "es" or p.lower().startswith("es-")]
    return ("es", sorted(es, key=lambda p: p.lower() != "es")[0]) if es else None


def modo_idioma(latino: bool | None, pistas: dict | None, canal_alta: bool, titulo: str) -> tuple[str, dict]:
    """Política de idioma de DUAT TRÁILERES (cartelera, juegos y colecciones):
    1) audio español latino; 2) audio original + subtítulos oficiales es-419; 3) audio original + subtítulos oficiales es.
    Devuelve ('publicar'|'escucha'|'descartar', campos de audio)."""
    hablado = pistas["a"] if pistas else "?"
    if NO_LATINO.search(titulo):
        return "descartar", {}
    if latino is True:
        return "publicar", {"audio": "es-419"}
    if latino is None and hablado.lower().startswith("es"):
        return ("publicar" if canal_alta else "escucha"), {"audio": "es-419"}
    extranjero = latino is False or (hablado not in ("?", "") and not hablado.lower().startswith("es"))
    sub = subtitulo_oficial(pistas["s"]) if pistas else None
    if extranjero and sub:
        campos = {"audio": "original", "subtitles": sub[0], "subtitleTrack": sub[1]}
        if re.search(r"subtitulad[oa]", titulo or "", re.I):
            campos["subtitlesBurned"] = True   # texto ya en la imagen: la app no superpone la pista
        return ("publicar" if canal_alta else "escucha"), campos
    if extranjero and pistas is not None:
        return "descartar", {}
    if latino is False:
        return "aplazar", {}   # sin cuota para consultar subtítulos en esta ejecución: se reintenta en la siguiente
    return "escucha", {}


# ---------------------------------------------------------------- Wikidata (videojuegos)
def fecha_videojuego(nombre: str) -> str | None:
    try:
        q = urllib.parse.urlencode({"action": "wbsearchentities", "search": nombre, "language": "es",
                                    "type": "item", "limit": 3, "format": "json"})
        for r in json.loads(obtener(f"https://www.wikidata.org/w/api.php?{q}")).get("search", []):
            ent = json.loads(obtener(f"https://www.wikidata.org/wiki/Special:EntityData/{r['id']}.json"))["entities"][r["id"]]
            claims = ent.get("claims", {})
            es_juego = any(c["mainsnak"].get("datavalue", {}).get("value", {}).get("id") in ("Q7889", "Q4393107")
                           for c in claims.get("P31", []))
            if not es_juego:
                continue
            fechas = sorted(c["mainsnak"]["datavalue"]["value"]["time"][1:11] for c in claims.get("P577", [])
                            if c["mainsnak"].get("datavalue") and c["mainsnak"]["datavalue"]["value"].get("precision", 0) >= 11)
            futuras = [f for f in fechas if f > HOY.isoformat()]
            todas = [c["mainsnak"]["datavalue"]["value"]["time"][1:11] for c in claims.get("P577", [])
                     if c["mainsnak"].get("datavalue")]
            if any(f <= HOY.isoformat() for f in todas):
                return None   # ya lanzado en alguna plataforma o en acceso anticipado: no es un próximo lanzamiento
            if futuras:
                return futuras[0]
    except Exception:
        return None
    return None


# ---------------------------------------------------------------- pósteres (Wikipedia)
def poster_wikipedia(titulos: list[str], anio: str) -> tuple[str, str] | None:
    """Póster oficial identificado en el artículo de Wikipedia de la película (cuadro de información)."""
    api = "https://en.wikipedia.org/w/api.php?"
    for titulo in [t for t in titulos if t]:
        try:
            q = urllib.parse.urlencode({"action": "query", "list": "search", "srsearch": f"{titulo} {anio} film",
                                        "srlimit": 3, "format": "json"})
            for hit in json.loads(obtener(api + q)).get("query", {}).get("search", []):
                if normal(titulo) not in normal(hit["title"]):
                    continue
                q = urllib.parse.urlencode({"action": "parse", "page": hit["title"], "prop": "wikitext",
                                            "section": 0, "format": "json", "redirects": 1})
                texto = json.loads(obtener(api + q)).get("parse", {}).get("wikitext", {}).get("*", "")
                m = re.search(r"\|\s*image\s*=\s*([^|\n}]+\.(?:jpe?g|png))", texto, re.I)
                if not m or "film" not in texto.lower():
                    continue
                archivo = m.group(1).strip().replace(" ", "_")
                q = urllib.parse.urlencode({"action": "query", "titles": f"File:{archivo}", "prop": "imageinfo",
                                            "iiprop": "url", "format": "json"})
                for pagina in json.loads(obtener(api + q)).get("query", {}).get("pages", {}).values():
                    info = (pagina.get("imageinfo") or [{}])[0]
                    if info.get("url", "").startswith("https://upload.wikimedia.org/"):
                        return info["url"].split("?")[0], info.get("descriptionurl", info["url"]).split("?")[0]
        except Exception:
            continue
    return None


# ---------------------------------------------------------------- emparejamiento
def emparejar(titulo_video: str, peliculas: list[dict]) -> tuple[dict | None, bool]:
    """Película del vídeo por título. Devuelve (película, ambiguo)."""
    base = normal(titulo_video.split("|")[0]) + " "
    completo = normal(titulo_video) + " "
    candidatos = []
    for p in peliculas:
        for nombre in {p["title"], p.get("titleAlt", "")} | set(p.get("aliases", [])):
            n = normal(nombre)
            if len(n) >= 3 and (base.startswith(n + " ") or f" {n} " in f" {completo}"):
                candidatos.append((len(n), p))
    if not candidatos:
        return None, False
    candidatos.sort(key=lambda x: -x[0])
    mejores = {id(p) for l, p in candidatos if l == candidatos[0][0]}
    return candidatos[0][1], len(mejores) > 1


def edicion(titulo: str) -> str:
    t = normal(titulo)
    if "teaser" in t:
        return "Teaser oficial doblado"
    if "final" in t:
        return "Tráiler final doblado"
    if re.search(r"\bnuevo\b", t):
        return "Nuevo tráiler oficial doblado"
    m = re.search(r"(trailer|avance)(?:\s+oficial)?\s*(\d)\b(?!\s+de\b)", t)
    if m:
        return f"Tráiler oficial {m.group(2)} doblado"
    return "Tráiler oficial doblado"


# ---------------------------------------------------------------- firma
def firmar(datos: bytes) -> str:
    pem = os.environ.get("CATALOG_SIGNING_KEY", "").strip()
    if not pem:
        raise RuntimeError("Falta CATALOG_SIGNING_KEY: no se publica un catálogo sin firma")
    from cryptography.hazmat.primitives import hashes, serialization
    from cryptography.hazmat.primitives.asymmetric import ec
    clave = serialization.load_pem_private_key(pem.encode(), password=None)
    return base64.b64encode(clave.sign(datos, ec.ECDSA(hashes.SHA256()))).decode()


# ---------------------------------------------------------------- principal
def main() -> int:
    canales = leer_json(FUENTES / "canales.json", {"canales": []})["canales"]
    ajustes = leer_json(FUENTES / "ajustes.json", {})
    bloqueados = set(ajustes.get("videos_bloqueados", []))
    pendientes: list[dict] = []
    # Pistas de YouTube (captions.list, 50 u.): idioma ASR y subtítulos oficiales. Caché `_pistas` en pendientes.json.
    # Los vídeos con ASR extranjero de la caché anterior (`_asr`) se consultan de nuevo para buscar subtítulos oficiales.
    asr: dict[str, str] = {}
    pistas_cache: dict[str, dict] = {}
    if PAGES_URL:
        try:
            _pend = json.loads(obtener(f"{PAGES_URL}/pendientes.json"))
            asr, pistas_cache = _pend.get("_asr", {}), _pend.get("_pistas", {})
        except Exception:
            asr = {}
    asr_estado = {"n": 0, "activo": bool(os.environ.get("YT_API_KEY", "").strip())}

    def pistas(vid: str) -> dict | None:
        if vid in pistas_cache:
            return pistas_cache[vid]
        if asr.get(vid, "x").lower().startswith("es"):
            return {"a": asr[vid], "s": []}   # español hablado en la caché anterior: no hace falta repetir
        if not asr_estado["activo"] or asr_estado["n"] >= int(os.environ.get("CARTELERA_ASR", "20")):
            return None
        asr_estado["n"] += 1
        try:
            pistas_cache[vid] = pistas_youtube(vid, os.environ["YT_API_KEY"].strip())
        except Exception as error:
            print(f"captions.list no disponible ({error}); se desactiva en esta ejecución.")
            asr_estado["activo"] = False
            return None
        return pistas_cache[vid]
    descartados_asr = [0]

    # 1. Estrenos: Cine Colombia + ajustes manuales (los ajustes prevalecen).
    peliculas = {p["filmId"]: p for p in estrenos_cine_colombia()}
    por_titulo = {normal(p["title"]): p for p in peliculas.values()}
    for extra in ajustes.get("peliculas", []):
        destino = peliculas.get(extra["filmId"]) or por_titulo.get(normal(extra.get("title", "")))
        if destino:
            destino.update({k: v for k, v in extra.items() if k != "filmId" and v})
        elif extra.get("release", "") > HOY.isoformat():
            peliculas[extra["filmId"]] = dict(extra)
    lista = list(peliculas.values())

    # 2. Catálogo anterior publicado: conserva los avances ya validados (el RSS solo trae los últimos 15).
    previos: dict[str, list[dict]] = {}
    if PAGES_URL:
        try:
            anterior = json.loads(obtener(f"{PAGES_URL}/catalogo.json"))
            for row in anterior.get("trailers", []):
                if row.get("poster") and row["filmId"] in peliculas and not peliculas[row["filmId"]].get("poster"):
                    peliculas[row["filmId"]].update(poster=row["poster"],
                                                    posterRightsReference=row.get("posterRightsReference", row["poster"]))
                if row.get("youtubeId"):
                    previos.setdefault(row["filmId"], []).append(row)
        except Exception as error:
            print(f"Sin catálogo anterior ({error}); se parte de cero.")

    # 2b. Pósteres que faltan (como máximo 25 búsquedas por ejecución, para ser respetuosos con Wikipedia).
    busquedas = 0
    for p in lista:
        if not p.get("poster") and busquedas < 25:
            busquedas += 1
            hallado = poster_wikipedia([p.get("titleAlt", ""), p["title"]], p["release"][:4])
            if hallado:
                p["poster"], p["posterRightsReference"] = hallado

    # 3. Avances nuevos de los canales oficiales.
    candidatos = []
    for canal in canales:
        try:
            for v in videos_canal(canal["id"]):
                if AVANCE.search(v["titulo"]) and not NO_AVANCE.search(v["titulo"]) and v["id"] not in bloqueados:
                    candidatos.append({**v, "canal": canal})
        except Exception as error:
            print(f"Canal {canal['nombre']} no disponible: {error}")
    aprobados = {a["videoId"]: a["filmId"] for a in ajustes.get("videos_aprobados", [])}
    # Los avances heredados también se verifican (disponible, insertable, no bloqueado en CO, duración y título).
    ids = sorted({c["id"] for c in candidatos} | set(aprobados) | {r["youtubeId"] for f in previos.values() for r in f})
    verif = verificar_videos(ids) if ids else {}

    videos: dict[str, list[dict]] = {}
    consultas_juego, juegos_sin_fecha = [0], [0]
    print(f"Candidatos de canales oficiales: {len(candidatos)}")
    for c in candidatos:
        v, canal = verif.get(c["id"], {}), c["canal"]
        if not (v.get("insertable") and v.get("publico")) or v.get("bloqueado_co"):
            continue
        latino = True if c["id"] in aprobados else idioma_latino(c["titulo"], v.get("audio", ""), v.get("desc", ""))
        if NO_LATINO.search(c["titulo"]) and c["id"] not in aprobados:
            continue   # doblaje de España o portugués
        pelicula = None
        if c["id"] in aprobados:
            pelicula = peliculas.get(aprobados[c["id"]])
        else:
            pelicula, ambiguo = emparejar(c["titulo"], lista)
            if ambiguo:
                pendientes.append({"videoId": c["id"], "titulo": c["titulo"], "motivo": "coincide con varias películas"})
                continue
        if pelicula is None and canal.get("tipo") == "videojuegos":
            nombre = c["titulo"].split("|")[0].split(" - ")[0].strip()
            # Con 200 subidas por canal, Wikidata solo se consulta para avances latinos (máx. 40 por ejecución).
            if not latino or consultas_juego[0] >= 40:
                continue
            consultas_juego[0] += 1
            fecha = fecha_videojuego(nombre)
            if fecha and latino:
                fid = "juego-" + slug(nombre)
                pelicula = peliculas.setdefault(fid, {
                    "filmId": fid, "title": limpio(nombre, 120), "release": fecha, "releaseKind": "game",
                    "synopsis": "Próximo lanzamiento de videojuego.", "genre": "Videojuego",
                    "releaseReference": f"https://www.wikidata.org/w/index.php?search={urllib.parse.quote(nombre)}",
                    "dateEvidence": f"Fecha de lanzamiento según Wikidata · verificada el {HOY.isoformat()}",
                    "attribution": canal["nombre"], "poster": ""})
                lista.append(pelicula)
            else:
                juegos_sin_fecha[0] += 1  # lanzado o sin fecha futura en Wikidata: no es un próximo estreno
                continue
        if pelicula is None:
            continue  # avance de algo que no está en la cartelera colombiana
        info = None if latino is True else pistas(c["id"])
        hablado = info["a"] if info else "?"
        decision, campos = modo_idioma(latino, info, canal.get("confianza") == "alta", c["titulo"])
        if decision in ("descartar", "aplazar"):
            descartados_asr[0] += decision == "descartar"
            continue  # otro idioma hablado y sin subtítulos oficiales en español: nunca se publica
        if decision == "escucha":
            pendientes.append({"videoId": c["id"], "titulo": c["titulo"], "filmId": pelicula["filmId"], "canal": canal["nombre"],
                               "audioMetadato": v.get("audio", "") or "sin dato",
                               "idiomaHabladoASR": {"?": "sin comprobar", "": "sin pista ASR"}.get(hablado, hablado),
                               "subtitulosOficiales": (info or {}).get("s", []),
                               "motivo": "canal en revisión" if campos else "idioma sin confirmar"})
            continue
        videos.setdefault(pelicula["filmId"], []).append({
            "youtubeId": c["id"], "channel": canal["nombre"], "edition": edicion(c["titulo"]), **campos,
            "published": (c["publicado"][:19] + "Z") if len(c["publicado"]) >= 19 else ""})
    for fid, filas in previos.items():
        for row in filas:
            x = verif.get(row["youtubeId"]) if verif else {"insertable": True, "publico": True}
            if (row["youtubeId"] not in bloqueados and x and x.get("insertable") and x.get("publico", True)
                    and not x.get("bloqueado_co")):
                fila = {k: row[k] for k in ("youtubeId", "channel", "edition", "published", "audio", "subtitles",
                                            "subtitleTrack", "subtitlesBurned") if k in row}
                if x.get("titulo"):
                    fila["edition"] = edicion(x["titulo"])   # misma clasificación que los avances nuevos
                videos.setdefault(fid, []).append(fila)
    for vid, fid in aprobados.items():
        canal = ajustes.get("canal_aprobados", {}).get(vid, "Canal oficial")
        if fid in peliculas and verif.get(vid, {}).get("insertable"):
            videos.setdefault(fid, []).append({"youtubeId": vid, "channel": canal, "edition": "Tráiler oficial doblado"})

    # 4. Catálogo: una fila por avance, o una ficha si la película aún no tiene avances. Sin duplicados.
    ahora = dt.datetime.now(dt.timezone.utc)
    filas, usados = [], set()
    for p in sorted(peliculas.values(), key=lambda x: (x["release"], x["title"])):
        if p["release"] <= HOY.isoformat():
            continue  # retiro automático
        comun = {
            "filmId": p["filmId"][:120], "title": p["title"], "status": "scheduled", "release": p["release"],
            "releaseKind": p.get("releaseKind", "theatrical"), "releaseRegion": "CO",
            "releaseReference": p["releaseReference"], "dateEvidence": p.get("dateEvidence", "")[:160],
            "published": ahora.strftime("%Y-%m-%dT%H:%M:%SZ"),
            "synopsis": p.get("synopsis") or "Próximo estreno en Colombia.", "genre": p.get("genre", ""),
        }
        if p.get("poster", "").startswith("https://"):
            ref = p.get("posterRightsReference", p["releaseReference"])
            # Uso autorizado solo con licencia libre (Wikimedia Commons) o aprobación expresa en fuentes/ajustes.json.
            # Los pósteres no libres de Wikipedia se publican con su referencia y la app solo los muestra en Developer.
            aprobado = bool(p.get("posterUseApproved")) or urllib.parse.urlparse(ref).netloc == "commons.wikimedia.org"
            comun.update(poster=p["poster"], posterUseApproved=aprobado, posterRightsReference=ref)
        # Duplicados: mismo vídeo, o la misma pieza (misma edición) subida por otro canal regional.
        # Los avances aprobados a mano van primero y siempre se conservan.
        propios, ediciones = [], {}

        def misma_pieza(v: dict, ed: str) -> bool:
            """Misma edición y misma duración (±2 s) = la misma pieza resubida, del mismo canal o de otro regional.
            Sin duración conocida, misma edición desde otro canal se trata como resubida regional."""
            d = verif.get(v["youtubeId"], {}).get("duracion")
            for o in propios:
                if normal(o.get("edition", "")) != ed:
                    continue
                do = verif.get(o["youtubeId"], {}).get("duracion")
                if d and do:
                    if abs(d - do) <= 2:
                        return True
                elif o.get("channel") != v.get("channel"):
                    return True
            return False
        # Prioridad: aprobados, doblaje latino, subtítulos oficiales es-419 y, por último, subtítulos en español.
        lista_videos = sorted(videos.get(p["filmId"], []), key=lambda v: (v["youtubeId"] not in aprobados,
                              v.get("audio", "es-419") != "es-419", v.get("subtitles") == "es"))
        for v in lista_videos:
            ed = normal(v.get("edition", ""))
            # Misma edición desde OTRO canal = resubida regional de la misma pieza. Del mismo canal se conservan todas.
            if v["youtubeId"] in usados or (v["youtubeId"] not in aprobados and misma_pieza(v, ed)):
                continue
            usados.add(v["youtubeId"])
            ediciones.setdefault(ed, v.get("channel"))
            propios.append(v)
        if not propios:
            filas.append({**comun, "attribution": p.get("attribution", "Cine Colombia (cartelera)")})
        for v in propios:
            fila = {**comun, "youtubeId": v["youtubeId"], "channel": v["channel"], "audio": v.get("audio", "es-419"),
                    "edition": v.get("edition", "Tráiler oficial doblado")}
            if fila["audio"] == "original":
                fila.update(subtitles=v["subtitles"], subtitleTrack=v["subtitleTrack"])
                if v.get("subtitlesBurned"):
                    fila["subtitlesBurned"] = True
            if re.fullmatch(r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z", v.get("published", "")):
                fila["published"] = v["published"]
            filas.append(fila)

    con_avance = len({f["filmId"] for f in filas if "youtubeId" in f})
    manifiesto = {"version": 2, "revision": int(ahora.strftime("%Y%m%d%H%M")), "region": "CO",
                  "generated": ahora.strftime("%Y-%m-%dT%H:%M:%SZ"), "trailers": filas}
    datos = json.dumps(manifiesto, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
    if len(datos) > 512 * 1024:
        raise RuntimeError("Catálogo mayor de 512 KB")

    SALIDA.mkdir(parents=True, exist_ok=True)
    (SALIDA / "catalogo.json").write_bytes(datos)
    (SALIDA / "catalogo.json.sig").write_text(firmar(datos), encoding="ascii")
    print(f"Cartelera: descartados por idioma hablado (ASR): {descartados_asr[0]} · consultas ASR nuevas: {asr_estado['n']}")
    (SALIDA / "pendientes.json").write_text(json.dumps({"generated": manifiesto["generated"], "pendientes": pendientes,
                                                        "_asr": asr, "_pistas": pistas_cache},
                                                       ensure_ascii=False, indent=1), encoding="utf-8")
    # Política III.E.4.j: vídeos «Made for Kids» publicados; la app debe desactivar el seguimiento en ellos.
    infantiles = sorted(v for v in usados if verif.get(v, {}).get("infantil"))
    (SALIDA / "infantiles.json").write_text(json.dumps({"generated": manifiesto["generated"], "madeForKids": infantiles}),
                                            encoding="utf-8")
    print(f"Avances «Made for Kids» publicados: {len(infantiles)}")
    (SALIDA / ".nojekyll").write_text("")
    (SALIDA / "index.html").write_text(
        "<!doctype html><meta charset=utf-8><title>Catálogo DUAT TRÁILERES</title>"
        "<p>Catálogo público y firmado de próximos estrenos en Colombia y avances oficiales "
        "(reproductor oficial de YouTube). <a href=catalogo.json>catalogo.json</a> · "
        "<a href=pendientes.json>pendientes de revisión</a></p>", encoding="utf-8")
    print(f"Videojuegos latinos sin fecha futura verificable (omitidos): {juegos_sin_fecha[0]}")
    resumen = (f"Estrenos:{len({f['filmId'] for f in filas})} · con avance: {con_avance} · "
               f"avances: {len(usados)} · pendientes: {len(pendientes)} · {len(datos)//1024} KB")
    print(resumen)
    if os.environ.get("GITHUB_STEP_SUMMARY"):
        with open(os.environ["GITHUB_STEP_SUMMARY"], "a", encoding="utf-8") as f:
            f.write(f"### Catálogo DUAT TRÁILERES\n\n{resumen}\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
