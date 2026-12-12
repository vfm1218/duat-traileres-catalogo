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
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from vigilante import (AVANCE, FUENTES, HOY, PAGES_URL, SALIDA, firmar, idioma_latino, leer_json, modo_idioma,  # noqa: E402
                       normal, obtener, pistas_youtube, slug, verificar_videos)

MAX_BUSQUEDAS = int(os.environ.get("LEGENDARIO_BUSQUEDAS", "10"))   # 10 x 100 = 1 000 unidades por ejecución
MAX_FICHAS = 20
MAX_ASR = int(os.environ.get("LEGENDARIO_ASR", "25"))   # captions.list: 25 x 50 = 1 250 unidades por ejecución
DIAS_REBUSQUEDA = 30
EXCLUIR = re.compile(r"\b(gameplay|walkthrough|review|rese[nñ]a|an[aá]lisis|reacci[oó]n|reaction|tutorial|gu[ií]a|"
                     r"recopilaci[oó]n|compilation|fan ?made|fan film|livestream|directo|en vivo|unboxing|speedrun|"
                     r"mod|parodia|parody|explicad[oa]|explained|ending|final explicado|final boss|jefe final|true ending|lore|momentos|top \d+|map pack|dlc|expansion pack|"
                     # 12-dic (propietario): solo avances; nada de misiones, partidas, guías ni contenido de terceros.
                     r"misiones|missions|misi[oó]n \d+|mission \d+|let'?s play|partida|playthrough|longplay|boss fight|consejos|tips|"
                     r"how to|guide|entrevista|interview|behind the scenes|detr[aá]s de c[aá]maras|making of|dev ?diary|"
                     r"diario de desarrollo|podcast|stream|speed ?run|cutscenes?|all cinematics|pel[ií]cula completa|full movie|"
                     r"documental|documentary|breakdown|recap|episodio completo|full episode|remix|mashup|recreaci[oó]n|recreation)\b", re.I)
# DUAT INTROS LEGENDARIAS: aperturas originales de series. Nunca episodios, versiones de aficionados ni covers.
INTRO = re.compile(r"\b(intro|opening|apertura|entrada|title sequence|main title|tema (de )?(apertura|inicio|entrada)|"
                   r"cortinilla|presentaci[oó]n|theme song|theme tune|main titles?|tema musical)\b", re.I)
INTRO_EXCLUIR = re.compile(r"\b(episodios?|episodes?|cap[ií]tulos?|completo|full episode|full movie|cover|karaoke|lyrics?|letra|8.?bit|piano|"
                           r"guitar|guitarra|remake|fan|ai|ia|reimagin\w*|tribute|homenaje|ending|cierre|reaction|reacci[oó]n|"
                           r"remix|mashup|parodia|parody|lego|minecraft|roblox|recreaci[oó]n|recreation|shot for shot|every\b.*\bintros?|all (the )?intros|todas las intros|intros? \(seasons? \d+ ?- ?\d+|recopilaci[oó]n|compilation|remix(es)?|literal|animatic|asl|on keys|keyboard|teclado|\d+ ?(minutes|minutos|hours?|horas)|loop|extended|extendida)\b", re.I)
# Versiones regionales no latinas publicadas por las editoras (Ubisoft etiqueta [ES]=España, [DE], [FR]...).
REGION_NO_LATINA = re.compile(r"\[(es|de|fr|it|uk|ru|pl|jp|nl|br|pt|au|europe|eu|north america|na|us)\]|"
                              r"\b(castellano|espa[nñ]a)\b", re.I)
