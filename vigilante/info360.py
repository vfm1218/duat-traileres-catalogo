"""DUAT INFO 360: publica `info360.json` firmado con los próximos eventos (deportes y estrenos de cine).

Lee `fuentes/info360.json` y `salida/catalogo.json` (generado antes por el vigilante). Sin credenciales.
Los pósteres deportivos los compone la app (tipográficos); para cine se usa la miniatura del avance oficial.
"""
import json, re, sys, time, urllib.request
from datetime import datetime, timezone, timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from vigilante import firmar, normal, videos_canal  # noqa: E402

RAIZ = Path(__file__).resolve().parent.parent
SALIDA = RAIZ / "salida"
COL = timezone(timedelta(hours=-5))


def leer(url):
    req = urllib.request.Request(url, headers={"User-Agent": "duat-info360/1"})
    with urllib.request.urlopen(req, timeout=20) as r:
        return json.loads(r.read(2_000_000))




# 13-dic · Promocionales deportivos: solo de los canales oficiales de YouTube de las cadenas (fuentes/info360.json,
# "cadenas"). Se descartan ruedas de prensa, resúmenes, goles, partidos, programas y vídeos verticales (Shorts).
EXCLUIR = ("rueda de prensa", "reaccion", "resumen", "goles", " gol ", "en vivo", "highlights", "capitulo", "entrevista",
           "juego al aire", "programa", "shorts", "partido completo", "minuto a minuto", " post ", "declaraciones")
SENALES = (" vs ", "se juegan", "promo", "no te lo pierdas", "no se lo pierda", "en exclusiva", "por win", "por espn")
VACIAS = {"independiente", "atletico", "deportivo", "club", "fc", "cd", "sd", "cf", "union", "real", "de", "la", "el"}


def clave_equipo(nombre):
    palabras = [p for p in normal(nombre).split() if p not in VACIAS]
    return next((p for p in palabras if len(p) >= 4), palabras[0] if palabras else "")


def horizontal_insertable(vid):
    """Vídeo horizontal (no Short) que el titular deja reproducir insertado: oEmbed + estado del reproductor insertado.
    Error 150 en Skyworth con 6X5R9RuYyoE (Win Sports): oEmbed respondía, pero el reproductor insertado era UNPLAYABLE."""
    try:
        o = leer(f"https://www.youtube.com/oembed?url=https://www.youtube.com/watch?v={vid}&format=json")
        if int(o.get("width", 0)) <= int(o.get("height", 1)):
            return False
        req = urllib.request.Request(f"https://www.youtube.com/embed/{vid}", headers={
            "User-Agent": "Mozilla/5.0", "Accept-Language": "es-419", "Referer": "https://duatvision.app/"})
        pagina = urllib.request.urlopen(req, timeout=20).read().decode("utf-8", "replace")
        m = re.search(r'previewPlayabilityStatus\\":\{\\"status\\":\\"([A-Z_]+)', pagina)
        return bool(m and m.group(1) == "OK")
    except Exception:
        return False  # 401/404: no se permite insertar


def promocional(ev, cadenas, cache):
    a, b = clave_equipo(ev.get("home", "")), clave_equipo(ev.get("away", ""))
    if not a or not b:
        return None
    for cadena in cadenas:
        if ev["competition"] not in cadena["competiciones"]:
            continue
        if cadena["youtube"] not in cache:
            try:
                cache[cadena["youtube"]] = videos_canal(cadena["youtube"])
            except Exception:
                cache[cadena["youtube"]] = []
        for v in cache[cadena["youtube"]]:
            t = f" {normal(v['titulo'])} "
            cita = any(c in v["titulo"] for c in "\"“”«»")  # frases de jugadores o directivos, no promocionales
            if a in t and b in t and not cita and any(s in t for s in SENALES) and not any(x in t for x in EXCLUIR) \
                    and horizontal_insertable(v["id"]):
                return v["id"], cadena["nombre"]
    return None
