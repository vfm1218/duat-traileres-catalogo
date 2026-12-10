#!/usr/bin/env python3
"""Colecciones legendarias y categorías de DUAT TRÁILERES (cine, videojuegos, anime).

Publica `legendario.json` firmado (ECDSA P-256, `.sig`) y `legendario-pendientes.json`:
  * proximos: clasificación por categoría de los estrenos de `catalogo.json` (ya generado por vigilante.py).
  * legendario: sagas cronológicas con ficha verificada en Wikidata (año, estudio/desarrollador, plataformas,
    género, clasificación por edades), carátula del artículo de Wikipedia y avances oficiales.
Avances: YouTube Data API search.list (100 unidades) limitado por ejecución y repetido cada 30 días por título;
solo se aceptan vídeos insertables de canales oficiales. Español latino confirmado -> publicado; canal original
(posible avance sin diálogo) o idioma dudoso -> pendiente de escucha del propietario. Nunca otro idioma.
Los títulos legendarios no se retiran por fecha; solo se retiran avances que dejan de estar disponibles.
"""
from __future__ import annotations
import html
import json
import os
import re
import sys
import urllib.parse
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from vigilante import (AVANCE, FUENTES, HOY, PAGES_URL, SALIDA, firmar, idioma_latino, leer_json, normal,  # noqa: E402
                       obtener, slug, verificar_videos)

MAX_BUSQUEDAS = int(os.environ.get("LEGENDARIO_BUSQUEDAS", "10"))   # 10 x 100 = 1 000 unidades por ejecución
MAX_FICHAS = 20
DIAS_REBUSQUEDA = 30
EXCLUIR = re.compile(r"\b(gameplay|walkthrough|review|rese[nñ]a|an[aá]lisis|reacci[oó]n|reaction|tutorial|gu[ií]a|"
                     r"recopilaci[oó]n|compilation|fan ?made|fan film|livestream|directo|en vivo|unboxing|speedrun|"
                     r"mod|parodia|parody|explicad[oa]|explained|ending|final|lore|momentos|top \d+)\b", re.I)
# Versiones regionales no latinas publicadas por las editoras (Ubisoft etiqueta [ES]=España, [DE], [FR]...).
REGION_NO_LATINA = re.compile(r"\[(es|de|fr|it|uk|ru|pl|jp|nl|br|pt|au|europe|eu|north america|na|us)\]|"
                              r"\b(castellano|espa[nñ]a)\b", re.I)
CLASES = {
    "videojuegos": {"Q7889", "Q4393107", "Q21125433", "Q865493", "Q1755420"},
    "cine": {"Q11424", "Q202866", "Q24862", "Q1257444", "Q229390", "Q20650540"},
    "anime": {"Q20650540", "Q63952888", "Q1107", "Q202866", "Q11424", "Q581714"},
}
PROPS = {"desarrollador": "P178", "editora": "P123", "plataformas": "P400", "genero": "P136", "estudio": "P272",
         "director": "P57", "esrb": "P852", "pegi": "P908", "mpa": "P1657"}
GENERACION = {"PlayStation": 5, "Nintendo 64": 5, "Sega Saturn": 5, "PlayStation 2": 6, "Xbox": 6, "GameCube": 6,
              "Dreamcast": 6, "PlayStation 3": 7, "Xbox 360": 7, "Wii": 7, "PlayStation Portable": 7,
              "PlayStation 4": 8, "Xbox One": 8, "Nintendo Switch": 8, "Wii U": 8, "PlayStation Vita": 8,
              "PlayStation 5": 9, "Xbox Series X/S": 9, "Xbox Series X and Series S": 9, "Nintendo Switch 2": 10}


def wd_entidad(qid: str) -> dict:
    return json.loads(obtener(f"https://www.wikidata.org/wiki/Special:EntityData/{qid}.json"))["entities"][qid]


