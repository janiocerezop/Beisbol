# -*- coding: utf-8 -*-
"""
BARRIDO DE CALIBRACION DE mlb2.py

Ejecuta los ejecutores "Beisbol N.py" que tengan marcador real en
marcadores_reales.tsv, califica TODO lo que el motor publica y desglosa el
resultado por celdas (etiquetas de la ficha).

MUESTRA UNICA: las 43 fichas con marcador se tratan como un solo conjunto.
  La separacion CAL/VAL se retiro por decision del operador. Queda el aviso
  que la motivo, porque el riesgo no desaparece con la columna: una celda
  medida sobre las mismas fichas que eligieron su umbral no demuestra nada,
  y asi fue como cayeron PROY_ALIN_SD_TECHO y la celda Alta del CPA.

Uso:
    python3 barrido.py              # resumen por mercado + celdas
    python3 barrido.py --fichas     # ademas, el detalle ficha a ficha
"""
import os
import re
import subprocess
import sys
from collections import Counter

BASE = os.path.dirname(os.path.abspath(__file__))
MARCADORES = os.path.join(BASE, "marcadores_reales.tsv")

# Sin separacion: todas las fichas cuentan en la misma columna.
VALIDACION = set()


def cargar_marcadores():
    """{n: (visitante, local, carreras_vis, carreras_loc)}"""
    reales = {}
    with open(MARCADORES, encoding="utf-8") as fh:
        for linea in fh:
            campos = linea.rstrip("\n").split("\t")
            if len(campos) < 5 or not campos[0].startswith("Beisbol "):
                continue
            num = campos[0].split()[1]
            if not num.isdigit():
                continue
            vis, loc = campos[3].split("-")
            reales[int(num)] = (campos[1], campos[2], int(vis), int(loc))
    return reales


def correr(n):
    ruta = os.path.join(BASE, "Beisbol %d.py" % n)
    if not os.path.exists(ruta):
        return None
    r = subprocess.run([sys.executable, ruta], capture_output=True, text=True)
    return r.stdout


def _linea(bloque, clave):
    m = re.search(r"^%s\s*:\s*(.+)$" % clave, bloque, re.M)
    return m.group(1).strip() if m else ""


def calificar_total(lado, linea, total):
    if total == linea:
        return "PUSH"
    return "OK" if (total > linea) == (lado == "Over") else "FALLA"


def calificar_equipo(pick, propias, rival):
    """Over/Under N de equipo, HA +N o Gana."""
    m = re.match(r"(Over|Under)\s+([\d.]+)", pick)
    if m:
        linea = float(m.group(2))
        if propias == linea:
            return "PUSH"
        return "OK" if (propias > linea) == (m.group(1) == "Over") else "FALLA"
    m = re.match(r"HA\s*([+-][\d.]+)", pick)
    if m:
        margen = propias + float(m.group(1)) - rival
        return "PUSH" if margen == 0 else ("OK" if margen > 0 else "FALLA")
    if pick.startswith("Gana"):
        return "OK" if propias > rival else "FALLA"
    return None


def etiquetas(salida, bloque, pick_carreras):
    """Celdas por las que se desglosa el canal Carreras."""
    tags = set()
    m = re.match(r"(Over|Under)", pick_carreras)
    if m:
        tags.add("dir:" + m.group(1))
    if "[O]" in pick_carreras:
        tags.add("[O] oscilacion")
    if "pivot" in pick_carreras:
        tags.add("pivot")
    for clave, pref in (("Alineacion", "alin"), ("Primera mitad", "1H"),
                        ("Alarma", "alarma")):
        val = _linea(bloque, clave)
        if val:
            tags.add("%s:%s" % (pref, val.split()[0]))
    m = re.search(r"Direccion Totales\s*:\s*(\w+)", salida)
    if m:
        tags.add("dirTot:" + m.group(1))
    m = re.search(r"Desv\. Estandar \(A\)\s*:\s*([\d.]+)", salida)
    if m:
        sd = float(m.group(1))
        tags.add("sdA<4.0" if sd < 4.0 else
                 ("sdA 4.0-4.5" if sd < 4.5 else "sdA>=4.5"))
    return tags


