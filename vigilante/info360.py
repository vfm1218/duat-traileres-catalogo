"""DUAT INFO 360: publica `info360.json` firmado con los próximos eventos (deportes y estrenos de cine).

Lee `fuentes/info360.json` y `salida/catalogo.json` (generado antes por el vigilante). Sin credenciales.
Los pósteres deportivos los compone la app (tipográficos); para cine se usa la miniatura del avance oficial.
"""
import json, sys, time, urllib.request
from datetime import datetime, timezone, timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from vigilante import firmar  # noqa: E402

RAIZ = Path(__file__).resolve().parent.parent
SALIDA = RAIZ / "salida"
COL = timezone(timedelta(hours=-5))


def leer(url):
    req = urllib.request.Request(url, headers={"User-Agent": "duat-info360/1"})
    with urllib.request.urlopen(req, timeout=20) as r:
        return json.loads(r.read(2_000_000))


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
            candidatos.append((comp["peso"], {
                "id": f"dep-{ev['idEvent']}", "kind": "deporte", "competition": comp["nombre"],
                "home": casa, "away": fuera,
                "title": f"{casa} vs {fuera}" if casa and fuera else (ev.get("strEvent") or "").strip(),
                "venue": ev.get("strVenue") or "", "startsAt": int(inicio.timestamp() * 1000),
                "allDay": False, "channel": " · ".join(canales) or "Canal por confirmar", "channels": canales,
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