def ficha_wikidata(titulo: str, anio: int, categoria: str) -> dict | None:
    """Busca el título en Wikidata, comprueba clase y año (±1) y devuelve los identificadores de la ficha."""
    for idioma in ("en", "es"):
        q = urllib.parse.urlencode({"action": "wbsearchentities", "search": titulo, "language": idioma,
                                    "type": "item", "limit": 6, "format": "json"})
        for r in json.loads(obtener(f"https://www.wikidata.org/w/api.php?{q}")).get("search", []):
            ent = wd_entidad(r["id"])
            cl = ent.get("claims", {})
            clases = {c["mainsnak"].get("datavalue", {}).get("value", {}).get("id") for c in cl.get("P31", [])}
            if not clases & CLASES[categoria]:
                continue
            anios = sorted(int(c["mainsnak"]["datavalue"]["value"]["time"][1:5]) for c in cl.get("P577", [])
                           if c["mainsnak"].get("datavalue"))
            if not anios or abs(anios[0] - anio) > 1:
                continue
            ids = {k: [c["mainsnak"]["datavalue"]["value"]["id"] for c in cl.get(p, [])
                       if c["mainsnak"].get("datavalue", {}).get("type") == "wikibase-entityid"][:6]
                   for k, p in PROPS.items()}
            fechas = sorted(c["mainsnak"]["datavalue"]["value"]["time"][1:11] for c in cl.get("P577", [])
                            if c["mainsnak"].get("datavalue"))
            enlaces = ent.get("sitelinks", {})
            return {"wikidata": r["id"], "anio": anios[0], "fecha": fechas[0] if fechas else "",
                    "tituloEs": ent.get("labels", {}).get("es", {}).get("value", ""),
                    "wikipediaEn": enlaces.get("enwiki", {}).get("title", ""), "_ids": ids}
    return None


def etiquetas(qids: set[str]) -> dict[str, str]:
    salida, lista = {}, sorted(qids)
    for i in range(0, len(lista), 50):
        q = urllib.parse.urlencode({"action": "wbgetentities", "ids": "|".join(lista[i:i + 50]), "props": "labels",
                                    "languages": "es|en", "format": "json"})
        for qid, e in json.loads(obtener(f"https://www.wikidata.org/w/api.php?{q}")).get("entities", {}).items():
            lb = e.get("labels", {})
            salida[qid] = (lb.get("es") or lb.get("en") or {}).get("value", "")
    return salida


def caratula(pagina: str) -> tuple[str, str] | None:
    """Carátula o póster del cuadro de información del artículo de Wikipedia en inglés (archivo identificado)."""
    api = "https://en.wikipedia.org/w/api.php?"
    # pageimages excluye imágenes no libres (carátulas): se lee el campo image del cuadro de información.
    q = urllib.parse.urlencode({"action": "parse", "page": pagina, "prop": "wikitext", "section": 0,
                                "redirects": 1, "format": "json"})
    texto = json.loads(obtener(api + q)).get("parse", {}).get("wikitext", {}).get("*", "")
    m = re.search(r"\|\s*image\s*=\s*(?:\[\[(?:File|Image):)?([^|\n}\]]+\.(?:jpe?g|png|webp))", texto, re.I)
    for nombre in ([m.group(1).strip().replace(" ", "_")] if m else []):
        q = urllib.parse.urlencode({"action": "query", "titles": f"File:{nombre}", "prop": "imageinfo",
                                    "iiprop": "url", "format": "json"})
        for f in json.loads(obtener(api + q)).get("query", {}).get("pages", {}).values():
            info = (f.get("imageinfo") or [{}])[0]
            if info.get("url", "").startswith("https://upload.wikimedia.org/"):
                return info["url"], info.get("descriptionurl", info["url"])
    return None