def evaluar(n, reales):
    salida = correr(n)
    if not salida or "[7] CONCLUSIONES" not in salida:
        return None
    bloque = salida.split("[7] CONCLUSIONES")[1]
    vis, loc, r_vis, r_loc = reales[n]
    total = r_vis + r_loc

    m = re.search(r"Equipo\s*:\s*(.+?)\s*\|\s*(.+)", bloque)
    nombre_loc, nombre_vis = m.group(1).strip(), m.group(2).strip()

    picks = []          # (mercado, pick, resultado)
    tags = set()

    # "Carreras" ya no vive en [7]: se imprime en [6], bajo RUN/Modelo, y es
    # diagnostico. El renglon apostable de totales es "Total pick".
    car = _linea(salida, "Carreras")
    m = re.match(r"(Over|Under)\s+([\d.]+)", car)
    if m:
        picks.append(("Carreras", "%s %s" % (m.group(1), m.group(2)),
                      calificar_total(m.group(1), float(m.group(2)), total)))
        tags = etiquetas(salida, bloque, car)

    tp = _linea(bloque, "Total pick")
    m = re.match(r"(Over|Under)\s+([\d.]+)", tp)
    if m:
        picks.append(("Total pick", "%s %s" % (m.group(1), m.group(2)),
                      calificar_total(m.group(1), float(m.group(2)), total)))

    sec = _linea(bloque, "Security Under")
    m = re.match(r"Under\s+([\d.]+)", sec)
    if m:
        picks.append(("Security", "Under " + m.group(1),
                      calificar_total("Under", float(m.group(1)), total)))

    res = re.search(r"Resultado\s*:\s*(.+?)\s*\|\s*(.+)", bloque)
    if res:
        for texto, nombre, propias, rival in (
                (res.group(1), nombre_loc, r_loc, r_vis),
                (res.group(2), nombre_vis, r_vis, r_loc)):
            r = calificar_equipo(texto.strip(), propias, rival)
            if r:
                picks.append(("Resultado " + nombre, texto.strip()[:14], r))

    return dict(n=n, vis=vis, loc=loc, marc="%d-%d" % (r_vis, r_loc),
                total=total, picks=picks, tags=tags, silencio=car
                if not tags else "")


def tasa(fichas, mercado, tag=None):
    ok = fallo = push = 0
    for f in fichas:
        if tag is not None and tag not in f["tags"]:
            continue
        for mer, _, r in f["picks"]:
            if not mer.startswith(mercado):
                continue
            ok += r == "OK"
            fallo += r == "FALLA"
            push += r == "PUSH"
    if ok + fallo == 0:
        return "-", 0
    return "%d/%d %.0f%%" % (ok, ok + fallo, 100.0 * ok / (ok + fallo)), push


def main():
    reales = cargar_marcadores()
    fichas = [f for f in (evaluar(n, reales) for n in sorted(reales))
              if f is not None]
    cal = [f for f in fichas if f["n"] not in VALIDACION]
    val = [f for f in fichas if f["n"] in VALIDACION]

    if "--fichas" in sys.argv:
        for f in fichas:
            print("--- Beisbol %-3d  %s @ %s  %s (tot %d)"
                  % (f["n"], f["vis"], f["loc"], f["marc"], f["total"]))
            if f["silencio"]:
                print("      Carreras: %s" % f["silencio"][:70])
            for mer, pick, r in f["picks"]:
                print("      %-26s %-14s %s" % (mer, pick, r))
        print()

    print("BARRIDO mlb2.py  ·  %d fichas con marcador" % len(fichas))
    print("=" * 78)
    print("%-14s%-16s" % ("mercado", "acierto"))
    for mercado in ("Total pick", "Carreras", "Security", "Resultado"):
        marca, pushes = tasa(fichas, mercado)
        print("%-14s%-16s%s"
              % (mercado, marca, "push %d" % pushes if pushes else ""))

    for mercado in ("Total pick", "Carreras"):
        publica = sum(1 for f in fichas
                      for mer, _, _ in f["picks"] if mer == mercado)
        print("%s: publica %d de %d fichas (%d silenciadas)"
              % (mercado, publica, len(fichas), len(fichas) - publica))

    print("\nCELDAS DEL CANAL CARRERAS")
    print("-" * 78)
    print("%-22s%-16s%s" % ("celda", "acierto", "n"))
    print("%-22s%-16s" % ("BASE", tasa(fichas, "Carreras")[0]))
    for tag in sorted({t for f in fichas for t in f["tags"]}):
        marca = tasa(fichas, "Carreras", tag)[0]
        n = sum(1 for f in fichas if tag in f["tags"])
        aviso = "  <- celda pequena" if n < 8 else ""
        print("%-22s%-16s%d%s" % (tag, marca, n, aviso))


if __name__ == "__main__":
    main()