CLASES = {
    "videojuegos": {"Q7889", "Q4393107", "Q21125433", "Q865493", "Q1755420"},
    "cine": {"Q11424", "Q202866", "Q24862", "Q1257444", "Q229390", "Q20650540"},
    "anime": {"Q20650540", "Q63952888", "Q1107", "Q202866", "Q11424", "Q581714"},
    "intros": {"Q5398426", "Q63952888", "Q117467246", "Q581714", "Q1259759", "Q15416", "Q526877", "Q21191270"},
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
            anios = sorted(int(c["mainsnak"]["datavalue"]["value"]["time"][1:5]) for c in cl.get("P577", []) + cl.get("P580", [])
                           if c["mainsnak"].get("datavalue"))   # P580: inicio de emisión de una serie
            if not anios or abs(anios[0] - anio) > 1:
                continue
            ids = {k: [c["mainsnak"]["datavalue"]["value"]["id"] for c in cl.get(p, [])
                       if c["mainsnak"].get("datavalue", {}).get("type") == "wikibase-entityid"][:6]
                   for k, p in PROPS.items()}
            fechas = sorted(c["mainsnak"]["datavalue"]["value"]["time"][1:11] for c in cl.get("P577", []) + cl.get("P580", [])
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
        salida.append({"id": it.get("id", {}).get("videoId", ""), "titulo": html.unescape(sn.get("title", "")), "canalNombre": html.unescape(sn.get("channelTitle", "")),
                       "canal": sn.get("channelId", ""), "publicado": sn.get("publishedAt", "")[:10]})
    return [s for s in salida if re.fullmatch(r"[A-Za-z0-9_-]{11}", s["id"])]


def subidas(canal: str, clave: str, paginas: int = 40) -> list[dict]:
    """Vídeos subidos por un canal oficial (lista «uploads»): 1 unidad de cuota por cada 50 vídeos, frente a 100 por
    búsqueda. Para las intros de los titulares de derechos."""
    salida, token = [], ""
    for _ in range(paginas):
        q = urllib.parse.urlencode({"part": "snippet", "playlistId": "UU" + canal[2:], "maxResults": 50,
                                    "key": clave, **({"pageToken": token} if token else {})})
        d = json.loads(obtener(f"https://www.googleapis.com/youtube/v3/playlistItems?{q}"))
        for it in d.get("items", []):
            sn = it.get("snippet", {})
            vid = sn.get("resourceId", {}).get("videoId", "")
            if re.fullmatch(r"[A-Za-z0-9_-]{11}", vid):
                salida.append({"id": vid, "titulo": html.unescape(sn.get("title", "")), "canal": canal,
                               "canalNombre": html.unescape(sn.get("channelTitle", "")),
                               "publicado": sn.get("publishedAt", "")[:10]})
        token = d.get("nextPageToken", "")
        if not token:
            break
    return salida


_ROMANOS = {"ii": "2", "iii": "3", "iv": "4", "v": "5", "vi": "6", "vii": "7", "viii": "8", "ix": "9", "x": "10"}


def _num(texto: str) -> str:
    """Normaliza y unifica numerales romanos y arábigos («Assassin's Creed II» = «Assassin's Creed 2»)."""
    return " " + " ".join(_ROMANOS.get(w, w) for w in normal(texto).split()) + " "


def coincide(video: str, nombres: list[str]) -> bool:
    v = _num(video)
    return any(n.strip() and len(n.strip()) >= 4 and n in v for n in (_num(x) for x in nombres))


def coincide_juego(video: str, nombres: list[str]) -> bool:
    """Coincidencia estricta para próximos juegos (nombres cortos como «Squad» o «Fable»): palabra completa y,
    si el nombre tiene una sola palabra, al inicio del título del vídeo (evita «Suicide Squad» -> «Squad»)."""
    v = normal(video)
    for n in (normal(x) for x in nombres):
        if not n or len(n) < 4:
            continue
        m = re.search(r"(?<![a-z0-9])" + re.escape(n) + r"(?![a-z0-9])", v)
        if m and (" " in n or m.start() == 0):
            return True
    return False


def proximos_juegos(canales_juego: list[dict], verif_fn, previos: dict, aprobados: dict | None = None,
                    hablado_fn=None) -> tuple[list[dict], dict, list[dict]]:
    """Próximos videojuegos: fechas de Wikidata (CC0, uso comercial libre) con precisión de día y al menos
    4 artículos de Wikipedia (relevancia), cruzadas con las subidas de los canales latinos oficiales de videojuegos
    (playlistItems, ~4 unidades por canal). Solo se publican juegos con avance en español latino confirmado."""
    # Precisión 11 = día (cuenta regresiva), 10 = mes, 9 = año (anunciado: «2027», sin cuenta regresiva).
    # Se excluye todo juego con alguna fecha de publicación pasada (ya lanzado en otra plataforma o en acceso anticipado).
    hasta = (HOY + __import__("datetime").timedelta(days=400)).isoformat()
    sparql = f"""SELECT ?g ?en ?es ?wp ?d ?pr (GROUP_CONCAT(DISTINCT ?pl;separator="|") AS ?plats)
      (GROUP_CONCAT(DISTINCT ?dv;separator="|") AS ?devs) (COUNT(DISTINCT ?sl) AS ?n) WHERE {{
      ?g wdt:P31 wd:Q7889; p:P577 ?st. ?st psv:P577 [wikibase:timeValue ?d; wikibase:timePrecision ?pr].
      FILTER(?pr >= 9 && ?d > "{HOY.isoformat()}T00:00:00Z"^^xsd:dateTime && ?d < "{hasta}T00:00:00Z"^^xsd:dateTime)
      FILTER NOT EXISTS {{ ?g p:P577/ps:P577 ?pasada. FILTER(?pasada <= "{HOY.isoformat()}T00:00:00Z"^^xsd:dateTime) }}
      ?sl schema:about ?g. ?g rdfs:label ?en FILTER(lang(?en)="en")
      OPTIONAL {{ ?g rdfs:label ?es FILTER(lang(?es)="es") }}
      OPTIONAL {{ ?wpa schema:about ?g; schema:isPartOf <https://en.wikipedia.org/>; schema:name ?wp }}
      OPTIONAL {{ ?g wdt:P400/rdfs:label ?pl FILTER(lang(?pl)="en") }}
      OPTIONAL {{ ?g wdt:P178/rdfs:label ?dv FILTER(lang(?dv)="en") }}
    }} GROUP BY ?g ?en ?es ?wp ?d ?pr HAVING(?n >= 4) ORDER BY DESC(?pr) ?d LIMIT 300"""
    filas = json.loads(obtener("https://query.wikidata.org/sparql?" + urllib.parse.urlencode(
        {"query": sparql, "format": "json"}), 60))["results"]["bindings"]
    juegos: dict[str, dict] = {}
    for b in filas:
        qid = b["g"]["value"].rsplit("/", 1)[-1]
        if qid not in juegos:   # la fecha futura más precisa y, a igual precisión, la primera
            pr = int(b["pr"]["value"])
            juegos[qid] = {"wikidata": qid, "title": b["en"]["value"], "titleEs": b.get("es", {}).get("value", ""),
                           "releaseDate": b["d"]["value"][:{11: 10, 10: 7}.get(pr, 4)],
                           "releasePrecision": {11: "day", 10: "month"}.get(pr, "year"), "wikipediaEn": b.get("wp", {}).get("value", ""),
                           "platforms": [p for p in b.get("plats", {}).get("value", "").split("|") if p],
                           "developer": [p for p in b.get("devs", {}).get("value", "").split("|") if p]}
    from vigilante import videos_canal
    videos = []
    for canal in canales_juego:
        try:
            videos += [{**v, "canal": canal["nombre"]} for v in videos_canal(canal["id"])]
        except Exception as error:
            print(f"Canal {canal['nombre']} no disponible: {error}")
    enlaces: dict[str, list[dict]] = {}
    for v in videos:
        if not AVANCE.search(v["titulo"]) or EXCLUIR.search(v["titulo"]) or REGION_NO_LATINA.search(v["titulo"]):
            continue
        aciertos = [j for j in juegos.values() if coincide_juego(v["titulo"], [j["title"], j["titleEs"]])
                    and len(normal(j["title"])) >= 5]
        if aciertos:
            j = max(aciertos, key=lambda x: len(normal(x["title"])))
            enlaces.setdefault(j["wikidata"], []).append(v)
    verif = verif_fn(sorted({v["id"] for lst in enlaces.values() for v in lst})) if enlaces else {}
    salida, pend = [], []
    aprobados = aprobados or {}
    descartes = {"no disponible": 0, "otro idioma": 0}
    for qid, lst in enlaces.items():
        avs = []
        for v in lst:
            x = verif.get(v["id"], {})
            if not (x.get("insertable") and x.get("publico") and not x.get("bloqueado_co")):
                descartes["no disponible"] += 1
                continue
            latino = idioma_latino(v["titulo"], x.get("audio", ""), x.get("desc", ""))
            if v["id"] in aprobados:
                latino = aprobados[v["id"]].get("idioma") == "es-419" or None
            info = hablado_fn(v["id"]) if (latino is not True and hablado_fn) else None
            hablado = info["a"] if info else "?"
            decision, campos = modo_idioma(latino, info, True, v["titulo"])   # canales latinos oficiales
            if decision == "publicar":
                avs.append({"youtubeId": v["id"], "channel": v["canal"], **campos,
                            "madeForKids": x.get("infantil", False)})
            elif decision == "aplazar":
                continue
            elif decision == "escucha":
                pend.append({"videoId": v["id"], "tituloId": "juego-" + qid, "titulo": v["titulo"], "canal": v["canal"],
                             "canalTipo": "latino", "categoria": "videojuegos", "modulo": "proximos",
                             "publicado": v.get("publicado", "")[:10], "enlace": f"https://www.youtube.com/watch?v={v['id']}",
                             "idiomaHabladoASR": {"?": "sin comprobar", "": "sin pista ASR"}.get(hablado, hablado),
                             "audioMetadato": x.get("audio", "") or "sin dato", "motivo": "idioma sin confirmar"})
            else:
                descartes["otro idioma"] += 1
        if avs:
            j = juegos[qid]
            p = previos.get(qid) or (caratula(j["wikipediaEn"]) if j["wikipediaEn"] else None)
            if p:
                previos[qid] = p
                j["poster"], j["posterRightsReference"] = p
            salida.append({**{k: v for k, v in j.items() if v and k != "wikipediaEn"}, "category": "videojuegos",
                           "trailers": avs})
    print(f"Próximos videojuegos (Wikidata): {len(juegos)} · con vídeos de canales latinos: {len(enlaces)} · "
          f"con avance latino: {len(salida)} · pendientes de escucha: {len(pend)} · descartes: {descartes}")
    return salida, previos, pend


def categoria_proximo(fila: dict) -> str:
    if fila.get("releaseKind") == "game":
        return "videojuegos"
    texto = normal(" ".join(str(fila.get(k, "")) for k in ("genre", "channel", "synopsis")))
    return "anime" if "anime" in texto or "crunchyroll" in texto else "cine"


def main() -> int:
    clave = os.environ.get("YT_API_KEY", "").strip()
    semilla = leer_json(FUENTES / "legendario.json", {"colecciones": []})
    _canales = leer_json(FUENTES / "canales.json", {"canales": []})["canales"]
    # Solo los canales latinos con verificación oficial («alta») publican solos; los «revision» van siempre a escucha.
    latinos = {c["id"]: c["nombre"] for c in _canales if c.get("confianza") == "alta"}
    revision = {c["id"]: c["nombre"] for c in _canales if c.get("confianza") != "alta"}
    originales = {c["id"]: c["nombre"] for c in semilla.get("canales_originales", []) + semilla.get("canales_intros", [])}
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
        for orden, (nombre, anio, *extra) in enumerate(col["titulos"]):
            titulos.append({"id": f"{col['id']}-{slug(nombre)}-{anio}", "col": col, "orden": orden,
                            "titulo": nombre, "anio": anio, "extra": extra[0] if extra else "",
                            "bid": f"{col['id']}-{slug(nombre)}-{anio}" + ("#x" if extra else "")
                            # 12-dic: intros de prioridad máxima del propietario -> una búsqueda completa más.
                            + ("#p1" if nombre in semilla.get("prioridad_intros", []) else "")
                            # 12-dic: nuevas consultas de las sagas prioritarias -> una búsqueda completa más por título.
                            + ("#t2" if col.get("prioridad") and col["categoria"] == "videojuegos" else "")})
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
    # Reasigna los pendientes heredados con la regla vigente (numerales romanos = arábigos, nombre más largo).
    por_id = {x["id"]: x for x in titulos}
    for p in candidatos.values():
        t0 = por_id.get(p.get("tituloId", ""))
        if t0:
            saga = [x for x in titulos if x["col"] is t0["col"]]
            aciertos = [x for x in saga if coincide(p["titulo"], [x["titulo"], fichas.get(x["id"], {}).get("tituloEs", "")])]
            if aciertos:
                pub = int((p.get("publicado") or "0")[:4] or 0)
                p["tituloId"] = max(aciertos, key=lambda x: (len(_num(x["titulo"])), -abs(x["anio"] - pub)))["id"]
    hechas = 0
    sin_fuente_total: list[dict] = []

    def nombres_de(x: dict) -> list[str]:
        """Nombre original, nombre en español de Wikidata y, en las intros, el nombre usado en Latinoamérica."""
        return [x["titulo"], fichas.get(x["id"], {}).get("tituloEs", "")] + \
               ([x["extra"]] if x["col"]["categoria"] == "intros" and x.get("extra") else [])
    if clave:
        # Colecciones prioritarias del propietario primero (Rainbow Six, Watch Dogs, GRAW, God of War, anime).
        # 12-dic: las intros van primero (antes quedaban detrás de 150 títulos y nunca se buscaban).
        for t in sorted(titulos, key=lambda x: (x["titulo"] not in semilla.get("prioridad_intros", []), x["col"]["categoria"] != "intros", not x["col"].get("prioridad"),
                                                busquedas.get(x["bid"], ""))):
            ultima = busquedas.get(t["bid"], "")
            if hechas >= MAX_BUSQUEDAS:
                break
            # `rebuscarDesde` (fuentes/legendario.json): {categoria: fecha ISO}. Repite una vez las búsquedas anteriores
            # a esa fecha, por ejemplo tras corregir el identificador de un canal oficial.
            forzar = ultima and ultima < semilla.get("rebuscarDesde", {}).get(t["col"]["categoria"], "")
            if ultima and not forzar and (HOY - __import__("datetime").date.fromisoformat(ultima)).days < DIAS_REBUSQUEDA:
                continue
            f = fichas.get(t["id"], {})
            # Cine y anime: la consulta prioriza la versión doblada latina (los avances originales en inglés se descartan).
            intro = t["col"]["categoria"] == "intros"
            consultas = [f"{f.get('tituloEs') or t['titulo']} tráiler" + (" doblado latino" if t["col"]["categoria"] in ("cine", "anime") else "")]
            if t["col"]["categoria"] in ("cine", "anime"):   # audio original con subtítulos oficiales (2.ª y 3.ª prioridad)
                consultas.append(f"{f.get('tituloEs') or t['titulo']} tráiler subtitulado")
            if t["col"].get("prioridad") and t["col"]["categoria"] == "videojuegos":
                # Sagas prioritarias del propietario: todos los avances oficiales (lanzamiento, cinemático, teaser).
                consultas += [f"{t['titulo']} official trailer", f"{t['titulo']} launch trailer"]
            if t.get("extra") and not intro:   # p. ej. introducción cinematográfica (GRAW 2006, God of War)
                consultas.append(f"{t['titulo']} {t['extra']}")
            if intro:   # apertura latinoamericana primero; después la original
                consultas = [f"{t.get('extra') or f.get('tituloEs') or t['titulo']} intro apertura original",
                             f"{t['titulo']} opening intro original"]
                if t["titulo"] in semilla.get("prioridad_intros", []):   # 12-dic: todas sus aperturas elegibles
                    consultas += [f"{t['titulo']} opening credits", f"{t.get('extra') or t['titulo']} entrada latino"]
            try:
                resultados = [r for q in consultas for r in buscar(q, clave)]
            except Exception as error:
                print(f"Búsqueda no disponible ({error}); se detiene por esta ejecución.")
                break
            hechas += len(consultas)
            busquedas[t["bid"]] = HOY.isoformat()
            sin_fuente = {}
            for r in resultados:
                if intro and r["id"] not in bloqueados and INTRO.search(r["titulo"]) and not INTRO_EXCLUIR.search(r["titulo"]) \
                        and not EXCLUIR.search(r["titulo"]) and r["canal"] not in latinos and r["canal"] not in originales \
                        and r["canal"] not in revision and coincide(r["titulo"], nombres_de(t)) and len(sin_fuente) < 3:
                    # Documenta la apertura hallada fuera de canales oficiales: nunca se publica.
                    sin_fuente[r["id"]] = {"videoId": r["id"], "tituloId": t["id"], "titulo": r["titulo"],
                                           "canal": r.get("canalNombre", ""), "canalId": r["canal"], "canalTipo": "sin-verificar",
                                           "publicado": r["publicado"], "enlace": f"https://www.youtube.com/watch?v={r['id']}",
                                           "motivo": "fuente no oficial o sin verificar: no se publica; requiere canal "
                                                     "oficial del titular o licencia"}
                if r["id"] in bloqueados or (r["canal"] not in latinos and r["canal"] not in originales
                                             and r["canal"] not in revision):
                    continue
                if intro:
                    if not INTRO.search(r["titulo"]) or INTRO_EXCLUIR.search(r["titulo"]):
                        continue
                elif not AVANCE.search(r["titulo"]) and not re.search(r"\b(intro|cinem[aá]tic[oa]|cinematic|opening)\b",
                                                                      r["titulo"], re.I):
                    continue
                if EXCLUIR.search(r["titulo"]) or REGION_NO_LATINA.search(r["titulo"]):
                    continue
                # Se asigna al título de la saga con el nombre más largo contenido en el vídeo; con nombres iguales
                # (God of War 2005/2018, Resident Evil 4 2005/2023) gana el año más cercano a la publicación.
                saga = [x for x in titulos if x["col"] is t["col"]]
                aciertos = [x for x in saga if coincide(r["titulo"], nombres_de(x))]
                otras = [x for x in titulos if x["col"] is not t["col"] and len(normal(x["titulo"])) >= 8
                         and coincide(r["titulo"], [x["titulo"]])]
                if not aciertos or otras:
                    continue   # p. ej. un avance de Rainbow Six nunca se asigna a Ghost Recon Advanced Warfighter
                pub = int(r["publicado"][:4] or 0)
                mejor = max(aciertos, key=lambda x: (len(_num(x["titulo"])), -abs(x["anio"] - pub)))
                candidatos[r["id"]] = {"videoId": r["id"], "tituloId": mejor["id"], "titulo": r["titulo"],
                                       "canal": latinos.get(r["canal"]) or revision.get(r["canal"]) or originales.get(r["canal"]),
                                       "canalTipo": "latino" if r["canal"] in latinos else
                                                    ("revision" if r["canal"] in revision else "original"),
                                       "publicado": r["publicado"],
                                       "enlace": f"https://www.youtube.com/watch?v={r['id']}", **({"intro": True} if intro else {})}
            sin_fuente_total.extend(v for k, v in sin_fuente.items() if k not in candidatos)

    # 2b. Intros en los canales oficiales de los titulares (listas de subidas, casi sin cuota).
    if clave:
        intros_t = [x for x in titulos if x["col"]["categoria"] == "intros"]
        for canal in semilla.get("canales_intros", []):
            try:
                videos = subidas(canal["id"], clave)
            except Exception as error:
                print(f"Subidas de {canal['nombre']} no disponibles ({error})")
                continue
            halladas = 0
            for r in videos:
                # La letra en pantalla de una apertura subida por el titular es contenido original (Warner Bros. Rewind).
                t = re.sub(r"\b(with lyrics|con letra)\b", "", r["titulo"], flags=re.I)
                if r["id"] in bloqueados or r["id"] in candidatos or not INTRO.search(t) \
                        or INTRO_EXCLUIR.search(t) or EXCLUIR.search(t):
                    continue
                aciertos = [x for x in intros_t if coincide(t, nombres_de(x))]
                if aciertos:
                    mejor = max(aciertos, key=lambda x: len(_num(x["titulo"])))
                    # Franquicias con varias series (Tortugas Ninja, Transformers, He-Man, Voltron...): sin el año ni
                    # «clásica/original» en el título no se sabe si es la serie clásica; va a escucha del propietario.
                    dudosa = canal.get("variasSeries") and not re.search(
                        rf"\b({mejor['anio']}|19[6-8]\d|classic|cl[aá]sic[oa]|original|'8\d)\b", t, re.I)
                    # Versión moderna de la franquicia (TMNT 2012, Dragon Ball Super, Rise of the TMNT): fuera, sin escucha.
                    if canal.get("variasSeries") and not re.search(rf"\b({mejor['anio']}|remaster\w*|restaurad[oa]|restored)\b", t, re.I) and (any(int(a) >= mejor["anio"] + 10 for a in re.findall(r"\b(?:19|20)\d\d\b", t))
                                                      or re.search(r"\b(rise of|super|kai|daima|reboot|new series|nueva serie)\b", t, re.I)
                                                      and not re.search(r"\b(super ?friends|supermagnetr)", t, re.I)):
                        continue
                    candidatos[r["id"]] = {"videoId": r["id"], "tituloId": mejor["id"], "titulo": r["titulo"],
                                           "canal": canal["nombre"], "canalTipo": "revision" if dudosa or canal.get("revision") else "original",
                                           "publicado": r["publicado"],
                                           "enlace": f"https://www.youtube.com/watch?v={r['id']}", "intro": True}
                    halladas += 1
            print(f"Intros · {canal['nombre']}: {len(videos)} subidas leídas, {halladas} aperturas candidatas")

    # 12-dic (propietario): Developer no es la versión oficial; las aperturas halladas en canales no oficiales se
    # publican marcadas «no-oficial» y solo la app Developer las muestra (Comercial, LITE y PREMIUM, las ignora).
    previas_sf = []
    if PAGES_URL:
        try:
            previas_sf = json.loads(obtener(f"{PAGES_URL}/intros-sin-fuente.json")).get("intros", [])
        except Exception:
            previas_sf = []
    _vistos_sf = {x["videoId"] for x in sin_fuente_total}
    sf_todas = sin_fuente_total + [x for x in previas_sf if x["videoId"] not in _vistos_sf]
    sf_dev = [x for x in sf_todas if x["videoId"] not in bloqueados and x["videoId"] not in candidatos
              and x["videoId"] not in aprobados and INTRO.search(x["titulo"]) and not INTRO_EXCLUIR.search(x["titulo"])
              and not EXCLUIR.search(x["titulo"])]
    # Aperturas localizadas por el propietario: primeras de su serie (siguen pasando las comprobaciones de abajo).
    _prop = [x for x in semilla.get("intros_propietario", []) if x["videoId"] not in bloqueados]
    sf_dev = _prop + [x for x in sf_dev if x["videoId"] not in {p["videoId"] for p in _prop}
                      and x["videoId"] not in semilla.get("descartes_dev", [])]
    # 3. Verificación de disponibilidad e idioma (videos.list, 1 unidad por cada 50).
    ids = sorted(((set(candidatos) | set(aprobados) | {a["youtubeId"] for v in avances_previos.values() for a in v})
                 - bloqueados) | {x["videoId"] for x in sf_dev})
    verif = verificar_videos(ids) if (ids and clave) else {}
    if ids and not verif:
        # Sin verificación no se puede publicar nada con garantías: el flujo conserva la última colección firmada.
        raise RuntimeError("Vídeos sin verificar (falta YT_API_KEY o la API no respondió)")
    avances: dict[str, list[dict]] = {}
    pendientes = []

    def publicar(tid: str, vid: str, canal: str, idioma: str, subtitulos: dict | None = None):
        """Todos los avances oficiales elegibles de cada título; orden: doblaje, subtítulos es-419, subtítulos es."""
        if not any(a["youtubeId"] == vid for a in avances.get(tid, [])):
            fila = {"youtubeId": vid, "channel": canal, "audio": idioma,
                    "madeForKids": verif.get(vid, {}).get("infantil", False)}
            if idioma == "original" and subtitulos:
                fila.update(subtitles=subtitulos["subtitles"], subtitleTrack=subtitulos["subtitleTrack"])
                if subtitulos.get("subtitlesBurned"):
                    fila["subtitlesBurned"] = True
            avances.setdefault(tid, []).append(fila)
            avances[tid].sort(key=lambda a: (a["audio"].startswith("no-oficial"), a["audio"] == "original-intro", a["audio"] not in ("es-419", "sin-dialogo"),
                                             a.get("subtitles") == "es"))

    def reproducible_insertado(vid: str) -> bool:
        """Página pública de inserción de YouTube: «OK» si el reproductor insertado admite el vídeo (sin cuota)."""
        try:
            req = urllib.request.Request(f"https://www.youtube.com/embed/{vid}", headers={
                "User-Agent": "Mozilla/5.0", "Accept-Language": "es-419", "Referer": "https://duatvision.app/"})
            pagina = urllib.request.urlopen(req, timeout=20).read().decode("utf-8", "replace")
            m = re.search(r'previewPlayabilityStatus\\":\{\\"status\\":\\"([A-Z_]+)', pagina)
            return bool(m and m.group(1) == "OK")
        except Exception:
            return False

    def disponible(vid: str) -> bool:
        v = verif.get(vid, {})
        return bool(v.get("insertable") and v.get("publico") and not v.get("bloqueado_co"))

    for vid, a in aprobados.items():
        if not disponible(vid):
            v = verif.get(vid, {})
            print(f"Aprobado no disponible {vid}: insertable={v.get('insertable')} público={v.get('publico')} "
                  f"bloqueado_CO={v.get('bloqueado_co')}")
        if disponible(vid) and a.get("idioma") in ("es-419", "sin-dialogo", "original-intro") and not a["tituloId"].startswith("juego-"):
            publicar(a["tituloId"], vid, a.get("canal", ""), a["idioma"])
    # Un vídeo heredado en varios títulos de la misma saga queda solo en el más específico (nombre más largo:
    # «Rainbow Six Siege X» frente a «Rainbow Six Siege»), aunque no se haya vuelto a buscar en esta ejecución.
    largo = {x["id"]: len(normal(x["titulo"])) for x in titulos}
    dueno: dict[str, str] = {}
    for tid, lista in avances_previos.items():
        for a in lista:
            otro = dueno.get(a["youtubeId"])
            if otro is None or largo.get(tid, 0) > largo.get(otro, 0):
                dueno[a["youtubeId"]] = tid
    for tid, lista in avances_previos.items():
        for a in lista:
            if dueno.get(a["youtubeId"], tid) != tid or a.get("audio", "").startswith("no-oficial"):   # se recalculan
                continue
            # Si la búsqueda de esta ejecución asigna el vídeo a otro título más específico (p. ej. «Siege X»
            # frente a «Siege»), la asignación heredada se retira: cada avance pertenece a un único título.
            if candidatos.get(a["youtubeId"], {}).get("tituloId", tid) != tid:
                continue
            if disponible(a["youtubeId"]) and a["youtubeId"] not in bloqueados:
                publicar(tid, a["youtubeId"], a["channel"], a["audio"], a if a.get("subtitleTrack") else None)
    asr = previo.get("_asr", {})
    pistas_cache = previo.get("_pistas", {})
    asr_estado = {"llamadas": 0, "activo": bool(clave)}

    def idioma_hablado(vid: str) -> dict | None:
        """captions.list (50 u.): idioma ASR y subtítulos oficiales del editor. Los ASR extranjeros de la caché
        anterior se consultan de nuevo para reevaluar los avances descartados (nueva política de subtítulos)."""
        if vid in pistas_cache:
            return pistas_cache[vid]
        if asr.get(vid, "x").lower().startswith("es"):
            return {"a": asr[vid], "s": []}
        if not asr_estado["activo"] or asr_estado["llamadas"] >= MAX_ASR:
            return None
        asr_estado["llamadas"] += 1
        try:
            pistas_cache[vid] = pistas_youtube(vid, clave)
        except Exception as error:
            print(f"captions.list no disponible ({error}); se desactiva en esta ejecución.")
            asr_estado["activo"] = False
            return None
        return pistas_cache[vid]

    for vid, c in candidatos.items():
        if vid in aprobados or not disponible(vid) or REGION_NO_LATINA.search(c["titulo"]) or EXCLUIR.search(c["titulo"]):
            continue
        v = verif[vid]
        if c.get("intro"):
            # Aperturas: música y presentación originales. Un canal latino oficial publica la versión latina; el resto
            # va a escucha (idioma, versión emitida en Latinoamérica o instrumental) y a confirmación de procedencia.
            # 12-dic (excepción del propietario, solo intros): 1 latino, 2 original con subtítulos oficiales,
            # 3 instrumental, 4 original en su idioma sin subtítulos. Prevalece el contenido original; nunca se quita.
            if c["canalTipo"] == "revision":
                pendientes.append({**c, "audioMetadato": v.get("audio", "") or "sin dato",
                                   "motivo": "intro: confirmar canal del titular o que es la serie clásica"})
            elif idioma_latino(c["titulo"], v.get("audio", ""), v.get("desc", "")) is True:
                publicar(c["tituloId"], vid, c["canal"], "es-419")
            else:
                publicar(c["tituloId"], vid, c["canal"], "original-intro")
            continue
        latino = idioma_latino(c["titulo"], v.get("audio", ""), v.get("desc", ""))
        info = idioma_hablado(vid) if latino is not True else None
        hablado = info["a"] if info else "?"
        # Canales latinos y canales originales de la editora son oficiales; los de «revision» van a escucha.
        decision, campos = modo_idioma(latino, info, c["canalTipo"] != "revision", c["titulo"])
        if decision in ("descartar", "aplazar"):
            continue  # otro idioma hablado y sin subtítulos oficiales en español (o sin cuota en esta ejecución)
        if campos.get("audio") == "original":
            if decision == "publicar":
                publicar(c["tituloId"], vid, c["canal"], "original", campos)
            else:
                pendientes.append({**c, "audioMetadato": v.get("audio", "") or "sin dato", "subtitulosOficiales": info["s"],
                                   "motivo": "canal sin verificación oficial: confirmar procedencia (subtítulos oficiales)"})
            continue
        if c["canalTipo"] == "revision":
            # Canal latino sin verificación oficial: nunca se publica solo; si no hay otro idioma, a escucha humana.
            pendientes.append({**c, "audioMetadato": v.get("audio", "") or "sin dato",
                               "idiomaHabladoASR": {"?": "sin comprobar", "": "sin pista ASR"}.get(hablado, hablado),
                               "motivo": "canal latino sin verificación oficial: confirmar procedencia e idioma"})
        elif c["canalTipo"] == "latino" and (latino is True or hablado.lower().startswith("es")):
            # Canal latino oficial + español hablado detectado por YouTube.
            publicar(c["tituloId"], vid, c["canal"], "es-419")
        elif latino is None and (v.get("audio", "") in ("", "zxx", "es") or c["canalTipo"] == "latino"):
            c = {**c, "idiomaHabladoASR": {"?": "sin comprobar", "": "sin pista ASR (posible sin diálogo)"}.get(hablado, hablado)}
            # Sin idioma declarado o «zxx» (sin contenido lingüístico): posible avance sin diálogo -> escucha.
            pendientes.append({**c, "audioMetadato": v.get("audio", "") or "sin dato",
                               "motivo": "canal original: escuchar si es un avance sin diálogo o tiene versión latina"
                               if c["canalTipo"] == "original" else "idioma sin confirmar"})

    # Aperturas no oficiales para Developer: solo títulos sin intro oficial, como máximo 2 (primero la latina).
    por_titulo: dict[str, int] = {}
    _orden_prop = [p["videoId"] for p in semilla.get("intros_propietario", [])]
    for x in sorted(sf_dev, key=lambda x: (x["videoId"] not in _orden_prop,
                                         _orden_prop.index(x["videoId"]) if x["videoId"] in _orden_prop else 0,
                                         not re.search(r"latino|espa[nñ]ol|doblaje", x["titulo"], re.I))):
        tid = x["tituloId"]
        # Si el propietario eligió la apertura de una serie, solo se usa esa (reemplaza a las demás versiones).
        if tid in {p["tituloId"] for p in semilla.get("intros_propietario", [])} and x["videoId"] not in _orden_prop:
            continue
        if any(not a["audio"].startswith("no-oficial") for a in avances.get(tid, [])) or por_titulo.get(tid, 0) >= 2:
            continue
        # Respeta las restricciones del titular: ni la serie con su apertura oficial bloqueada en Colombia (División
        # Miami) ni vídeos que el reproductor insertado no admite (error 150, bloqueo del titular de los derechos).
        if any(a.get("tituloId") == tid and not disponible(v) for v, a in aprobados.items()):
            continue
        if x["videoId"] in semilla.get("no_insertables_co", []):
            continue
        if disponible(x["videoId"]) and reproducible_insertado(x["videoId"]):
            latina = bool(re.search(r"latino|espa[nñ]ol|doblaje", x["titulo"], re.I))
            publicar(tid, x["videoId"], f"No oficial · {x.get('canal', '')}".strip(" ·"),
                     "no-oficial-es419" if latina else "no-oficial")
            por_titulo[tid] = por_titulo.get(tid, 0) + 1
    print(f"Intros no oficiales (solo Developer): {sum(por_titulo.values())} en {len(por_titulo)} series")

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
                "id": t["id"], "title": t["titulo"],
                "titleEs": (t["extra"] if col["categoria"] == "intros" and t.get("extra") else f.get("tituloEs", "")),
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
    canales_juego = [c for c in leer_json(FUENTES / "canales.json", {"canales": []})["canales"]
                     if c.get("tipo") == "videojuegos" and c.get("confianza") == "alta"]
    carat_prox = previo.get("_caratulasProx", {})
    try:
        juegos, carat_prox, pend_juegos = (proximos_juegos(canales_juego, verificar_videos, carat_prox, aprobados,
                                                           idioma_hablado) if clave else ([], carat_prox, []))
        pendientes += pend_juegos
    except Exception as error:   # se conserva la última lista válida, sin los ya lanzados
        print(f"Próximos videojuegos no disponibles ({error}); se conserva la lista anterior.")
        juegos = [j for j in previo.get("upcomingGames", []) if j.get("releaseDate", "") > HOY.isoformat()]
    # Sin duplicados entre módulos: un juego ya presente en catalogo.json (por avance o por título) no se repite.
    ids_cat = {r.get("youtubeId") for r in catalogo.get("trailers", []) if r.get("youtubeId")}
    titulos_cat = {normal(r.get("title", "")) for r in catalogo.get("trailers", []) if r.get("releaseKind") == "game"}
    juegos = [j for j in juegos if normal(j["title"]) not in titulos_cat and normal(j.get("titleEs", "")) not in titulos_cat
              and not any(a["youtubeId"] in ids_cat for a in j.get("trailers", []))]
    import datetime as dt
    ahora = dt.datetime.now(dt.timezone.utc)
    manifiesto = {"version": 3, "revision": int(ahora.strftime("%Y%m%d%H%M")), "region": "CO",
                  "generated": ahora.strftime("%Y-%m-%dT%H:%M:%SZ"),
                  "categories": ["cine", "videojuegos", "anime", "intros"],
                  "upcoming": [{"filmId": f, "category": c} for f, c in proximos],
                  "upcomingGames": juegos, "_caratulasProx": carat_prox,
                  "legendary": colecciones,
                  "_fichas": fichas, "_busquedas": busquedas, "_avances": avances, "_asr": asr,
                  "_pistas": pistas_cache}
    datos = json.dumps(manifiesto, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
    SALIDA.mkdir(parents=True, exist_ok=True)
    (SALIDA / "legendario.json").write_bytes(datos)
    (SALIDA / "legendario.json.sig").write_text(firmar(datos), encoding="ascii")
    (SALIDA / "legendario-pendientes.json").write_text(json.dumps(
        {"generated": manifiesto["generated"], "pendientes": pendientes}, ensure_ascii=False, indent=1), encoding="utf-8")
    # Intros halladas solo en canales no oficiales: se documentan (nunca se publican) y se acumulan entre ejecuciones.
    vistos = {x["videoId"] for x in sin_fuente_total}
    (SALIDA / "intros-sin-fuente.json").write_text(json.dumps(
        {"generated": manifiesto["generated"], "nota": "Aperturas encontradas fuera de canales oficiales. No se publican: "
         "requieren canal oficial del titular o licencia.", "intros": sin_fuente_total +
         [x for x in previas_sf if x["videoId"] not in vistos]}, ensure_ascii=False, indent=1), encoding="utf-8")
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