def buscar(consulta: str, clave: str) -> list[dict]:
    q = urllib.parse.urlencode({"part": "snippet", "q": consulta, "type": "video", "maxResults": 25,
                                "regionCode": "CO", "relevanceLanguage": "es", "videoEmbeddable": "true", "key": clave})
    salida = []
    for it in json.loads(obtener(f"https://www.googleapis.com/youtube/v3/search?{q}")).get("items", []):
        sn = it.get("snippet", {})
        salida.append({"id": it.get("id", {}).get("videoId", ""), "titulo": html.unescape(sn.get("title", "")),
                       "canal": sn.get("channelId", ""), "publicado": sn.get("publishedAt", "")[:10]})
    return [s for s in salida if re.fullmatch(r"[A-Za-z0-9_-]{11}", s["id"])]


def coincide(video: str, nombres: list[str]) -> bool:
    v = normal(video)
    return any(n and len(n) >= 4 and n in v for n in (normal(x) for x in nombres))


def categoria_proximo(fila: dict) -> str:
    if fila.get("releaseKind") == "game":
        return "videojuegos"
    texto = normal(" ".join(str(fila.get(k, "")) for k in ("genre", "channel", "synopsis")))
    return "anime" if "anime" in texto or "crunchyroll" in texto else "cine"