def main():
    conf = json.loads((RAIZ / "fuentes" / "info360.json").read_text(encoding="utf-8"))
    ahora = datetime.now(timezone.utc)
    limite = ahora + timedelta(days=conf["horizonte_dias"])
    eventos = []
    confirmados = conf.get("canales_confirmados", {})
    candidatos = []
    for comp in conf["competiciones"]:
        url = (f"https://www.thesportsdb.com/api/v1/json/123/eventsnext.php?id={comp['equipo']}" if "equipo" in comp
               else f"https://www.thesportsdb.com/api/v1/json/123/eventsnextleague.php?id={comp['liga']}")
        try:
            time.sleep(6)  # la clave pública de prueba limita las consultas por minuto (2,5 s no bastó)
            try:
                datos = leer(url)
            except Exception:
                time.sleep(45)
                datos = leer(url)
        except Exception as e:  # una competición caída no bloquea las demás
            print(f"INFO 360 · {comp['nombre']}: sin datos ({e.__class__.__name__})")
            continue
        n = 0
        for ev in datos.get("events") or []:
            ts = ev.get("strTimestamp")
            if not ts or ev.get("strStatus") not in (None, "", "NS"):
                continue
            inicio = datetime.fromisoformat(ts.replace("Z", "")).replace(tzinfo=timezone.utc)
            if not (ahora - timedelta(hours=2) < inicio < limite):
                continue
            casa, fuera = ev.get("strHomeTeam") or "", ev.get("strAwayTeam") or ""
            conf_ev = confirmados.get(str(ev["idEvent"]), {})
            canales = conf_ev.get("canales") or ([conf_ev["canal"]] if conf_ev.get("canal") else [])
            titular = conf.get("titulares_co", {}).get(comp["nombre"])
            canal = " · ".join(canales) or (f"{titular} · señal por confirmar" if titular else "Canal por confirmar")
            ronda = ev.get("intRound") or ""
            resumen = " · ".join(x for x in (f"Jornada {ronda}" if str(ronda).isdigit() and int(ronda) > 0 else "", ev.get("strVenue") or "") if x)
            candidatos.append((comp["peso"], {
                "id": f"dep-{ev['idEvent']}", "kind": "deporte", "competition": comp["nombre"],
                "home": casa, "away": fuera,
                "title": f"{casa} vs {fuera}" if casa and fuera else (ev.get("strEvent") or "").strip(),
                "venue": ev.get("strVenue") or "", "startsAt": int(inicio.timestamp() * 1000),
                "allDay": False, "channel": canal, "channels": canales, "synopsis": resumen,
                # Escudos de TheSportsDB (comunitarios, sin licencia del titular): la app solo los muestra en Developer.
                "homeBadge": ev.get("strHomeTeamBadge") or "", "awayBadge": ev.get("strAwayTeamBadge") or "",
                "badgesLicensed": False,
            }))
            n += 1
            break
        print(f"INFO 360 · {comp['nombre']}: {n} eventos")
    # Selección editorial: lo más próximo, ponderado por relevancia (un día equivale a un punto de peso).
    candidatos.sort(key=lambda c: (c[1]["startsAt"] - ahora.timestamp() * 1000) / 86_400_000 - c[0])
    vistos = set()
    for _, ev in candidatos:
        if ev["id"] not in vistos and len(vistos) < conf["max_deportes"]:
            vistos.add(ev["id"]); eventos.append(ev)
    cache = {}
    for ev in eventos:
        p = promocional(ev, conf.get("cadenas", []), cache)
        if p:
            ev["youtubeId"], ev["promo"] = p
            print(f"INFO 360 · promocional oficial {p[1]}: {ev['title']} -> {p[0]}")
    cat = json.loads((SALIDA / "catalogo.json").read_text(encoding="utf-8"))
    cine = []
    for t in cat.get("trailers", []):
        if t.get("status") != "scheduled" or (t.get("releaseKind") or "theatrical") != "theatrical" or not t.get("youtubeId"):
            continue
        try:
            dia = datetime.fromisoformat(t["release"]).replace(tzinfo=COL)
        except Exception:
            continue
        if ahora - timedelta(days=1) < dia < limite and all(c["id"] != f"cine-{t['filmId']}" for c in cine):
            cine.append({
                "id": f"cine-{t['filmId']}", "kind": "cine", "competition": t.get("genre", "").split(",")[0].strip() or "Cine",
                "title": t["title"], "startsAt": int(dia.timestamp() * 1000), "allDay": True,
                "channel": conf["cine"]["canal"], "youtubeId": t["youtubeId"], "synopsis": (t.get("synopsis") or "")[:220],
            })
    cine.sort(key=lambda e: e["startsAt"])
    eventos += cine[: conf["cine"]["max"]]
    eventos.sort(key=lambda e: e["startsAt"])
    print(f"INFO 360 · cine: {min(len(cine), conf['cine']['max'])} estrenos · total {len(eventos)}")
    salida = {"version": 1, "revision": int(time.strftime("%Y%m%d%H%M", time.gmtime())),
              "generated": ahora.strftime("%Y-%m-%dT%H:%M:%SZ"), "events": eventos}
    datos = json.dumps(salida, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
    (SALIDA / "info360.json").write_bytes(datos)
    (SALIDA / "info360.json.sig").write_text(firmar(datos), encoding="ascii")


if __name__ == "__main__":
    main()