def main() -> int:
    clave = os.environ.get("YT_API_KEY", "").strip()
    semilla = leer_json(FUENTES / "legendario.json", {"colecciones": []})
    latinos = {c["id"]: c["nombre"] for c in leer_json(FUENTES / "canales.json", {"canales": []})["canales"]}
    originales = {c["id"]: c["nombre"] for c in semilla.get("canales_originales", [])}
    aprobados = {a["videoId"]: a for a in semilla.get("aprobados", [])}
    bloqueados = set(semilla.get("bloqueados", []))

    # Estado anterior publicado (los workflows no escriben en el repositorio).
    previo, previos_pend = {}, []
    if PAGES_URL:
        try:
            previo = json.loads(obtener(f"{PAGES_URL}/legendario.json"))
            previos_pend = json.loads(obtener(f"{PAGES_URL}/legendario-pendientes.json")).get("pendientes", [])
        except Exception as error:
            print(f"Sin colección legendaria anterior ({error}); se parte de cero.")
    fichas = previo.get("_fichas", {})
    busquedas = previo.get("_busquedas", {})
    avances_previos = previo.get("_avances", {})

    # 1. Fichas verificadas en Wikidata + carátulas (máximo MAX_FICHAS nuevas por ejecución).
    titulos = []
    for col in semilla["colecciones"]:
        for orden, (nombre, anio) in enumerate(col["titulos"]):
            titulos.append({"id": f"{col['id']}-{slug(nombre)}-{anio}", "col": col, "orden": orden,
                            "titulo": nombre, "anio": anio})
    nuevas = 0
    for t in titulos:
        previa = fichas.get(t["id"])
        sin_caratula = previa and previa.get("wikipediaEn") and not previa.get("poster") and not previa.get("_sinCaratula")
        if (previa and not sin_caratula) or nuevas >= MAX_FICHAS:
            continue
        nuevas += 1
        try:
            f = previa if sin_caratula else (ficha_wikidata(t["titulo"], t["anio"], t["col"]["categoria"])
                                             or {"wikidata": "", "_ids": {}})
            f["_sinCaratula"] = bool(sin_caratula)  # un solo reintento de carátula por título
            if f.get("wikipediaEn"):
                hallada = caratula(f["wikipediaEn"])
                if hallada:
                    f["poster"], f["posterRightsReference"] = hallada
            fichas[t["id"]] = f
        except Exception as error:
            print(f"Ficha no disponible para {t['titulo']}: {error}")
    qids = {q for f in fichas.values() for v in f.get("_ids", {}).values() for q in v}
    nombres = etiquetas(qids) if qids else {}

    # 2. Búsqueda de avances oficiales (cada título como máximo una vez cada 30 días).
    candidatos: dict[str, dict] = {p["videoId"]: p for p in previos_pend}
    hechas = 0
    if clave:
        for t in sorted(titulos, key=lambda x: busquedas.get(x["id"], "")):
            ultima = busquedas.get(t["id"], "")
            if hechas >= MAX_BUSQUEDAS:
                break
            if ultima and (HOY - __import__("datetime").date.fromisoformat(ultima)).days < DIAS_REBUSQUEDA:
                continue
            f = fichas.get(t["id"], {})
            consulta = f"{f.get('tituloEs') or t['titulo']} tráiler"
            try:
                resultados = buscar(consulta, clave)
            except Exception as error:
                print(f"Búsqueda no disponible ({error}); se detiene por esta ejecución.")
                break
            hechas += 1
            busquedas[t["id"]] = HOY.isoformat()
            for r in resultados:
                if r["id"] in bloqueados or (r["canal"] not in latinos and r["canal"] not in originales):
                    continue
                if not AVANCE.search(r["titulo"]) and not re.search(r"\b(intro|cinem[aá]tic[oa]|cinematic|opening)\b",
                                                                    r["titulo"], re.I):
                    continue
                if EXCLUIR.search(r["titulo"]) or REGION_NO_LATINA.search(r["titulo"]):
                    continue
                # Se asigna al título de la saga con el nombre más largo contenido en el vídeo; con nombres iguales
                # (God of War 2005/2018, Resident Evil 4 2005/2023) gana el año más cercano a la publicación.
                saga = [x for x in titulos if x["col"] is t["col"]]
                aciertos = [x for x in saga if coincide(r["titulo"], [x["titulo"], fichas.get(x["id"], {}).get("tituloEs", "")])]
                if not aciertos:
                    continue
                pub = int(r["publicado"][:4] or 0)
                mejor = max(aciertos, key=lambda x: (len(normal(x["titulo"])), -abs(x["anio"] - pub)))
                candidatos[r["id"]] = {"videoId": r["id"], "tituloId": mejor["id"], "titulo": r["titulo"],
                                       "canal": latinos.get(r["canal"]) or originales.get(r["canal"]),
                                       "canalTipo": "latino" if r["canal"] in latinos else "original",
                                       "publicado": r["publicado"],
                                       "enlace": f"https://www.youtube.com/watch?v={r['id']}"}

    # 3. Verificación de disponibilidad e idioma (videos.list, 1 unidad por cada 50).
    ids = sorted((set(candidatos) | set(aprobados) | {a["youtubeId"] for v in avances_previos.values() for a in v})
                 - bloqueados)
    verif = verificar_videos(ids) if (ids and clave) else {}
    avances: dict[str, list[dict]] = {}
    pendientes = []

    def publicar(tid: str, vid: str, canal: str, idioma: str):
        if not any(a["youtubeId"] == vid for a in avances.get(tid, [])):
            avances.setdefault(tid, []).append({"youtubeId": vid, "channel": canal, "audio": idioma,
                                                "madeForKids": verif.get(vid, {}).get("infantil", False)})

    def disponible(vid: str) -> bool:
        v = verif.get(vid, {})
        return bool(v.get("insertable") and v.get("publico") and not v.get("bloqueado_co"))

    for vid, a in aprobados.items():
        if disponible(vid) and a.get("idioma") in ("es-419", "sin-dialogo"):
            publicar(a["tituloId"], vid, a.get("canal", ""), a["idioma"])
    for tid, lista in avances_previos.items():
        for a in lista:
            if disponible(a["youtubeId"]) and a["youtubeId"] not in bloqueados:
                publicar(tid, a["youtubeId"], a["channel"], a["audio"])
    for vid, c in candidatos.items():
        if vid in aprobados or not disponible(vid) or REGION_NO_LATINA.search(c["titulo"]) or EXCLUIR.search(c["titulo"]):
            continue
        v = verif[vid]
        latino = idioma_latino(c["titulo"], v.get("audio", ""), v.get("desc", ""))
        if c["canalTipo"] == "latino" and latino is True:
            publicar(c["tituloId"], vid, c["canal"], "es-419")
        elif latino is None and (v.get("audio", "") in ("", "zxx", "es") or c["canalTipo"] == "latino"):
            # Sin idioma declarado o «zxx» (sin contenido lingüístico): posible avance sin diálogo -> escucha.
            pendientes.append({**c, "audioMetadato": v.get("audio", "") or "sin dato",
                               "motivo": "canal original: escuchar si es un avance sin diálogo o tiene versión latina"
                               if c["canalTipo"] == "original" else "idioma sin confirmar"})

    # 4. Colecciones cronológicas.
    colecciones = []
    for col in semilla["colecciones"]:
        items = []
        for t in sorted((x for x in titulos if x["col"] is col), key=lambda x: (x["anio"], x["orden"])):
            f = fichas.get(t["id"], {})
            ids_ = f.get("_ids", {})
            lab = {k: [nombres.get(q, "") for q in v if nombres.get(q)] for k, v in ids_.items()}
            plataformas = lab.get("plataformas", [])
            gens = [GENERACION[p] for p in plataformas if p in GENERACION]
            clasif = [x for x in (lab.get("esrb", []) + lab.get("pegi", []) + lab.get("mpa", [])) if x]
            items.append({k: v for k, v in {
                "id": t["id"], "title": t["titulo"], "titleEs": f.get("tituloEs", ""),
                "year": f.get("anio") or t["anio"], "releaseDate": f.get("fecha", ""),
                "verified": bool(f.get("wikidata")), "wikidata": f.get("wikidata", ""),
                "developer": lab.get("desarrollador", []), "publisher": lab.get("editora", []),
                "studio": lab.get("estudio", []), "director": lab.get("director", []),
                "platforms": plataformas, "generation": min(gens) if gens else None,
                "genre": lab.get("genero", []), "ageRating": clasif,
                "poster": f.get("poster", ""), "posterRightsReference": f.get("posterRightsReference", ""),
                "trailers": avances.get(t["id"], []),
            }.items() if v not in ("", [], None)})
        colecciones.append({"id": col["id"], "category": col["categoria"], "saga": col["saga"], "titles": items})

    catalogo = leer_json(SALIDA / "catalogo.json", {"trailers": []})
    proximos = sorted({(r["filmId"], categoria_proximo(r)) for r in catalogo.get("trailers", [])})
    import datetime as dt
    ahora = dt.datetime.now(dt.timezone.utc)
    manifiesto = {"version": 3, "revision": int(ahora.strftime("%Y%m%d%H%M")), "region": "CO",
                  "generated": ahora.strftime("%Y-%m-%dT%H:%M:%SZ"),
                  "categories": ["cine", "videojuegos", "anime"],
                  "upcoming": [{"filmId": f, "category": c} for f, c in proximos],
                  "legendary": colecciones,
                  "_fichas": fichas, "_busquedas": busquedas, "_avances": avances}
    datos = json.dumps(manifiesto, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
    SALIDA.mkdir(parents=True, exist_ok=True)
    (SALIDA / "legendario.json").write_bytes(datos)
    (SALIDA / "legendario.json.sig").write_text(firmar(datos), encoding="ascii")
    (SALIDA / "legendario-pendientes.json").write_text(json.dumps(
        {"generated": manifiesto["generated"], "pendientes": pendientes}, ensure_ascii=False, indent=1), encoding="utf-8")
    total_t = len(titulos)
    resumen = (f"Legendario: {len(colecciones)} sagas · {total_t} títulos · fichas verificadas: "
               f"{sum(1 for f in fichas.values() if f.get('wikidata'))}/{total_t} · carátulas: "
               f"{sum(1 for f in fichas.values() if f.get('poster'))} · con avance: {len(avances)} · avances: "
               f"{sum(len(v) for v in avances.values())} · pendientes: {len(pendientes)} · búsquedas: {hechas} "
               f"({hechas * 100} u.) · buscados: {len(busquedas)}/{total_t} · {len(datos) // 1024} KB")
    print(resumen)
    if os.environ.get("GITHUB_STEP_SUMMARY"):
        with open(os.environ["GITHUB_STEP_SUMMARY"], "a", encoding="utf-8") as fh:
            fh.write(f"\n{resumen}\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
