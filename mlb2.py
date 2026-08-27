# -*- coding: utf-8 -*-
import io
import math
import re
import sys
"""
mlb.py — Modelo asimétrico dedicado a béisbol (MLB).

Eje: VISITANTE / LOCAL (no usa favorito/underdog).

Casos:
  A → Visitante HA +1.5
  B → Visitante HA +1.5
  C → LOCAL HA +1.5 + UNDER 10.5   (no-A, no-B, y Dirección de Totales = Under)
  Sin caso → DIAGNÓSTICO + SISTEMA DE PROXIMIDADES:
             muestra, por cada caso, qué triggers faltaron y cuánto,
             y señala cuál caso quedó más cerca de cumplirse.
"""


# ============================================================
# [1] CARGA DE DATOS DEL PARTIDO  (editar aquí antes de correr)
# ============================================================
def cargar_datos_partido():
    equipo_visitante = "Texas Rangers"
    equipo_local     = "Tampa Bay Rays"

    mercado = {
        # --- Cuota moneyline VISITANTE ---
        "visitante_open":      2.188,
        "visitante_current":   2.238,
        "visitante_all_cash":  52,      # %  (ALL CASH visitante)
        "visitante_ratio":     1.10,    #    (CASH RATIO visitante)
        # --- Cuota moneyline LOCAL ---
        "local_open":          1.775,
        "local_current":       1.743,
        "local_all_cash":      48,      # %  (ALL CASH local)
        "local_ratio":         0.91,    #    (CASH RATIO local)
    }

    # Línea principal de TOTALES (over / under)
    totales = {
        "open_over":   1.84,
        "curr_over":   1.91,
        "open_under":  1.97,
        "curr_under":  1.90,
    }

    return equipo_visitante, equipo_local, mercado, totales


# ============================================================
# [2] CÁLCULOS DERIVADOS
# ============================================================
def variacion_pct(open_, current):
    """Variación porcentual de una cuota: (current - open) / open * 100."""
    if open_ == 0:
        return 0.0
    return round((current - open_) / open_ * 100, 2)


def direccion_totales(totales):
    """
    Requiere variación >= 3% en ambas cuotas de totales:
      OVER  -> cuota Over baja >= 3% (var <= -3%) Y cuota Under sube >= 3% (var >= +3%)
      UNDER -> cuota Under baja >= 3% (var <= -3%) Y cuota Over sube >= 3% (var >= +3%)
    Cualquier otro caso -> 'Indefinida'.
    """
    var_over  = variacion_pct(totales["open_over"],  totales["curr_over"])
    var_under = variacion_pct(totales["open_under"], totales["curr_under"])

    if var_over <= -3.0 and var_under >= 3.0:
        return "Over"
    if var_under <= -3.0 and var_over >= 3.0:
        return "Under"
    return "Indefinida"


def puntos_racha(racha, n=5):
    """
    Puntos de forma sobre los últimos n partidos.
    G/W = 3, E/D = 1 (empate, prácticamente inexistente en MLB), P/L = 0.
    Se lee de izquierda a derecha (izquierda = más reciente).
    Neutro (mid de 0..3n) si no hay datos.

    ESCALADO POR PARTIDOS PRESENTES. El resultado vive en la escala 0..3n y se
    compara contra un pivote fijo (1.5*n en calcular_tilt), así que una racha
    corta NO puede sumarse a secas: con 3 partidos el máximo alcanzable es 9 y
    el pivote sigue en 7.5, o sea que un equipo con 3 victorias de 3 saldría casi
    neutro. Se promedia por partido PRESENTE y se lleva a la escala de n, que es
    la regla general del modelo (ver _media_validos) aplicada aquí.
    """
    if not racha:
        return 1.5 * n
    sub = [r for r in racha[:n] if r not in (None, "")]
    if not sub:
        return 1.5 * n
    pts = sum(3 if str(r).upper() in ("W", "G")
              else 1 if str(r).upper() in ("D", "E")
              else 0
              for r in sub)
    return float(pts) / len(sub) * n


def calcular_tilt(racha, cf_cc, n=5):
    """
    TILT paralelo al de central.py, adaptado a MLB con los últimos n partidos:
        tilt = ((pts - pivote) * 1.5) + ((cf - cc) * 0.5)
    pivote = 1.5 * n  (punto medio de la escala 0..3n; para n=5 → 7.5).
    cf/cc = carreras a favor / en contra (tupla), análogo a gf/gc en fútbol.
    """
    pts = puntos_racha(racha, n)
    cf, cc = cf_cc if cf_cc else (0, 0)
    pivote = 1.5 * n
    return round(((pts - pivote) * 1.5) + ((cf - cc) * 0.5), 2)


def suma_cf_cc(resultados, n=5):
    """
    Suma (carreras a favor, en contra) sobre los primeros n partidos.

    ESCALADO POR PARTIDOS PRESENTES, por lo mismo que puntos_racha: la suma se
    resta contra sí misma dentro del TILT y entra multiplicada por un peso fijo,
    así que sumar 3 partidos y sumar 5 no son la misma unidad. Se descartan las
    filas (0,0) —relleno de la extracción, el mismo criterio que usa
    promedios_carreras sobre esta misma lista— y se lleva el total a la escala de
    n. Con la lista completa el resultado es idéntico al de antes.
    """
    sub = [(a, b) for (a, b) in (resultados or [])[:n] if not (a == 0 and b == 0)]
    if not sub:
        return 0, 0
    k = float(n) / len(sub)
    cf = sum(c for c, _ in sub) * k
    cc = sum(c for _, c in sub) * k
    return cf, cc


def promedios_carreras(resultados, n=5):
    """
    Promedio de carreras por partido a partir de la lista de resultados
    (tuplas (a favor, en contra)) de los últimos n partidos.
    Devuelve (a_favor/partido, en_contra/partido, total/partido).
    """
    sub = [(a, b) for (a, b) in (resultados or [])[:n] if not (a == 0 and b == 0)]
    if not sub:
        return 0.0, 0.0, 0.0
    m = len(sub)
    cf = sum(a for a, _ in sub)
    cc = sum(b for _, b in sub)
    return round(cf / m, 2), round(cc / m, 2), round((cf + cc) / m, 2)


def abrev_equipo(nombre):
    """
    Devuelve solo el NOMBRE del equipo MLB (el apodo, sin la ciudad),
    reconociendo las ciudades de dos palabras.
      'Houston Astros'      -> 'Astros'
      'Los Angeles Dodgers' -> 'Dodgers'
      'Boston Red Sox'      -> 'Red Sox'
      'Athletics'           -> 'Athletics'
    """
    ciudades_2p = ("Los Angeles", "New York", "San Diego", "San Francisco",
                   "Tampa Bay", "Kansas City", "St. Louis", "St Louis")
    n = str(nombre).strip()
    for c in ciudades_2p:
        if n.startswith(c):
            resto = n[len(c):].strip()
            return resto if resto else n
    palabras = n.split()
    if len(palabras) <= 1:
        return n
    return " ".join(palabras[1:])


def _media(valores):
    return sum(valores) / len(valores) if valores else 0.0


def _media_validos(valores):
    """
    REGLA GENERAL DEL MODELO para cualquier promedio sobre datos de entrada:
    un dato ausente NO participa del promedio. Se descartan los None y los ceros
    de relleno, y se divide entre lo que realmente hay. Si no hay nada, 0.0.

    Motivo: la extracción rellena lo que no ve con 0.0 / 0 / ("R", 0, 0.0, 0), y
    promediar incluyendo esos ceros hunde el resultado — un OPS de 0.635 donde el
    real es 0.714, o una EFE combinada partida a la mitad si falta un abridor.
    """
    v = [x for x in valores if x is not None and x != 0]
    return sum(v) / len(v) if v else 0.0


def varianza(valores):
    """Varianza poblacional de una lista de valores."""
    if not valores:
        return 0.0
    m = _media(valores)
    return round(sum((x - m) ** 2 for x in valores) / len(valores), 2)


def varianza_carreras(resultados):
    """
    A partir de los resultados (lista de tuplas (a_favor, en_contra)) de los
    últimos partidos, calcula la varianza de las CARRERAS TOTALES por partido
    (a favor + en contra). Devuelve (varianza, desviacion_estandar).
    Mide la volatilidad del entorno de anotación del equipo.
    """
    if not resultados:
        return 0.0, 0.0
    totales = [cf + cc for (cf, cc) in resultados if not (cf == 0 and cc == 0)]
    if not totales:
        return 0.0, 0.0
    var = varianza(totales)
    return var, round(var ** 0.5, 2)


def varianza_abridores(lanzadores):
    """
    VARIANZA SEGUN ABRIDOR (VSA) — la segunda varianza del informe, y NO la
    misma que varianza_carreras().

    QUE LA DIFERENCIA. Las dos miden volatilidad de carreras totales, pero sobre
    universos distintos:
      · varianza_carreras()  -> resultados_visitante / resultados_local: los
        ultimos partidos del EQUIPO, lanzara quien lanzara. Su sigma se publica
        como "Desv. Estandar (P)" y alimenta lineas, guardas y RUN.
      · varianza_abridores() -> las 'ultimas9' del ABRIDOR de hoy: solo los
        partidos que el abrio. Su sigma se publica como "Desv. Estandar (A)".
    Un equipo estable puede tener un abridor volatil y al reves; esa brecha es
    justo lo que la cifra nueva expone.

    De donde salen los datos: mismas filas y mismas columnas que el CPA/CPFA de
    rango9() — columna 6 (carreras a favor) y columna 7 (en contra) de cada
    fila de 'ultimas9'. Aqui se SUMAN por salida para tener el total del partido,
    igual que varianza_carreras() suma (cf + cc).

    NO comparte el minimo de rango9(): esta funcion es descriptiva y se publica
    sola, asi que basta con VSA_MIN salidas por lado. Filas de seis columnas (sin
    marcador) se ignoran, y un lado sin muestra suficiente queda en None sin
    tumbar al otro.

    Devuelve un dict con var/dsv por lado, el combinado (media de las dos sigmas,
    igual criterio que dsv_prom), la n de cada lado y un motivo cuando falta.
    """
    lanzadores = lanzadores or {}
    out = {"var_vis": None, "dsv_vis": None, "var_loc": None, "dsv_loc": None,
           "dsv_prom": None, "n_vis": 0, "n_loc": 0, "motivo": None}
    faltas = []
    for lado in ("visitante", "local"):
        sufijo = "vis" if lado == "visitante" else "loc"
        totales = []
        for f in ((lanzadores.get(lado) or {}).get("ultimas9") or []):
            if not f or len(f) < 8:
                continue
            try:
                totales.append(float(f[6]) + float(f[7]))
            except (TypeError, ValueError):
                continue
        out["n_" + sufijo] = len(totales)
        if len(totales) < VSA_MIN:
            faltas.append("{} con {} salida{} (min {})".format(
                lado, len(totales), "" if len(totales) == 1 else "s", VSA_MIN))
            continue
        v = varianza(totales)
        out["var_" + sufijo] = v
        out["dsv_" + sufijo] = round(v ** 0.5, 2)
    sigmas = [x for x in (out["dsv_vis"], out["dsv_loc"]) if x is not None]
    if len(sigmas) == 2:
        out["dsv_prom"] = round(sum(sigmas) / 2.0, 2)
    if faltas:
        out["motivo"] = "; ".join(faltas)
    return out


# ============================================================
# [3] VERIFICADORES CON PROXIMIDAD
# Cada check devuelve: nombre, ok, falta (texto), gap (magnitud a corregir)
# ============================================================
def _fmt(x):
    return "{:.2f}".format(x)


def _ge(nombre, v, thr, uni=""):          # v >= thr
    ok = v >= thr
    gap = 0.0 if ok else thr - v
    falta = "" if ok else "subir {}{} ({} → {}{})".format(_fmt(gap), uni, _fmt(v), _fmt(thr), uni)
    return {"nombre": nombre, "ok": ok, "gap": abs(gap), "falta": falta}


def _le(nombre, v, thr, uni=""):          # v <= thr
    ok = v <= thr
    gap = 0.0 if ok else v - thr
    falta = "" if ok else "bajar {}{} ({} → {}{})".format(_fmt(gap), uni, _fmt(v), _fmt(thr), uni)
    return {"nombre": nombre, "ok": ok, "gap": abs(gap), "falta": falta}


def _gt(nombre, v, thr, uni=""):          # v > thr
    ok = v > thr
    gap = 0.0 if ok else thr - v
    falta = "" if ok else "subir {}{} para superar {}{} (actual {}{})".format(
        _fmt(gap), uni, _fmt(thr), uni, _fmt(v), uni)
    return {"nombre": nombre, "ok": ok, "gap": abs(gap), "falta": falta}


def _lt(nombre, v, thr, uni=""):          # v < thr
    ok = v < thr
    gap = 0.0 if ok else v - thr
    falta = "" if ok else "bajar {}{} por debajo de {}{} (actual {}{})".format(
        _fmt(gap), uni, _fmt(thr), uni, _fmt(v), uni)
    return {"nombre": nombre, "ok": ok, "gap": abs(gap), "falta": falta}


def _rng(nombre, v, lo, hi, uni=""):      # lo <= v <= hi
    ok = lo <= v <= hi
    if ok:
        gap, falta = 0.0, ""
    elif v < lo:
        gap = lo - v
        falta = "subir {}{} ({} → rango {}–{}{})".format(_fmt(gap), uni, _fmt(v), _fmt(lo), _fmt(hi), uni)
    else:
        gap = v - hi
        falta = "bajar {}{} ({} → rango {}–{}{})".format(_fmt(gap), uni, _fmt(v), _fmt(lo), _fmt(hi), uni)
    return {"nombre": nombre, "ok": ok, "gap": abs(gap), "falta": falta}


def _ne(nombre, v, prohibido, uni=""):    # v != prohibido
    ok = v != prohibido
    falta = "" if ok else "no puede ser {}{}".format(_fmt(prohibido), uni)
    # gap simbólico: 1.0 cuando falla (condición binaria)
    return {"nombre": nombre, "ok": ok, "gap": 0.0 if ok else 1.0, "falta": falta}


def _eqtxt(nombre, valor, esperado):      # valor == esperado (texto)
    ok = valor == esperado
    falta = "" if ok else "debe ser '{}' (actual '{}')".format(esperado, valor)
    return {"nombre": nombre, "ok": ok, "gap": 0.0 if ok else 1.0, "falta": falta}


# ============================================================
# [3b] SEÑAL DE TOTALES (independiente de los casos A/B/C)
# ============================================================
def normaliza_cuotas(mercado):
    """
    DOS FORMATOS DE FICHA PARA LA MISMA CUOTA DE EQUIPO, y el motor acepta los dos.

      · FORMATO ANTIGUO — 'visitante_open' / 'visitante_current' (y sus local_*):
        la cuota de MONEY LINE, con apertura y actual. Es lo que traen todos los
        ejecutores hasta M3.
      · FORMATO NUEVO — 'visitante_spread_open' / 'visitante_spread_current' (y
        sus local_*): la cuota de SPREAD, con apertura y actual. Desde M3.

    Los dos NO conviven: cada ficha trae uno. Esta funcion deja el mercado con las
    claves del formato antiguo SIEMPRE presentes, para que las ~15 lecturas de
    'X_current' y 'X_open' repartidas por el modulo no tengan que saber de que
    formato vino la ficha. Se llama al entrar en evaluar() y en render(), y muta
    el dict en el sitio; con el formato antiguo no toca nada.

    LA VARIACION DE CUOTA SE CONSERVA. El formato nuevo trae su propia apertura
    ('spread_open'), asi que (current - open) / open se calcula igual que
    siempre y NINGUN consumidor pierde su insumo: el caso B sigue pudiendo
    exigir 'var cuota != 0', el caso A su >= -6% del rival, y 'under_trig' su
    var_vis > -4.5. La unica red que queda es el open = current de mas abajo,
    para una ficha que trajese actual sin apertura; ahi la variacion saldria
    0.00%, que se lee como "no consta movimiento" y deja al caso B sin activar.
    LO QUE SI CAMBIA DE NATURALEZA, y conviene tenerlo presente: en el formato
    nuevo la cuota que alimenta a 'X_current' es la de SPREAD, no la de money
    line. Los consumidores que la leen —smart_cash, el nivel HA/ML, el bloque de
    desercion, la conversion del dog— se calibraron sobre money line. No es un
    defecto de esta funcion, es lo unico que la ficha trae, pero comparar cifras
    de una ficha nueva contra las de los ejecutores antiguos no es comparar lo
    mismo.
    """
    if not mercado:
        return mercado
    for lado in ("visitante", "local"):
        _cur = mercado.get("{}_current".format(lado))
        if _cur is None:
            _sp = mercado.get("{}_spread_current".format(lado))
            if _sp is not None:
                mercado["{}_current".format(lado)] = _sp
        if mercado.get("{}_open".format(lado)) is None:
            _spo = mercado.get("{}_spread_open".format(lado))
            if _spo is not None:
                mercado["{}_open".format(lado)] = _spo
            else:
                # Red de ultimo recurso: actual sin apertura -> variacion 0.00%.
                mercado["{}_open".format(lado)] = mercado.get("{}_current".format(lado))
    return mercado


def senal_totales(mercado, totales, var_vis):
    """
    Triggers de la señal de totales. Devuelve (over_trig, under_trig).

    OVER se activa si:
        ALL CASH VISITANTE < 60%  Y  PUBLIC OVER > 60
    UNDER se activa si:
        CASH RATIO VISITANTE < 1.30  Y  VARIACIÓN CUOTA VISITANTE > -4.5%

    CASH DE TOTALES RETIRADO. 'cash_over_visitante' y 'cash_under_visitante'
    salieron de los datos de entrada y con ellos sus dos condiciones:
        over_trig   ... and (cash_over_vis < 55)
        under_trig  (cash_under_vis > 51 or cash_under_vis < 50) and ...
    NO se sustituyen por un valor neutro. La condicion de UNDER era
    '> 51 o < 50', que un 0.0 ausente cumplia SIEMPRE: el campo vacio venia
    disparando media senal de Under en las 31 fichas que lo traian a cero.
    Quitarla es mas honesto que dejar un default que finge ser una medicion.
    EFECTO: over_trig se AFLOJA (le falta una condicion de un AND) y under_trig
    tambien. Los dos disparan ahora al menos tan a menudo como antes.
    """
    all_cash_vis   = mercado.get("visitante_all_cash", 0)
    ratio_vis      = mercado.get("visitante_ratio", 0)
    public_over    = totales.get("public_over", 0)

    over_trig = (all_cash_vis < 60) and (public_over > 60)
    under_trig = (ratio_vis < 1.30) and (var_vis > -4.5)
    return over_trig, under_trig


def linea_totales(conjunto, dsv_local, dsv_visitante, signo):
    """
    Línea de totales calculada:
        base  = línea CONJUNTA + signo * promedio(σ_local, σ_visitante)
        línea = la línea .5 más cercana a base (formato X.5 típico de MLB).
    signo = +1 para UNDER (suma), -1 para OVER (resta).
    """
    base = conjunto + signo * (dsv_local + dsv_visitante) / 2.0
    return int(base) + 0.5


# ============================================================
# [3c] CAPA DE CONFIRMACIÓN FUNDAMENTAL (alineaciones + abridores)
# ------------------------------------------------------------
# Umbrales POR DEFECTO (editables):
#   EFE combinada  > 4.50  -> sesgo OVER   ; < 3.75 -> sesgo UNDER
#   Límite pitches mín < 70 -> OVER (bullpen temprano)
#                  ambos >= 90 -> UNDER (abridores profundos)
#   Platoon: un lineup con >= 6 bateadores con ventaja -> OVER
#   OPS medio global > .750 -> OVER ; < .690 -> UNDER
#   Equipo (puntos graduados según diferencia; signo hacia el mejor equipo):
#     EFE abridor: dif >= 1.5 -> +2 ; dif > 0.5 -> +1 ; si no -> 0
#     HR alineación: dif >= 20 -> +2 ; dif >= 10 -> +1 ; si no -> 0
#     BR alineación: dif >= 20 -> +2 ; dif >= 10 -> +1 ; si no -> 0
#     OPS equipo dif >= .020 -> +1 ; platoon dif >= 2 -> +1
# Convención de score: TOTALES + = Over, - = Under ; EQUIPO + = visitante, - = local
# ============================================================
UMB_EFE_OVER, UMB_EFE_UNDER = 4.50, 3.75
UMB_PITCHES_CORTO, UMB_PITCHES_PROFUNDO = 70, 90
UMB_PLATOON_LINEUP = 6
UMB_OPS_OVER, UMB_OPS_UNDER = 0.750, 0.690
UMB_HR_PROM_OVER, UMB_HR_PROM_UNDER = 90, 70   # HR promedio (suma ambos /2)
UMB_EFE_2, UMB_EFE_1 = 1.5, 0.5      # dif EFE para +2 y +1
UMB_HR_2, UMB_HR_1 = 20, 10          # dif HR para +2 y +1
UMB_BR_2, UMB_BR_1 = 20, 10          # dif BR para +2 y +1
UMB_OPS_DIF, UMB_PLATOON_DIF = 0.020, 2
# Dispersión de la curva de EFE del abridor (oscilador ZCode). La EFE entra al
# modelo como escalar exacto, pero 3.99 sobre una serie que va de 0.60 a 6.10 no
# es la misma estimación que 4.03 sobre una que va de 2.45 a 4.20. La dispersión
# NO suma puntos: eleva el margen que hay que superar para conceder ventaja.
UMB_DISP_PESO = 0.5    # cuánto de la σ media se suma a los umbrales de dif EFE
DISP_RANGO_A_SIGMA = 4.0   # σ ≈ rango / 4 (regla del rango para ~normal)
# --- REGISTRO DE LAS ULTIMAS 9 SALIDAS ---
# Sustituye al oscilador de ZCode como fuente de la curva de EFE. La ficha trae
# las 9 filas crudas de la pestaña "Partidos" de Sofascore y aqui se deriva todo.
REG_N = 9              # salidas del registro
# ESCALA. La σ que consume el modelo (UMB_DISP_PESO, umb_efe_1/2) se calibro
# sobre el ancho de la curva ACUMULADA del oscilador, no sobre salidas sueltas.
# Son dos escalas distintas y la relacion entre ellas no es libre: la dispersion
# de una media de n muestras es la individual dividida por raiz de n. Con 9
# salidas, raiz(9) = 3.0 exacto. Dividir por este factor devuelve la σ por salida
# a la escala en que estan calibrados los umbrales, sin tocarlos.
REG_SIGMA_ESCALA = 3.0
REG_SIGMA_TOPE = 2.50  # tope de la σ, YA ESCALADA
# El tope existe porque la σ por salida no esta acotada en entradas: a un
# relevista que encaja 4 carreras en 1.2 entradas le sale una EFE de salida de
# 21.6, y con 11 entradas de muestra total esa sola salida domina la varianza —
# σ cruda 8.02 en el registro de Lynch, 2.67 ya escalada. Sin tope, eso entra en
# disp_media y eleva los umbrales de diferencia de EFE hasta hacerlos
# inalcanzables, que es el mismo problema que tenian los picos de abril del rango
# global. El valor 2.50 queda por encima de la σ mas alta observada con el metodo
# anterior (2.27), asi que corta lo patologico sin tocar una lectura corriente.
# --- OSCILACIÓN DE EFE (metrica propia sobre la curva del oscilador) ---
# Veredicto por abridor: Baja / Neutra / Alta. NO es una nota ni una calificación
# del lanzador: dice si la curva sostiene el escalar EFE o lo desmiente.
# Se vota con los TRES momentos que se leen del oscilador:
#     1) efe_rango_reciente  — la banda operativa (ANCLA)
#     2) efe_hace_5          — la curva 5 aperturas atrás
#     3) efe_hace_10         — la curva 10 aperturas atrás
# Cada momento CONFIRMA, CONTRADICE o queda NEUTRO frente a la EFE. Con >= 2
# confirmaciones la oscilación es BAJA; con >= 2 contradicciones, ALTA.
# ANCLAJE: la banda reciente tiene que estar SIEMPRE dentro de esa mayoría. Los
# dos puntos de deriva son fotos de un instante y pueden coincidir por azar; la
# banda es el sitio donde el abridor vive. Sin ancla, el veredicto es Neutro.
OSC_BORDE_CONFIRMA   = 0.60   # posición en la banda (0 centro, 1 borde) para confirmar
OSC_BORDE_CONTRADICE = 0.85   # a partir de aquí —o fuera de la banda— contradice
OSC_DERIVA_CONFIRMA   = 0.25  # carreras de distancia al punto para confirmar
OSC_DERIVA_CONTRADICE = 0.50  # a partir de aquí, contradice
# --- SESGO de la EFE: hacia dónde apunta la curva ---
# El veredicto dice si la EFE se sostiene; el sesgo dice hacia qué lado falla.
# Se estima una EFE REPRESENTATIVA entre dos fuerzas opuestas:
#   · reversión al centro de la banda operativa (dónde vive el abridor)
#   · momento de la deriva (a dónde se está moviendo ahora)
# El peso del momento es el crédito que se le da a la lectura actual: más alto
# cuando la deriva es COHERENTE (las dos ventanas apuntan al mismo lado), porque
# entonces puede ser un cambio real de nivel y no una racha.
CEFE_MOM_COHERENTE = 0.35
CEFE_MOM_SUELTA    = 0.15
CEFE_SESGO_MIN     = 0.25   # carreras por debajo de las cuales la EFE es representativa
# --- Confianza sobre el RUN predicho ---
# RUN gira en torno a la EFE, así que su fiabilidad depende de lo fiable que sea
# esa EFE. La capa NO cambia la señal: la anota. Penaliza sobre 100.
PEN_FUERA_RANGO = 25.0   # EFE actual fuera de su propia curva: el dato es imposible
PEN_VOLATIL     = 10.0   # por abridor, sobre la EFE incierta que inyecta a efe_ef
DISP_SATURA     = 1.5    # σ a partir de la cual la curva ya no informa de nada
INCERT_SATURA   = 1.0    # carreras de aportación incierta que saturan el castigo
PEN_RELEVO      = 15.0   # proporcional a la cuota de entradas que cubre el bullpen.
                         # A la mitad de su peso original: efe_ef YA pondera
                         # abridor y relevo, así que penalizar aquí otra vez por
                         # el mismo reparto castigaba al modelo por algo que
                         # resuelve bien, y dominaba el resto de términos.
PEN_OSC_ALTA    = 10.0   # la curva del abridor DESMIENTE su EFE
PEN_OSC_NEUTRA  = 3.0    # la curva ni sostiene ni desmiente
PEN_HUECO       = 5.0    # por cada dato de entrada ausente
PEN_MUESTRA     = 8.0    # EFE construida sobre pocas entradas de temporada
UMB_IP_MUESTRA  = 60.0   # entradas por debajo de las cuales la EFE es frágil
PEN_LESION      = 12.0   # abridor con parte de lesión
# Baja <= 65 (fijado por criterio). Alta se sube a 85 para que la banda Media
# conserve una amplitud comparable a la anterior; si Alta se dejara en 75, Media
# quedaría reducida a 66-74 y casi todo saldría Alta.
CONF_ALTA, CONF_MEDIA = 80, 60
# --- FUERZA de la señal (segunda mitad de la confianza) ---
# La calidad mide los INSUMOS; la fuerza mide la SEÑAL. Parte del índice
# homologado del lado predicho (50 = equilibrio) y lo corrige con la evidencia
# que el índice no recoge: casos concurrentes, veredicto de los fundamentales y
# si la señal necesitó que le movieran la línea o el lado.
FZA_CASO_EXTRA   = 6.0    # por cada caso concurrente además del primero
FZA_CASO_TOPE    = 18.0   # tope de la bonificación por concurrencia
FZA_CONFIRMA     = 8.0    # fundamentales a favor del lado predicho
FZA_CONTRADICE   = -15.0  # fundamentales en contra
FZA_TRANSFORMADA = -10.0  # la señal pasó por degrade o por pivote
# --- ACUERDO RUN/MODELO ↔ CARRERAS (PIC) ---
# El PIC es la única lectura de carreras del informe que NO comparte insumos con
# el RUN: sale del IAB de los dos abridores y no toca mercado, forma reciente ni
# dirección de totales. Que dos lecturas construidas con material distinto
# coincidan es evidencia real; que choquen, una advertencia.
# Por eso pesa MÁS que la proyección externa (+6/-10), que reprocesa el mismo
# material que el modelo ya consumió, y algo MENOS que los fundamentales
# (+8/-15), que sí entran en la cadena de casos.
# Asimetría de siempre: el desacuerdo pesa más que el acuerdo. Dos métodos que
# coinciden pueden estar equivocados juntos; que discrepen prueba que uno falla.
FZA_PIC_ACUERDO    = 7.0
FZA_PIC_DESACUERDO = -13.0
# EXCEPCIÓN. En duelo asimétrico el término NO se aplica. La dirección del PIC
# promedia dos abridores muy dispares y ahí el promedio no representa el partido:
# sobre los 9 de control falló las dos veces que hubo asimetría. El informe ya
# etiqueta esa lectura como "débil"; contarla en la confianza la contradiría.
# --- PROYECCIÓN EXTERNA (bloque "proyeccion" de la ficha) ---
# La proyección de un tercero NO es evidencia sobre el partido: sus insumos son
# los mismos que el modelo ya procesa (abridor, alineación, forma reciente). Lo
# único nuevo que aporta es un SEGUNDO VEREDICTO sobre el mismo material, así que
# entra en FUERZA —anota la señal— y jamás en los scores ni como guard. Meterla
# en la cadena de casos sería contar la misma evidencia dos veces.
#
# Bandas de la brecha contra la línea del RUN. Por debajo de 0.75 no hay lectura:
# la σ de totales en MLB ronda las 4.3 carreras por partido.
PRY_BANDA_LEVE, PRY_BANDA_FUERTE = 0.75, 2.00
# Puntos, en espejo de la asimetría que ya usan los fundamentales (+8 / -15): el
# desacuerdo pesa más que el acuerdo. Se quedan por debajo de los FZA_ porque la
# proyección no es una fuente independiente.
PRY_CONFIRMA_LEVE,   PRY_CONFIRMA_FUERTE   =  3.0,   5.0
PRY_CONTRADICE_LEVE, PRY_CONTRADICE_FUERTE = -6.0, -12.0
# INDEPENDENCIA. Si la proyección casi coincide con el conjunto corto, está
# repitiendo la forma reciente que el modelo YA consumió: su confirmación es
# tautología y no puntúa. La contradicción sí cuenta entera — que un modelo
# pesado a recencia lleve la contraria PESE A compartir insumos es señal fuerte.
PRY_IND_MIN = 1.00   # |P − conjunto 5P| mínimo para que la confirmación valga
# Auditoría de captura: brecha de WHIP entre lo proyectado y lo que calcula el
# modelo por encima de la cual conviene revisar bullpen/abridor de la ficha.
# Es un AVISO, nunca una penalización.
PRY_WHIP_AVISO = 0.25
# --- Guard general de RUN ---
# El mercado de totales moviéndose con fuerza EN CONTRA del lado predicho es una
# contradicción que ningún caso de RUN ve. Exige que las DOS cuotas se muevan a la
# vez y en sentidos opuestos: una se acorta (entra dinero) y la otra se alarga.
GUARD_VAR_TOTALES = 5.0
# Además del movimiento de cuotas, el Guard Mercado exige que el staff NO sea
# extremo EN EL SENTIDO DEL LADO QUE SE QUIERE RETIRAR. Los umbrales son espejo,
# igual que en el Guard Contra: un filtro con techo solo protege al Over —un
# staff pésimo salva su Over— y dejaba al Under sin ninguna protección.
#   cancelar un Over  -> staff que no sea desastroso: EFE <= 5.0 y WHIP <= 1.30
#   cancelar un Under -> staff que no sea dominante:  EFE >= 3.70 y WHIP >= 1.18
GUARD_MERC_EFE_O, GUARD_MERC_WHIP_O = 5.0, 1.30
GUARD_MERC_EFE_U, GUARD_MERC_WHIP_U = 3.70, 1.18
# --- Guard DS ---
# Entorno de carreras errático (σ media alta) combinado con una línea corta: con
# alta volatilidad, una línea baja es donde la cola de la distribución hace más
# daño, y por eso el guard vigila los DOS lados por debajo del mismo pivote —
# el Over porque pide pocas carreras en un partido que se dispara, y el Under
# porque una sola entrada grande lo revienta.
GUARD_DS_UMBRAL = 4.0
GUARD_DS_LINEA  = 8.5
# Rama ALTERNA del Guard DS: con una volatilidad claramente mayor, la forma
# reciente de los dos equipos basta como entorno y no hacen falta los tres
# marcadores de dirección. Es espejo por lado, y cada mitad ataca el escenario
# en que la σ alta amenaza de verdad: un Over de línea baja con las curvas
# apuntando abajo, o un Under de línea baja con las curvas apuntando arriba.
GUARD_DS_UMBRAL_ALT = 5.0
# Filtro de ENTORNO BAJO para el lado que cancela Over, común a las dos ramas.
# La σ alta dice que el partido es errático, no que sea de pocas carreras. Para
# retirar un Over hace falta además que el entorno lo sostenga por sus tres
# canales: tráfico en bases, bateo y potencia. Con cualquiera de los tres alto,
# la volatilidad no basta y el Over se mantiene. El lado Under no lo lleva.
GUARD_DS_WHIP_O = 1.20   # WHIP efectiva máxima
GUARD_DS_OPS_O  = 0.72   # OPS promedio máximo
GUARD_DS_HR_O   = 90     # HR promedio máximo
# Espejo para el lado que cancela Under: ahí el riesgo es el contrario, que el
# partido se vaya alto, así que se exige entorno ALTO por los mismos tres
# canales. Los umbrales NO son los mismos números invertidos. El HR deja una
# banda neutra ancha (90 a 100) porque la potencia sola no levanta un entorno;
# el WHIP y el OPS se solapan con el lado Over a propósito: en esos dos canales
# el peso de la decisión lo lleva el HR y la línea.
GUARD_DS_WHIP_U = 1.15   # WHIP efectiva mínima
GUARD_DS_OPS_U  = 0.73   # OPS promedio mínimo
GUARD_DS_HR_U   = 100    # HR promedio mínimo
# RAMA 3 del Guard DS — solo cancela Under, y solo de LÍNEA BAJA. Independiente
# de las otras dos: no pasa por su filtro de entorno ni por su trigger de línea.
# Es la vía que permite retirar un Under corto cuando el entorno alto lo
# contradice por los cuatro canales a la vez.
GUARD_DS3_CONJ = 7.5     # línea del conjunto corto, máxima
GUARD_DS3_WHIP = 1.15    # WHIP efectiva mínima
GUARD_DS3_OPS  = 0.72    # OPS promedio mínimo
GUARD_DS3_HR   = 100     # HR promedio mínimo
GUARD_DS3_BR   = 50      # BR promedio mínimo
# --- Guard CONTRA ---
# Curva de totales por equipo sobre sus 10 partidos: cada partido se clasifica
# Over/Under contra un PUNTO MEDIO COMÚN a los dos equipos — el CONJUNTO amplio
# (10P) del enfrentamiento. La vara compartida es lo que hace que los dos
# veredictos se puedan comparar; con la media de cada equipo como umbral el
# reparto gira siempre en torno al 50% y el estadístico mide asimetría de cola,
# no lado. Un equipo cuya curva se apila por encima del punto medio arrastra
# Over; por debajo, Under. Si los dos apuntan a lados OPUESTOS la señal es
# contradictoria y no se apuesta.
# --- Caso I de RUN ---
# Diferencia mínima entre los índices homologados (que suman 100) para que el peso
# agregado de la evidencia constituya señal por sí mismo. 20 puntos = 60/40.
RUN_IDX_DIF = 20
# Confirmación fundamental que I exige además del índice: el peso agregado no basta
# por sí solo, tiene que venir acompañado de un entorno de pitcheo y de poder
# coherente con el lado. El índice suma triggers que se repiten entre casos, así
# que un solo dato fuerte puede inflarlo por varias vías; estos dos lo anclan.
RUN_I_EFE_OVER,  RUN_I_HR_OVER  = 4.00, 85
RUN_I_EFE_UNDER, RUN_I_HR_UNDER = 3.50, 80
# --- Caso K de RUN (Under) ---
# Under por CONVERGENCIA: no lo emite un dato fuerte, lo emite que TODOS los
# marcadores del entorno apunten a la vez al mismo lado —pitcheo, tráfico en
# bases, volatilidad, anotación reciente, mercado y forma—. Por eso sus umbrales
# son estrictos. La salida es la línea del conjunto corto, con el mismo redondeo
# a .5 que el resto de la cadena.
# La oscilación de EFE entra como condición NEGATIVA: basta con que la curva no
# desmienta la EFE efectiva sobre la que se sostiene todo el caso.
RUN_K_EFE   = 3.50   # EFE efectiva máxima
RUN_K_WHIP  = 1.15   # WHIP efectiva máxima
RUN_K_DSV   = 4.5    # desviación estándar (P) máxima
RUN_K_CONJ  = 8.5    # carreras promedio del conjunto corto (5P), máximo
# K (Over) — el espejo, con dos diferencias de fondo respecto al lado Under:
#   · la DS se exige BAJA en los dos lados. En Under es que no haya sorpresas;
#     en Over es que el volumen de carreras sea el normal del partido y no el
#     recuerdo de un par de goleadas sueltas.
#   · la dirección de totales no admite "Indefinida": para pagar un Over caro el
#     mercado tiene que estar empujándolo, y por eso lleva umbral de variación.
RUN_KO_EFE   = 3.60  # EFE efectiva mínima
RUN_KO_WHIP  = 1.20  # WHIP efectiva mínima
RUN_KO_HR    = 90    # HR promedio mínimo
RUN_KO_DSV   = 3.5   # desviación estándar (P) máxima
RUN_KO_CONJ  = 8.5   # carreras promedio del conjunto corto (5P), mínimo
RUN_KO_DIRVAR = 3.0  # variación mínima de la dirección de totales, en %
# --- Caso L de RUN (Under) ---
# Hermano laxo de K (Under): mismo tipo de convergencia —pitcheo, tráfico en
# bases, poder y los tres marcadores de dirección— pero con umbrales de staff más
# anchos y SIN pedir volatilidad baja ni un conjunto corto contenido. A cambio,
# la dirección de totales tiene que ser Under con fuerza: aquí no vale
# "Indefinida", el mercado tiene que estar empujando el Under.
RUN_L_EFE    = 4.50   # EFE efectiva máxima
RUN_L_WHIP   = 1.20   # WHIP efectiva máxima
RUN_L_OPS    = 0.73   # OPS promedio máximo
RUN_L_HR     = 90     # HR promedio máximo
RUN_L_DIRVAR = 5.0    # variación mínima de la dirección de totales Under, en %
RUN_L_BR     = 50     # BR promedio máximo
# --- BLOQUE DEGRADES / UPGRADES ---
# Actúa DESPUÉS de los guards, sobre una señal ya aprobada. No la anula —para eso
# están los guards— ni la cambia de lado: le mueve la línea. Un Over que sobrevive
# a la cadena pero cuyo entorno completo apunta a poca anotación sigue siendo Over,
# solo que a un número que el partido sí puede pagar.
DG_OVER_EFE   = 4.50   # EFE efectiva máxima
DG_OVER_WHIP  = 1.35   # WHIP efectiva máxima
DG_OVER_OPS   = 0.750  # OPS promedio máximo
DG_OVER_HR    = 100    # HR promedio máximo
DG_OVER_CONJ  = 9.50   # carreras promedio del conjunto corto (5P), máximo
DG_OVER_PUNTOS = 2.0   # puntos que baja la línea aprobada
# RESCATE UNDER — actúa solo donde el modelo no encontró nada: sin señal de RUN
# y sin ningún guard activo. No pertenece a la cadena de casos porque exige
# justamente la AUSENCIA de todos ellos, así que vive en este bloque y se
# resuelve el último.
RESC_EFE    = 5.0    # EFE efectiva máxima (del partido)
RESC_BR     = 40     # BR promedio máximo
RESC_EFE_EQ = 3.50   # EFE efectiva O EFE de bullpen de AL MENOS un equipo. Vale
                     # cualquiera de las dos vías: un staff completo que aguanta,
                     # o un relevo que aguanta aunque el abridor no.
RESC_HR_EQ  = 85     # HR de AL MENOS un equipo
RESC_OPS    = 0.72   # OPS promedio máximo
# --- CANAL [O] — RANGO9 bajo OSCILACIÓN DE EFE ALTA ---
# Último eslabón de la cadena de "Carreras" en render(). Publica la lectura CRUDA
# de rango9() contra la línea de la casa, y SOLO en los partidos donde la cadena
# entera acabó sin publicar nada. No compite con ningún filtro: actúa sobre lo
# que dejan fuera.
#
# POR QUÉ LA OSCILACIÓN ALTA ES LA PUERTA, y no lo contrario. rango9 se construye
# con los marcadores de las últimas 9 salidas — es decir, CON LA CURVA. Que la
# oscilación sea Alta significa, por definición de oscilacion_efe(), que la curva
# DESMIENTE la EFE de temporada. Cuando eso pasa, rango9 lee algo que el número
# de temporada esconde, y la línea de la casa está anclada a ese número. Con
# oscilación Baja la curva solo confirma la EFE: rango9 repite lo que el mercado
# ya tiene puesto, y no aporta nada.
#   OJO A LA POLARIDAD, porque es la CONTRARIA a la del resto del módulo. El IAB
#   ENCOGE con oscilación Alta (IAB_ENC_OSC_ALTA) y el Caso K EXIGE Neutra o Baja
#   (_k_osc). Ahí la volatilidad resta fiabilidad a una CALIFICACIÓN. Aquí es la
#   fuente del valor, porque lo que se explota es la discrepancia con el dato al
#   que mira la casa. Usos distintos de la misma magnitud, no contradicción.
#
# LO MEDIDO, sobre los 54 ejecutores sin pick publicado en Carreras, con rango9
# calculable y sin push contra la línea:
#       rango9 crudo, sin puerta ............... 35/54  64.8%
#       con >= 1 abridor de oscilación Alta .... 24/28  85.7%
#       sin ninguno ............................ 11/26  42.3%
# Dosis-respuesta monótona: 42.3% / 82.6% / 100.0% para 0, 1 y 2 abridores Alta.
# AUC 0.753, p = 0.00084 (100.000 permutaciones, hipótesis única). Aguanta al
# estratificar por distancia a la línea y al quitar emparejamientos repetidos.
# Una racha de >= 3 ganados NO le roba efecto (p de Fisher 0.77 al cruzarlas).
# Efecto sobre el canal publicado: 32/35 (91.4%) -> 56/63 (88.9%), +24 aciertos
# y +4 fallos, sin alterar NI UN pick preexistente.
#
# LO QUE SE PROBÓ Y NO ENTRA:
#   · vivir en evaluar() dentro de `run`: INERTE. Los filtros de la cadena de
#     render() lo interceptaban en los 14 ejecutores en que disparaba, con cero
#     cambios en la línea publicada.
#   · desactivar SA_TECHO_CARRERAS para dejarlo pasar: 32/35 -> 37/44, de 91.4%
#     a 84.1%. El techo se queda entero.
#   · filtro por IOF: AUC 0.470, plano. Por WHIP9: AUC 0.475, plano. Por racha
#     >= 3 ganados: +3.8 pts, p = 0.28, y se rompe al cambiar de columna fuente.
#     El grupo es homogéneo: no hay subconjunto bueno que aislar.
#
# ADVERTENCIA QUE NO DEBE BORRARSE. Son 28 partidos en el brazo bueno, UN solo
# periodo, y CERO réplica independiente: el p mide que no es azar DENTRO de estos
# datos, no que se repita. Además estos 100 partidos son los mismos que calibran
# los ~54 umbrales del módulo, así que el 85.7% es EN MUESTRA.
# QUÉ REVISAR: medir sobre ejecutores NUEVOS sin tocar la definición. Con ~20
# observaciones limpias se distingue 85% de 50% sin dificultad. Si no aguanta,
# poner RESC_R9_OSC_MIN = 0 lo desactiva entero sin tocar nada más — la marca
# "[O]" existe justamente para poder aislarlo en el conteo.
RESC_R9_OSC_MIN = 1     # abridores con oscilación EFE Alta exigidos (de 2)
# PIVOTE Piv. Tilt — antes "veto D". Ya no retira el Over: lo VOLTEA a Under. Con
# los dos equipos en forma y una brecha amplia entre la línea y lo que las dos
# defensas vienen permitiendo, el partido no es "sin señal": es un Under.
#   · si el Over lleva etiqueta [D], basta con los dos triggers de siempre
#   · para el resto de casos se exige además un staff que sostenga el Under
# PIVOTE Piv. Mercado — bifurcación del Guard Mercado cuando cancela un Over.
# El guard detecta que el dinero de totales se fue al Under; si además el
# pitcheo de los abridores aguanta, esa contradicción no solo retira el Over:
# señala el Under. Sin el filtro de EFE, el movimiento de cuotas por sí solo no
# basta para emitir el lado contrario.
PIV_MERC_EFE  = 4.35   # EFE máxima de CADA abridor (no del promedio: un abridor
                       # por encima del techo basta para que no haya pivote)
PIV_TILT_EFE  = 3.80   # EFE efectiva máxima (casos distintos de D)
PIV_TILT_WHIP = 1.25   # WHIP efectiva máxima (casos distintos de D)
# --- Margen de TILT sobre el rival ---
# Alternativa al TILT propio positivo: un equipo con TILT negativo aún sirve si
# supera al del rival por este margen. A lo pide más laxo que B.
UMB_TILT_DIF_A = 5
UMB_TILT_DIF_B = 8
# --- Marca de salida aprobada ---
# Acompaña a Equipo, Rival y RUN cuando la salida es una apuesta real. En un print
# donde casi todo acaba en "Sin señal", lo accionable tiene que saltar a la vista.
# ============================================================
# DESERCIÓN FANÁTICA — público esperado vs público real (ALL PUBLIC)
# ============================================================
# Mide UNA sola cosa: cuánto del ALL PUBLIC no lo explican el precio, la marca
# de la afición y la forma reciente; y, si sobra, hacia qué equipo se ha ido.
# No emite señal, no mira dinero, no decide lado. Es un dato.
#
#   logit(E_vis) = K_PUB_PRECIO·logit(p_vis)
#                + K_PUB_FPI·(ΔFPI/100)
#                + K_PUB_TILT·(ΔTILT/10)
#
# Se trabaja en log-odds y con DIFERENCIAS (A menos B) por tres motivos: el
# 50/50 de un partido simétrico sale solo (logit 0), el esperado de los dos
# lados suma 100 por construcción, y nunca se sale del rango 0–100.
#
# Los tres coeficientes son PROVISIONALES: se fijaron por criterio, no por
# ajuste, porque hacen falta ~30-40 partidos con ALL PUBLIC para estimarlos —y
# sobre todo partidos donde precio y FPI se contradigan, que son los que
# permiten separarlos.
K_PUB_PRECIO = 1.20   # el público exagera al favorito por encima de su implícita
K_PUB_FPI    = 0.50   # en el ΔFPI máximo (67) aporta ~8 puntos sobre un pick'em
K_PUB_TILT   = 0.20   # un ΔTILT de 10 mueve ~5 puntos
UMB_DESERCION = 6.0   # puntos de residuo por debajo de los cuales es ruido
# --- Caso E de equipo ---
# El equipo que PIERDE público (el abandonado) es el que se apuesta, siempre que
# el dinero se quede donde el público se fue. Deserción sin dinero detrás no es
# señal: es un equipo que simplemente no gusta.
UMB_E_DESERCION  = 15.0   # % de base desertada
UMB_E_SPREAD_GAP     = 10.0   # cash spread − public spread (rama underdog)
UMB_E_SPREAD_GAP_FAV = 20.0   # cash spread − public spread (rama favorito)
UMB_E_CUOTA_FAV      = 1.80   # cuota ML máxima del favorito
UMB_E_CUOTA_DOG      = 2.20   # cuota ML mínima del underdog
UMB_E_VAR_DOG_TOPE   = 4.00   # techo de variación de la cuota ML del underdog
UMB_E_VAR        = -0.75  # % de variación de la cuota ML
# --- Caso F de equipo ---
# El espejo de E: aquí no se apuesta al abandonado sino al FAVORITO que RECIBE la
# deserción, y solo cuando lo recibe todo a la vez —público de los dos mercados,
# dinero de los dos mercados y una cuota que se acorta con fuerza—. No es una
# lectura de dinero escondido: es un consenso total, y por eso la salida es un
# hándicap ancho en vez del ML.
UMB_F_DESERCION = 30.0   # % de deserción que recibe el favorito
UMB_F_PUBLIC    = 70.0   # público mínimo del favorito en ML
# EL SPREAD SE AFLOJA, Y SE SEPARA DEL UMBRAL DE ML. Los dos triggers de spread
# eran los que más bloqueaban el caso, y en N2 lo tumbaron los dos a la vez:
# público 68 (contra 70) y cash 49 contra los 51 del underdog. Ese partido acabó
# 22-0 a favor del favorito, así que el bloqueo fue una lectura equivocada.
#   Público de spread: 70 -> 65. El 70 venía de reutilizar el umbral de ML sin
#   razón propia, y el spread reparte el público más plano que la línea de
#   ganador, así que exigirle lo mismo es exigirle más.
#   Cash de spread: pasa de RELATIVO (fav > dog) a ABSOLUTO (>= 48). La versión
#   relativa suspendía por un 49-51, que es ruido de redondeo; lo que importa es
#   que el dinero del favorito no se haya HUNDIDO, no que gane por un punto.
UMB_F_SPR_PUBLIC = 65.0  # público mínimo del favorito en spread
UMB_F_SPR_CASH   = 48.0  # cash mínimo del favorito en spread (absoluto)
UMB_F_VAR       = -3.0   # % de variación de la cuota ML del favorito
# --- Caso G de equipo ---
# El único caso de equipo que no mira el mercado: es un desequilibrio puro de
# fundamentales. Un equipo entero —forma, staff y bate— contra un rival que no
# aguanta por ninguna de las tres vías. Se evalúa en espejo para los dos lados y
# nunca puede disparar en los dos a la vez (un TILT >= 3 excluye el TILT < 0 del
# rival).
UMB_G_TILT       = 3.0    # TILT mínimo del equipo
UMB_G_EFE        = 3.50   # EFE efectiva máxima del equipo
UMB_G_OPS        = 0.75   # OPS mínimo del equipo
UMB_G_HR         = 80     # HR mínimo del equipo
UMB_G_EFE_RIVAL  = 4.00   # EFE efectiva mínima del rival
UMB_G_WHIP_RIVAL = 1.30   # WHIP efectivo mínimo del rival
UMB_G_OPS_RIVAL  = 0.75   # OPS máximo del rival
UMB_G_SALIDA     = "Over 4.5"

# --- Caso H de equipo — underdog sostenido por fundamentales ---
# El perfil: un favorito CARO al que el público está abandonando, frente a un
# underdog que el público NO ha soltado (sigue teniendo respaldo en ML y en
# spread), que además tiene el dinero del spread de su lado, cuya cuota no se
# está desplomando, y —lo que separa este caso de C/D/E— que aguanta por los
# TRES índices de la familia a la vez: abridor, bullpen y bate.
#
# POR QUÉ EL PÚBLICO DEL UNDERDOG SE EXIGE ALTO Y NO BAJO. Es la diferencia de
# fondo con D y con E, que persiguen al underdog IGNORADO. Aquí el underdog está
# acompañado: público y dinero apuntan al mismo lado, y lo que aporta el caso es
# que los fundamentales lo respaldan mientras el favorito se desangra. No es una
# lectura de dinero escondido, es una de precio equivocado.
#
# POR QUÉ RUN NO PUEDE SER OVER. La salida es un Over 3.5 DE EQUIPO —las
# carreras de un solo lado—, no del partido. Con RUN en Over el total corto ya
# lo emiten C, D y E por su propia vía, y este caso duplicaría la señal. El caso
# vive justo en el hueco contrario: el partido no apunta a carreras, pero este
# equipo en concreto sí puede llegar a cuatro.
UMB_H_CUOTA_FAV   = 1.80   # cuota ML máxima del favorito
UMB_H_DESERCION   = 15.0   # % de deserción mínima que sufre el favorito
UMB_H_PUB_ML_DOG  = 40.0   # ALL public mínimo del underdog
UMB_H_PUB_SPR_DOG = 45.0   # spread public mínimo del underdog
UMB_H_CASH_SPR_DOG = 45.0  # spread cash mínimo del underdog
UMB_H_VAR_DOG     = 4.00   # techo de variación de la cuota ML del underdog
# Umbral común a los tres índices: "medio o alto" es exactamente el corte de la
# banda MEDIO de cada uno. Los tres valen 45.0 hoy, pero se leen de su propia
# constante para que recalibrar uno no descoloque el caso en silencio.
UMB_H_SALIDA      = "Over 3.5"

# --- Caso I de equipo — equipo completo en un mercado quieto ---
# No mira el rol de mercado: se evalúa en ESPEJO para los dos lados y puede
# disparar sobre el favorito o sobre el underdog, según quién cumpla.
#
# EL PERFIL. Un mercado sin movimiento de público —nadie ha desertado— sobre un
# equipo que está ALTO en los tres índices a la vez, con el dinero de su lado en
# los dos mercados y una cuota que no se está desplomando.
#
# POR QUÉ "SIN DESERCIÓN" ES UN TRIGGER Y NO LA AUSENCIA DE UNO. Los casos E, F
# y H leen un mercado que se MUEVE y apuestan a favor o en contra de ese
# movimiento. Este lee lo contrario: un mercado quieto, donde no hay flujo de
# sentimiento que interpretar, y donde por tanto el precio no está distorsionado
# por el público. En ese vacío lo único que queda es la calidad del equipo, y
# por eso los tres índices se exigen en ALTO y no en Medio como en el caso H.
#
# POR QUÉ RUN NO PUEDE SER UNDER. La salida son cinco carreras de un solo lado.
# Con el partido leyendo Under, pedir que un equipo pase de 4.5 él solo va
# contra la lectura de entorno del propio modelo.
#
# PUEDE DISPARAR EN LOS DOS LADOS A LA VEZ. Ningún trigger es excluyente: el
# cash puede estar 50/50, y dos ofensivas altas contra dos staffs mediocres es
# justamente un partido de muchas carreras. Si ocurre, se emiten las dos
# salidas; no se elige un lado a la fuerza.
UMB_I_INDICES     = "Alto"   # los tres índices, en su banda ALTA
UMB_I_VAR         = 4.00     # techo de variación de la cuota ML del equipo
UMB_I_CASH_ML     = 45.0     # ALL cash mínimo del equipo
UMB_I_CASH_SPR    = 45.0     # spread cash mínimo del equipo
UMB_I_SALIDA      = "Over 4.5"

# ============================================================
# PIC — PREDICTOR IAB DE CARRERAS
# ------------------------------------------------------------
# Estimación del total de carreras del partido a partir de UNA SOLA entrada: el
# IAB de los dos abridores. No emite apuesta, no toca RUN, no entra en la
# confianza ni en ningún caso. Se imprime debajo del RUN para llevar un control
# partido a partido: predicción contra resultado real.
#
# POR QUÉ EXISTE. Sobre 9 partidos con resultado conocido, el IAB medio
# correlacionó -0.86 con las carreras reales, por delante de todo lo que el
# modelo consume hoy (conjunto 5P +0.51, EFE efectiva +0.46, total proyectado
# +0.28). El IAB estaba calculado, impreso y sin que ningún trigger lo mirara.
#
# INDEPENDENCIA — LA RAZÓN DE SER DEL PREDICTOR. Solo lee iab_vis e iab_loc, que
# se derivan de la ficha de los dos abridores y de nada más. NO toca el conjunto
# 5P ni el 10P, ni el mercado, ni la dirección de totales, ni la curva, ni el
# bloque de proyección, ni el RUN. Si en algún momento se le añade cualquiera de
# esas fuentes deja de servir como control: mediría al modelo contra sí mismo.
# Por eso tampoco usa el IPEN, aunque el bullpen sí lanza carreras — ver abajo.
#
# LA FÓRMULA:  total = PIC_ANCLA_TOTAL - PIC_PENDIENTE * (IAB_medio - 50)
#   · El ancla es el 50 del propio IAB, que su escala define como "abridor
#     exactamente de liga". No es un valor ajustado a la muestra.
#   · PIC_ANCLA_TOTAL es el total de un partido medio de MLB, una constante
#     externa redondeada, tampoco ajustada.
#   · La PENDIENTE es el único parámetro estimado sobre los 9 partidos, y está
#     redondeada a propósito: la regresión libre daba 0.452, y publicar tres
#     decimales de una recta ajustada con 9 puntos sería precisión falsa.
#
# LO QUE ESTE PREDICTOR NO SABE HACER. El IAB mide ABRIDORES. No mira bullpen ni
# ofensivas, así que se queda corto en los partidos donde el abridor dura poco y
# el relevo concede el grueso de las carreras. Es una limitación DELIBERADA: el
# precio de mantenerlo independiente. Sobre los 9 partidos el sesgo fue -0.60
# carreras, coherente con esa falta.
#
# ESTADO: PROVISIONAL. La pendiente está ajustada sobre 9 partidos, y el IAB se
# eligió tras probar 21 componentes, lo que infla la apariencia de acierto. Los
# números de abajo son un punto de partida para recalibrar, no una calibración
# firme. Recalibrar = recalcular la pendiente sobre el histórico acumulado.
PIC_ANCLA_TOTAL = 9.0     # carreras de un partido medio, con IAB medio = 50
PIC_PENDIENTE   = 0.35    # carreras por punto de IAB medio (regresión: 0.405)
PIC_BANDA       = 2.35    # σ de los residuos del IAB sobre los 9 de control
# --- ESTIMADOR DE CARRERAS: ÍNDICE EFECTIVO (IEF) ---
# La CIFRA de carreras no sale del IAB sino del IEF: el IAB de cada abridor
# mezclado con el IPEN de su bullpen, ponderados por las entradas que se espera
# que cubra cada uno (_ip_prevista), exactamente el mismo reparto que usa
# _efe_efectiva. El bullpen lanza el 41% de las entradas de media y dejarlo fuera
# metía un sesgo sistemático.
#   Sobre los 9 de control:  MAE 2.27 -> 1.82 · sesgo +1.20 -> +0.66 ·
#   cobertura de banda 4/9 -> 6/9.
# La DIRECCIÓN sigue saliendo del IAB solo, por el motivo contrario: ver
# predictor_iab. Son dos trabajos distintos y cada índice gana en uno.
#   AVISO: son DOS pendientes ajustadas sobre los MISMOS nueve partidos. Cada
#   parámetro estimado sobre esta muestra la agota un poco más. Entre 0.45, 0.50
#   y 0.527 el MAE es plano —la muestra no puede afinarlo— y se toma la menos
#   inclinada, que es la que menos daño hace al extrapolar.
PIC_PEND_IEF    = 0.45    # carreras por punto de IEF medio (regresión: 0.527)
PIC_BANDA_IEF   = 2.28    # σ de los residuos del IEF sobre los 9 de control
PIC_MIN, PIC_MAX = 1.0, 16.0   # recorte de cordura para IAB extremos
# Rango de IAB medio de los 9 partidos con los que se ajustó la pendiente. Fuera
# de él la recta EXTRAPOLA y no hay nada que respalde que siga siendo recta: con
# ningún partido de la calibración bajó de 35.9 ni subió de 68.2. Se marca en el
# print para que ese número no se lea con la misma confianza que los demás.
# OJO: este rango va en la escala del IAB. Si se recalibran las anclas del IAB,
# la escala se mueve y hay que rehacer también PIC_CAL_MIN/MAX y la pendiente.
PIC_CAL_MIN, PIC_CAL_MAX = 35.9, 68.2
# --- LECTURA DIRECCIONAL ---
# La salida útil del PIC no es su cifra literal ni la .5 más cercana —esa cae
# pegada a la predicción y el Over/Under sale a cara o cruz, 5-4 sobre los 9—.
# Es su DIRECCIÓN contra la línea del conjunto 5P: PIC por debajo -> el partido
# se fue Under de esa línea; por encima -> Over. Sobre A-I acertó 7 de 9.
# Ojo con lo que esto significa: la cifra del PIC se calcula sin tocar nada del
# modelo, pero la DIRECCIÓN ya es un contraste entre los dos. Eso es exactamente
# para lo que se quería el predictor, pero deja de ser una lectura independiente.
#
# GUARD DE ASIMETRÍA. Los dos únicos fallos (E y G) fueron los dos duelos con
# mayor brecha entre los IAB de los dos abridores: 50.5 y 31.8, frente a 21.7
# del siguiente. El motivo es mecánico y no depende de la muestra: el PIC
# PROMEDIA los dos abridores, y cuando el duelo es muy desigual el promedio borra
# lo que decide el partido — que un lado va a quedar callado. En E (67 contra 17)
# predijo carreras de sobra; lo que ocurrió es que Boston anotó 7 y su abridor
# dejó a Toronto en 0.
#   El umbral está fijado entre el 21.7 que acertó y el 31.8 que falló, con
#   NUEVE partidos. Es un corte plausible por su mecánica, no un valor medido.
PIC_ASIM = 25.0

# ============================================================
# CASOS J y K — RESCATE DE EQUIPO POR SIMETRÍA DEL DUELO
# ------------------------------------------------------------
# Los dos parten de la MISMA magnitud —la brecha entre los IAB de los dos
# abridores— y se reparten sus dos mitades, así que nunca pueden dispararse a la
# vez: uno cubre el duelo desigual y el otro el parejo.
#
# ESTADO: EN PRUEBAS. No son casos validados, son SONDAS. Existen para acumular
# registro sobre partidos futuros, y su salida sale marcada como tal para que no
# se confunda con una señal del modelo. Lo que hay detrás de cada uno son DOS
# observaciones (J) y SIETE (K) sobre los mismos nueve partidos con los que se
# formularon. Eso no es evidencia de nada: es una hipótesis escrita en código
# para poder falsarla.
#
# J — DUELO ASIMÉTRICO. Con la brecha por encima de PIC_ASIM el partido tiende a
# ser desigual, y eso SÍ tiene mecánica: como cada equipo anota contra el abridor
# rival, el margen previsto es proporcional a la brecha (margen ≈ 0.175 × brecha,
# que sale de la propia fórmula por lado del PIC).
#   PERO la brecha NO dice quién gana. En G señalaba a los Twins por 5.6 y
#   ganaron los Phillies por 6 — 11.6 carreras de error. El lado lo deciden el
#   bullpen y la ofensiva, que la brecha no ve. Por eso J toma el lado donde
#   coinciden IPEN e IOF, NO el del mejor abridor.
#   OJO: sobre los 9 de control IPEN e IOF coincidieron 9 de 9 veces. Ese
#   "acuerdo" todavía no ha filtrado nada; está como desempate para cuando
#   discrepen, y ahí el caso se calla en vez de inventar un lado.
#
# K — DUELO PAREJO. Con la brecha por debajo del umbral, el underdog cubrió en
# 6 de 7. Emite ML, no HA +1.5, y no por gusto: en esas 6 el underdog GANÓ EL
# PARTIDO, y no hubo una sola derrota suya por una carrera. El +1.5 nunca llegó
# a hacer falta — habría cobrado un precio peor por una protección que no se
# usó. ML describe lo que de verdad pasó.
#   ADVERTENCIA GRANDE: un underdog ganando 7 de 9 con probabilidad implícita
#   del 44.8% (P≈0.05) es más probable que sea un sesgo de captura de las fichas
#   que una propiedad del béisbol. Y al emitir ML el caso queda EXPUESTO a eso
#   sin red: si el underdog vuelve a su media, K lo va a acusar de inmediato, y
#   eso es exactamente lo que se quiere medir. Si sobre partidos nuevos deja de
#   sostenerse, el caso se retira.
# J emite ML — "gana el partido"—, NO el hándicap -1.5 que emitió hasta ahora.
# Sobre las 9 emisiones acumuladas el -1.5 costó un acierto por puro margen: en U
# el lado señalado GANÓ, pero por una sola carrera, y el hándicap se lo comió. El
# margen previsto por la brecha (≈0.175 × brecha) sigue calculándose y siendo
# bueno cuando el lado acierta, pero pagar un impuesto de 1.5 carreras sobre una
# señal cuyo punto débil demostrado es EL LADO, no el margen, es cobrar mal el
# riesgo: J pasa de 5-4 con hándicap a 6-3 apostando a ganador.
UMB_J_SALIDA = "ML"        # el lado señalado GANA el partido (se imprime "Gana")
# FILTRO DE DISCREPANCIA DE J — el modelo no elige lado si no sabe qué partido
# está mirando. CP y PIC son las DOS lecturas independientes del volumen: lo que
# estos equipos vienen anotando y lo que prevén los dos abridores. J elige el lado
# con IPEN + IOF —bullpen y ofensiva—, y esa elección PRESUPONE un contexto de
# anotación definido: una ofensiva superior decide un partido de 9 carreras y es
# irrelevante en uno de 3, donde mandan el pitcheo y la suerte. Si las dos
# lecturas del volumen están a 5 carreras la una de la otra, ese contexto no
# existe y el lado se deduce de una premisa que el propio modelo no sostiene.
#   Sobre las 9 emisiones acumuladas la separación es sin solape: los TRES fallos
#   ocupan los tres primeros puestos por discrepancia (D1 5.73, A1 5.02, O 4.91) y
#   los seis aciertos quedan todos por debajo de 3.34. Hueco de 1.57 carreras.
#   Con el filtro J pasa de 6-3 a 6-0, emitiendo 6 veces en vez de 9.
#   LOS TRES FALLOS ILUSTRAN EL MECANISMO: en O el PIC previó 12.31 y salieron 4;
#   en D1 previó 1.97 y salieron 5; en A1 el CP decía 8.6 y salieron 15. En los
#   tres falló la lectura del volumen, y con ella el marco del que J deduce el
#   lado.
# NO ES UNA VARIABLE NUEVA. Es la misma cantidad PIC - CP cuyo SIGNO ya decide el
# lado del renglón "Carreras"; aquí se lee su MAGNITUD como medida de confianza.
# No añade datos ni grados de libertad, y aplica el principio que J ya sigue con
# IPEN/IOF: si el modelo se contradice consigo mismo, se calla.
# ESTO EXPLICA, Y SUSTITUYE, LA SOSPECHA DEL PIVOTE. Los pivots iban 3-2 y los no
# pivots 3-1, así que el pivote parecía culpable; pero los dos pivots que fallan
# (A1, O) están arriba por discrepancia y los tres que aciertan (J, E, G) abajo,
# mientras que D1, el peor de todos, NO es pivot. El pivote era el síntoma.
# CAVEAT: umbral elegido viendo 9 resultados. Con 9 observaciones y 3 fallos una
# separación limpia es fácil de encontrar por azar en cualquier variable que se
# pruebe. Lo que lo distingue de un ajuste arbitrario es que el mecanismo se
# deduce de la arquitectura existente, no al revés — pero eso es un argumento, no
# una prueba. Falsable sobre partidos nuevos.
UMB_J_DISC = 4.0           # |PIC - CP| máximo, en carreras
UMB_K_SALIDA = "ML"        # el underdog GANA (ver arriba: no es un hándicap)
# K SOLO EN LOCAL, Y COMO HA +1.5. Dos recortes sobre el caso, medidos sobre los
# 22 disparos de K en las 43 fichas con marcador:
#   1) EL MERCADO. El ML del dog acierta 13/22 (59.1%); el mismo pick a HA +1.5
#      acierta 15/22 (68.2%). Los dos que cambian son derrotas por UNA carrera
#      —B17 Reds 9-10 y B24 Nationals 0-1—, que es justo lo que compra el +1.5.
#   2) EL LADO. La separacion local/visitante es la mayor de todo el canal:
#           HA +1.5   local 11/14  78.6%   |  visitante 4/8  50.0%
#           ML        local 10/14  71.4%   |  visitante 3/8  37.5%
#      El visitante no cubre ni su cuota en ninguno de los dos mercados.
# Se publica, por tanto, SOLO el underdog LOCAL y SOLO a HA +1.5. El underdog
# visitante sigue disparando y sale en "Casos sin publicar", para poder medirlo.
#
# LO QUE NO ESTA PROBADO, y hay que decirlo entero:
#   · 14 casos en la celda que se publica. El 78.6% son 11 aciertos.
#   · el corte local/visitante se encontro MIRANDO ESTOS DATOS. No es una
#     hipotesis previa, es la misma forma que tumbo a PROY_ALIN_SD_TECHO y a la
#     celda Alta del CPA.
#   · los ROI (+89% en HA local) se calcularon con cuotas que en 13 de 14 fichas
#     locales coinciden con el ML, cosa imposible para un +1.5 real: la mayoria
#     de los ejecutores no trae los dos mercados por separado. El ACIERTO es
#     fiable —sale del marcador—; el ROI NO.
#   · el lote fue anormalmente favorable al local (los favoritos del runline
#     cubrieron mucho mas de lo normal, medido aparte).
# Poner K_SOLO_LOCAL = False devuelve el caso a los dos lados.
K_SOLO_LOCAL   = True
K_SALIDA_LOCAL = "HA +1.5"
# FILTRO CONTRARIAN DE K — LA CUOTA DEL UNDERDOG TIENE QUE HABER SUBIDO.
# K es una apuesta contrarian por construcción: cobra porque el mercado descarta
# al underdog. Una cuota del dog que SUBE es dinero SALIENDO de él — el mercado
# lo está abandonando, que es exactamente la situación que el caso explota. Si la
# cuota se acorta, el dinero ya entró y no queda nada que cobrar.
#   Sobre los 15 de control la separación es limpia: los CUATRO con variación
#   positiva aciertan (B +0.74, D +5.24, F +6.35, I +3.91) y los TRES fallos
#   están todos en negativo (C -1.94, K -2.17, L -0.87).
#   ESTA MEDIDA SUSTITUYE AL FILTRO DE PÚBLICO que hubo aquí antes (pub_dog <=
#   65). No se suman: son la misma señal contrarian medida por precio y por
#   volumen, y están ANIDADAS —todo lo que pasa la variación pasa el público—,
#   así que el OR devolvía el filtro de público y el AND el de variación. El de
#   precio separa mejor y se queda solo.
UMB_K_VAR_DOG = 0.0        # variación de la cuota del underdog, mínima (%)
# RESCATE POR FUNDAMENTALES — la ÚNICA vía de vuelta, y va en OR, no en AND.
# Con la variación sola se perdía M, un acierto. M es uno de los dos únicos casos
# K en que IPEN e IOF apoyan al underdog (+22.8/+11.6; el otro es I, +7.1/+0.1,
# que ya entraba por precio). Los dos aciertan, y ninguno de los tres fallos se
# cuela por aquí (C -18.2, K -8.8, L -33.4).
#   OJO CON LA FUERZA DE ESTO: se apoya en DOS observaciones, y una de ellas ya
#   entraba por la otra puerta. La regla existe, en la práctica, para rescatar un
#   solo partido. Es ajuste a un dato y hay que tratarlo como tal: si sobre
#   partidos nuevos no aparece un segundo M, se retira.
# POR QUÉ EN OR Y NO COMO REQUISITO. Exigir fundamentales a favor del dog sería
# destructivo: en SEIS de los siete aciertos apuntaban EN CONTRA (D -45/-25,
# B -46/-5, F -40/-10, H -26/-43, A -7/-5). K acierta precisamente cuando el duelo
# dice lo contrario. Como AND mata el caso; como rescate no quita nada, solo añade.
# LO QUE NINGUNA VERSIÓN RECUPERA: A y H. Aciertos con variación negativa y
# fundamentales en contra — cualquier K con filtro de mercado los pierde.
SONDA_MARCA  = "🔬"        # marca de caso EN PRUEBAS, no señal aprobada
# Reparto por equipo. Las carreras de un equipo las concede el abridor RIVAL, así
# que cada lado se estima con el IAB del otro. La pendiente por lado es la mitad
# de la del partido para que los dos lados sumen exactamente el total.
#   NO SE IMPRIME. Sobre los 9 partidos el reparto salió MUCHO peor que el total
#   (MAE 2.68 por lado frente a 2.08) y en dos casos se invirtió — en G predijo
#   1.7 carreras al visitante, que anotó 7. Se sigue calculando y queda en
#   r["pic"]["vis"] / ["loc"] por si algún día se corrige, pero no ocupa sitio en
#   el informe: la salida del predictor es el total y su dirección.
PIC_ANCLA_LADO  = PIC_ANCLA_TOTAL / 2.0
PIC_PEND_LADO   = PIC_PENDIENTE / 2.0

# FPI-MLB: sesgo de afición por franquicia (0 = ninguno, 100 = máximo). Se busca
# por subcadena para tolerar el nombre tal como venga del ejecutor.
FPI_MLB = {
    "Dodgers": 95, "Yankees": 94, "Red Sox": 88, "Cubs": 84, "Mets": 82,
    "Phillies": 80, "Braves": 76, "Astros": 75, "Giants": 72, "Cardinals": 71,
    "Rangers": 69, "Padres": 68, "White Sox": 61, "Blue Jays": 60,
    "Mariners": 58, "Tigers": 56, "Orioles": 55, "Reds": 54, "Guardians": 51,
    "Twins": 49, "Royals": 48, "Brewers": 47, "Rockies": 45, "Pirates": 44,
    "Diamondbacks": 42, "Nationals": 40, "Angels": 39, "Rays": 35,
    "Marlins": 31, "Athletics": 28,
}


def fpi_equipo(nombre):
    """FPI de una franquicia por su nombre. None si no está en la tabla."""
    if not nombre:
        return None
    n = nombre.lower()
    for k, v in FPI_MLB.items():
        if k.lower() in n:
            return v
    return None


def _logit(x):
    return math.log(x / (1.0 - x))


def _inv_logit(z):
    return 1.0 / (1.0 + math.exp(-z))


def desercion_publico(mercado, nombre_vis, nombre_loc, tilt_vis, tilt_loc):
    """
    Público esperado del visitante frente al ALL PUBLIC real, y lectura de la
    deserción: hacia qué equipo se ha movido el aficionado no analítico y qué
    porcentaje de la base esperada del equipo abandonado se ha ido.

    Devuelve dict o None si falta cualquier insumo (cuotas ML, ALL PUBLIC o el
    FPI de alguno de los dos equipos).
      esperado_vis / esperado_loc — % de público que tocaría a cada lado
      real_vis / real_loc         — % observado
      residuo                     — real_vis − esperado_vis, en puntos
      receptor / abandonado       — "visitante" | "local", o None si es ruido
      desercion                   — % de la base esperada del abandonado que se fue
      destino                     — a dónde fue ese público:
          "spread propio" — reaparece en el hándicap de su propio equipo. No es
                            deserción: es concentración. El aficionado no cambia
                            de bando, cambia de producto buscando más precio.
          "rival ML+spread" — el equipo abandonado pierde público en los DOS
                            mercados. Esto sí es fuga.
          "solo ML"       — pierde en ML y el spread no se mueve. Indeterminado.
      residuo_spread              — mismo cálculo sobre el mercado de spread
      recaptura                   — % de lo perdido en ML que reaparece en su spread
    """
    cv, cl = mercado.get("visitante_current"), mercado.get("local_current")
    pub_v, pub_l = mercado.get("visitante_all_public"), mercado.get("local_all_public")
    f_v, f_l = fpi_equipo(nombre_vis), fpi_equipo(nombre_loc)
    if not cv or not cl or not pub_v or not pub_l or f_v is None or f_l is None:
        return None

    # Sesgos que NO dependen del mercado: son los mismos para ML y para spread.
    _sesgo = (K_PUB_FPI * ((f_v - f_l) / 100.0)
              + K_PUB_TILT * ((tilt_vis - tilt_loc) / 10.0))

    def _esperado(cuota_v, cuota_l):
        """% de público que tocaría al visitante en un mercado de dos lados.
        El precio entra por la implícita desvigorizada, así que el mismo modelo
        sirve para ML y para spread: la cuota del hándicap ya recoge que −1.5 y
        +1.5 son productos de dificultad distinta. Ese era el problema de
        homologación del spread public, y se resuelve condicionando al precio."""
        q_v, q_l = 1.0 / cuota_v, 1.0 / cuota_l
        p = q_v / (q_v + q_l)
        return 100.0 * _inv_logit(K_PUB_PRECIO * _logit(p) + _sesgo), p

    esp_v, p_v = _esperado(cv, cl)
    esp_l = 100.0 - esp_v

    residuo = pub_v - esp_v          # + = sobra público en el visitante
    if abs(residuo) < UMB_DESERCION:
        receptor = abandonado = None
    elif residuo > 0:
        receptor, abandonado = "visitante", "local"
    else:
        receptor, abandonado = "local", "visitante"
    # Magnitud de la deserción en ML: media de lo que SUBE el receptor y lo que
    # BAJA el abandonado. En un mercado que suma 100 las dos cifras coinciden;
    # la media las promedia igualmente para que un reparto que no cierre exacto
    # (redondeos de la fuente) no falsee el dato.
    if receptor is None:
        des_ml = 0.0
    elif receptor == "visitante":
        des_ml = ((pub_v - esp_v) + (esp_l - pub_l)) / 2.0
    else:
        des_ml = ((pub_l - esp_l) + (esp_v - pub_v)) / 2.0

    # ---- ¿A dónde fue ese público? El mismo modelo sobre el SPREAD ----
    sv, sl = mercado.get("visitante_spread_current"), mercado.get("local_spread_current")
    spv, spl = mercado.get("visitante_spread_public"), mercado.get("local_spread_public")
    destino = None
    resid_spr = recaptura = esp_spr_v = None
    des_spr = None
    if sv and sl and spv is not None and spl is not None:
        esp_spr_v, _ = _esperado(sv, sl)
        esp_spr_l = 100.0 - esp_spr_v
        resid_spr = spv - esp_spr_v          # + = sobra público en el spread visitante
        if receptor == "visitante":
            des_spr = ((spv - esp_spr_v) + (esp_spr_l - spl)) / 2.0
        elif receptor == "local":
            des_spr = ((spl - esp_spr_l) + (esp_spr_v - spv)) / 2.0
        if abandonado is not None:
            # Variación del propio equipo ABANDONADO dentro del spread: si el
            # público que perdió en ML reaparece aquí, no desertó, se concentró.
            delta_aba = resid_spr if abandonado == "visitante" else -resid_spr
            perdida = abs(residuo)
            recaptura = delta_aba / perdida * 100.0 if perdida else 0.0
            if delta_aba >= UMB_DESERCION:
                destino = "spread propio"
            elif delta_aba <= -UMB_DESERCION:
                destino = "rival ML+spread"
            else:
                destino = "solo ML"

    # DESERCIÓN (métrica interna, la que consumen los casos): porcentaje de la
    # base esperada del equipo abandonado que no apareció.
    if receptor is None:
        desercion = 0.0
    elif receptor == "visitante":
        desercion = residuo / esp_l * 100.0
    else:
        desercion = -residuo / esp_v * 100.0

    # DESPLAZAMIENTO (solo presentación): media de lo que se movió en cada
    # mercado. Mide lo mismo desde el otro lado —cuánto subió el receptor en vez
    # de qué fracción perdió el abandonado— y da una cifra más legible.
    if receptor is None:
        desplazamiento = 0.0
    elif des_spr is None:
        desplazamiento = des_ml
    else:
        desplazamiento = (des_ml + des_spr) / 2.0

    return {"desplazamiento": round(desplazamiento, 1),
            "desercion_ml": round(des_ml, 1),
            "desercion_spr": round(des_spr, 1) if des_spr is not None else None,
            "esperado_vis": round(esp_v, 1), "esperado_loc": round(esp_l, 1),
            "real_vis": float(pub_v), "real_loc": float(pub_l),
            "residuo": round(residuo, 1), "receptor": receptor,
            "abandonado": abandonado, "desercion": round(desercion, 1),
            "p_vis": round(p_v, 4), "fpi_vis": f_v, "fpi_loc": f_l,
            "destino": destino,
            "esperado_spr_vis": round(esp_spr_v, 1) if esp_spr_v is not None else None,
            "real_spr_vis": spv, "real_spr_loc": spl,
            "residuo_spread": round(resid_spr, 1) if resid_spr is not None else None,
            "recaptura": round(recaptura, 1) if recaptura is not None else None}


OK_MARCA = "✅"
GUARD_CONTRA_MIN_N   = 6      # partidos válidos mínimos para emitir veredicto
GUARD_CONTRA_PCT_OVER  = 0.65 # >= 65% de partidos sobre el punto medio -> Over
GUARD_CONTRA_PCT_UNDER = 0.35 # <= 35% -> Under ; en medio, Neutro
# Filtro de staff del Guard Contra, distinto por lado. Para retirar una señal
# hace falta que el staff NO la respalde de forma extrema:
#   cancelar un Over  -> el staff no puede ser malísimo  (EFE <= 5.0, WHIP <= 1.30)
#   cancelar un Under -> el staff no puede ser buenísimo (EFE >= 4.0, WHIP >= 1.20)
GUARD_CONTRA_EFE_O,  GUARD_CONTRA_WHIP_O  = 5.0, 1.30
GUARD_CONTRA_EFE_U,  GUARD_CONTRA_WHIP_U  = 3.5, 1.15
# --- Bullpen ---
# Los listados de "Bullpen" del proveedor traen el staff completo menos el abridor
# del día: incluyen la rotación (Cease 119 IL, deGrom 113, Cole, Buehler...). Un
# promedio crudo mezcla rotación con relevo y distorsiona el agregado (TOR pasa de
# 3.72 a 4.10 al filtrar), así que se descartan los brazos por encima de este corte.
UMB_IP_ROTACION = 80.0     # IP desde las que un brazo se trata como rotación
UMB_IP_PEN_MIN  = 30.0     # IP mínimas tras filtrar para fiarse del agregado
UMB_PEN_ERA_OVER, UMB_PEN_ERA_UNDER   = 4.20, 3.40
UMB_PEN_WHIP_OVER, UMB_PEN_WHIP_UNDER = 1.30, 1.18   # escala del BULLPEN solo
# Umbrales del WHIP EFECTIVO DEL PARTIDO (whip_ef): staff completo sobre 9
# entradas, promediado entre los dos equipos. Escala propia, distinta a la del
# bullpen suelto.
# Calibrado sobre 10 abridores reales: por EQUIPO media 1.228, σ 0.098, rango
# 1.09–1.38. La banda es media ± 0.75σ_partido, con σ_partido = σ_equipo/√2 =
# 0.069 —el valor TEÓRICO, no el observado—. El observado sobre 5 partidos es
# 0.016, seis veces menor, porque en esos cinco un staff con tráfico se cruzó
# siempre con uno limpio y el promedio los canceló. Cinco partidos no bastan para
# afirmar que eso sea estructural, y calibrar sobre σ 0.016 daría una banda de
# ±0.012 que dispararía por ruido de redondeo.
UMB_WHIPEF_OVER, UMB_WHIPEF_UNDER = 1.28, 1.17
# Escala POR EQUIPO (whip_ef_vis / whip_ef_loc), media ± 0.75σ sobre σ 0.098.
# Hoy solo informativa: ningún trigger la usa. Queda definida por si se decide
# mover los triggers al valor por equipo, que es el que sí discrimina.
UMB_WHIPEF_EQ_OVER, UMB_WHIPEF_EQ_UNDER = 1.30, 1.15
# --- Dirección WHIP (lectura POR EQUIPO) ---
# Cada equipo se lee con SUS DOS whips —abridor y bullpen— sin mezclarlos con los
# del rival: promediar entre equipos cancelaba la señal (un staff permisivo se
# cruza casi siempre con uno sólido). La media marca el lado y el segundo umbral
# exige coherencia: no vale una media alta sostenida por un solo whip.
UMB_WHIPM_OVER,  UMB_WHIPM_UNDER  = 1.25, 1.20   # media del equipo
UMB_WHIPM_COH_O, UMB_WHIPM_COH_U  = 1.18, 1.30   # ningún whip por debajo/encima
# --- Guard WHIP ---
# Un equipo que contradice a RUN con un staff EXTREMO pesa por sí solo: una media
# muy limpia contra un RUN Over, o muy sucia contra un RUN Under.
GUARD_WHIP_LIMPIO, GUARD_WHIP_SUCIO = 1.12, 1.30
# --- Bifurcación del Guard Whip ---
# El supuesto 2 del guard (RUN Over y un equipo con WHIP muy limpio leyendo
# Under) retira el Over del PARTIDO, pero no dice nada del equipo que lo retiró.
# Si ese mismo equipo llega en forma, con staff que aguanta y con ofensiva, el
# guard sigue tumbando el RUN y además emite una salida de equipo: lo que no se
# sostiene es el total, no ese lado.
BIF_WHIP_WHIP = 1.15    # WHIP medio máximo del equipo que emite (propio de la
                        # bifurcación: el guard sigue disparando con 1.12)
BIF_WHIP_TILT = 2.0     # TILT mínimo del equipo limpio
BIF_WHIP_EFE  = 3.50    # EFE efectiva máxima de ese equipo
BIF_WHIP_OPS  = 0.70    # OPS mínimo de ese equipo
BIF_WHIP_HR   = 75      # HR mínimo de ese equipo
BIF_WHIP_SALIDA = "Over +3.5"
# --- Guard DSWD (solo contra el Over) ---
# Tres cosas a la vez desmontan un Over: entorno de carreras errático (σ alta), un
# bullpen que no concede tráfico, y un mercado de totales que NO acompaña al Over
# —porque va al Under, está indefinido, o se mueve al Over sin fuerza—.
GUARD_DSWD_DS   = 4.0    # σ media mínima
GUARD_DSWD_WHIP = 1.20   # WHIP de bullpen máximo
GUARD_DSWD_VAR  = 2.0    # % máximo de un movimiento Over para considerarlo débil
# --- Caso J de RUN ---
# Convergencia de pitcheo: EFE efectiva, Dirección Whip del lado, y poder. La
# condición de WHIP es que NINGÚN equipo lea el lado contrario y al menos uno lea
# el lado propio; un equipo Neutro no estorba. No dispara con Whip en Conflicto.
# Over >= 3.60 y Under <= 3.70: bandas SOLAPADAS entre 3.60 y 3.70, no una banda
# muerta. En ese tramo el trigger de EFE se aprueba por los dos lados y quien
# decide es la Dirección Whip, que no puede ser Over y Under a la vez.
RUN_J_EFE_OVER, RUN_J_EFE_UNDER = 3.60, 3.70
RUN_J_HR_OVER,  RUN_J_OPS_OVER  = 75, 0.70
# El lado Under NO es espejo del Over: exige ofensiva ALTA (HR >= 100, OPS >= 0.75).
# La lectura es contraria a la intuición y deliberada — un Under sostenido por EFE
# efectiva baja y Dirección Whip Under PESE A dos ofensivas potentes, no gracias a
# ofensivas flojas.
RUN_J_OPS_UNDER = 0.75   # HR ya no es trigger del lado Under
# Fuerza mínima del movimiento de cuotas de totales que J (Under) exige. Es la
# misma magnitud que imprime 'Dirección Totales': media de las dos variaciones
# en valor absoluto, porque se mueven en sentidos opuestos.
RUN_J_DIRTOT_VAR = 5.0
UMB_PEN_ERA_2, UMB_PEN_ERA_1 = 0.80, 0.35   # dif EFE pen para +2 y +1
PITCHES_POR_ENTRADA = 16.5   # conversión límite de pitcheos → entradas del abridor
IP_MAX_ABRIDOR = 7.0
IP_ABRIDOR_DEFECTO = 5.0
IP_TOPE_LESION = 4.5   # tope de entradas para un abridor con parte de lesión
# --- Umbrales de EFE EFECTIVA para RUN ---
# RUN dejó de leer la EFE del abridor y pasó a la efectiva del staff. La efectiva
# comprime el rango a menos de la mitad (2.15–4.37 frente a 2.04–7.17 en la muestra
# de referencia) y lo hace de forma ASIMÉTRICA: aplasta el techo (un abridor malo lo
# rescata el pen) y casi no toca el suelo (a un abridor élite el pen no lo mejora).
# Por eso el lado UNDER conserva los umbrales originales —los datos los dan
# equivalentes— y el lado OVER se recalibró hacia abajo; con 4.50 y 5.00 ninguna
# rama Over abría. Provisionales: derivados de 6 EFE de lado, ajustar con histórico.
RUN_EFE_OVER_ALTO  = 4.20   # antes 4.50 sobre EFE de abridor (agregado)
# Umbrales propios del caso A. Antes A compartía over_efe con E; al bajarlos solo
# para A, E conserva el suyo y los dos casos dejan de moverse a la vez.
RUN_A_EFE_ALTO  = 4.10   # EFE efectiva agregada
RUN_A_EFE_EQ    = 3.80   # EFE efectiva de CADA equipo
RUN_A_WHIP      = 1.20   # vía alternativa: WHIP efectiva alta
# Vía alternativa de EFE para B y C: un WHIP efectivo bajo describe el mismo
# entorno de supresión que una EFE baja, por otro canal (tráfico en bases).
RUN_BC_WHIP     = 1.20
# Vía alternativa por QUALITY STARTS: un abridor que llega a la sexta con tres
# carreras o menos en la mayoría de sus salidas describe el mismo entorno de
# supresión que una EFE baja, y por otro canal —profundidad en vez de nivel—.
# 58 y no 50: sobre 12 abridores medidos, la distribución de QS% deja un solo
# hueco ancho (63 · 59 | 53 · 50 · 43 · 39 · 33 · 29 · 27 · 9 · 0) y el corte
# cae ahí. Con 50 entraba Matthews —53% con EFE 5.20—, que llega a la sexta
# pero no limpio: media de liga, no supresión. Con 58 pasan exactamente los dos
# abridores de EFE < 3.00. No subir a 60: dejaría fuera a Rasmussen (59%,
# EFE 2.80, FIP 2.96, WHIP 0.91), el supresor más claro de la muestra.
#
# La puerta es DELIBERADAMENTE asimétrica: solo existe del lado Under (_bc_efe
# y _r_efe_eq). Un QS es una afirmación conjuntiva —duró Y contuvo—, así que un
# QS% alto afirma las dos cosas y es señal fuerte. Un QS% bajo es disyuntivo
# —salió corto O le pegaron— y no distingue cuál: entre los abridores elegibles
# con QS <= 40, la mitad contradice la lectura (Ray, 39% con EFE 3.20). Además
# el dato no es interpretable para quien no es abridor de verdad: un opener con
# 1.05 IP/G marca 0% por definición del rol. Si algún día se simetriza, tiene
# que ser como trigger CORROBORANTE dentro de un caso con evidencia de EFE o
# WHIP, y con un filtro previo de IP/G >= 4.0 — nunca como vía OR.
UMB_QS_SUPRIME  = 58.0   # % de quality starts
# Marca de la fila que repite una puerta OR ya contada en un caso anterior del
# mismo lado. Es solo visual: contador_triggers la retira antes de comparar.
MARCA_DUP = " [ya contado]"
RUN_EFE_OVER_MEDIO = 3.90   # antes 4.00 (agregado y por equipo)
# --- Caso F (Over): de 3 a 6 triggers obligatorios ---
# El HR estaba escrito como literal (100); baja a 80 y entran tres vías nuevas
# que describen el entorno alto por canales distintos: tráfico en bases (WHIP
# efectiva y BR) y curva de WHIP.
RUN_F_HR_OVER   = 80     # antes literal 100
RUN_F_WHIP_OVER = 1.25
RUN_F_BR_OVER   = 40
RUN_EFE_OVER_BAJO  = 3.60   # antes 3.50 (G Over, agregado)
RUN_EFE_UNDER      = 3.50   # sin cambio (agregado)
RUN_EFE_UNDER_EQ   = 3.00   # sin cambio (G Under, por equipo)
# --- Contra-Over por forma reciente (caso D) ---
# TILT alto en AMBOS equipos = los dos vienen ganando Y con diferencial de carreras
# positivo, y un diferencial sostenido se consigue sobre todo permitiendo poco: es
# una señal de supresión de carreras RECIENTE que HR, OPS y EFE no ven por ser
# acumulados de temporada. Se ata a las carreras EN CONTRA de la misma ventana de 5
# partidos, no al TILT solo. Ojo con CONJUNTO: lo infla CF, que mide el pitcheo de
# los rivales pasados, no el de esta noche; CC sí es defensivo.
UMB_TILT_DOBLE   = 3.50   # TILT mínimo de AMBOS equipos
UMB_CC_GAP_VETO  = 1.5    # brecha (línea − CC suma) que cancela un RUN Over
# La brecha de CC ya NO es trigger de D (Under): solo gobierna el veto de arriba.
# --- Caso D: umbrales de los DOS lados, en espejo ---
# D (Under) era un caso aparte de 2 triggers que acabó bajo la letra D en un
# renombrado; ahora refleja uno a uno los 10 de D (Over). Cada umbral Under se
# ancla en la pareja OVER/UNDER que el modelo ya define, para no inventar cifras:
#   conjunto  9.50 / 7.50  → reflejo sobre el pivote 8.5 (el de H y GUARD_DS_LINEA)
#   HR          90 / 70    → UMB_HR_PROM_OVER / UMB_HR_PROM_UNDER
#   WHIP      1.26 / 1.20  → UMB_WHIPEF_OVER / UMB_WHIPEF_UNDER (escala del efectivo)
#   EFE ef    3.30 / 3.50  → RUN_EFE_UNDER (el anclaje agregado de B, C, F y G)
#   EFE no pred 3.50/3.00  → RUN_EFE_UNDER_EQ (el anclaje por equipo de G)
#   OPS       0.73 / 0.69  → UMB_OPS_UNDER
# El trigger 10 es el único que no es un reflejo numérico: el Over pide CF alto del
# equipo predicho, y su contrapartida defensiva es la brecha de CC de AMBOS — que
# es además la magnitud que ya alimentaba el veto, así que se conserva.
UMB_D_CONJ_OVER,   UMB_D_CONJ_UNDER   = 8.50, 7.50
UMB_D_HR_OVER,     UMB_D_HR_UNDER     = UMB_HR_PROM_OVER, UMB_HR_PROM_UNDER
UMB_D_WHIP_OVER,   UMB_D_WHIP_UNDER   = UMB_WHIPEF_OVER, UMB_WHIPEF_UNDER
UMB_D_EFE_OVER,    UMB_D_EFE_UNDER    = 3.50, 3.70
UMB_D_EFENP_OVER,  UMB_D_EFENP_UNDER  = 3.50, 3.50
UMB_D_OPS_OVER,    UMB_D_OPS_UNDER    = 0.73, UMB_OPS_UNDER
UMB_D_CF_OVER = 7


def _ip(v):
    """Entradas lanzadas en notación de outs ('39.2' = 39 + 2/3) o float."""
    if v is None:
        return 0.0
    s = str(v)
    ent, _, outs = s.partition(".")
    try:
        base = float(ent)
    except ValueError:
        return 0.0
    return base + (int(outs[0]) / 3.0 if outs and outs[0] in "12" else 0.0)


def _agg_bullpen(rows, abridor=None, proj=None):
    """
    Agrega un cuerpo de relevo desde [(nombre, EFE, IL, H, BB, K), ...].

    'proj' es la tabla PROYECTADA por partido del mismo lado, si la ficha la
    trae. Con PROY_MODO activo manda ella: rol declarado en vez de umbral de
    IP, y tasas de esta noche en vez de acumulado. Ver [3c-bis].
    Descarta el abridor del día y los brazos de rotación (IP >= UMB_IP_ROTACION);
    si el filtro deja menos de UMB_IP_PEN_MIN entradas, revierte al staff completo
    para no calcular sobre una muestra ridícula. Devuelve None si no hay datos.
    """
    if proj and _proy_activa():
        return _agg_bullpen_proj(proj, rows)
    if not rows:
        return None
    ab = str(abridor).split(",")[0].strip().lower() if abridor else None

    def _validas(rs):
        out = []
        for r in rs:
            nombre, efe, il = r[0], r[1], r[2]
            if efe is None or _ip(il) <= 0:
                continue
            # Relleno del formato: ("", 0.0, "0.0", 0, 0, 0). Se descarta.
            # Un brazo real con EFE 0.00 sí se conserva: tendrá IL > 0 y algún
            # H, BB o K, así que no cae en este filtro.
            if efe == 0 and r[3] == 0 and r[4] == 0 and r[5] == 0:
                continue
            if ab and str(nombre).split(",")[0].strip().lower() == ab:
                continue
            out.append(r)
        return out

    todas = _validas(rows)
    if not todas:
        return None
    pen = [r for r in todas if _ip(r[2]) < UMB_IP_ROTACION]
    filtrado = True
    if sum(_ip(r[2]) for r in pen) < UMB_IP_PEN_MIN:
        pen, filtrado = todas, False

    ip_tot = sum(_ip(r[2]) for r in pen)
    er = sum(r[1] * _ip(r[2]) / 9.0 for r in pen)
    h  = sum(r[3] for r in pen)
    bb = sum(r[4] for r in pen)
    k  = sum(r[5] for r in pen)

    # --- FORMA del cuerpo, no solo su media ---
    # Los agregados de bullpen se aplastan: promediar ocho brazos deja a todos
    # los cuerpos pareciéndose (el WHIP de bullpen varía tres veces menos que el
    # de un abridor). Lo que de verdad separa a un bullpen de otro es la
    # DISTRIBUCIÓN de sus brazos, y eso lo miden estas tres.
    eras = [r[1] for r in pen]
    # Top-3: los tres mejores por EFE, ponderados por sus entradas. Es la mejor
    # aproximación al bullpen que se ve de verdad en un partido cerrado — la 7ª,
    # 8ª y 9ª las lanzan ellos, no el promedio del cuerpo.
    top = sorted(pen, key=lambda r: r[1])[:3]
    ip_top = sum(_ip(r[2]) for r in top)
    # Cuota élite: qué parte del trabajo puede absorber alguien fiable.
    ip_elite = sum(_ip(r[2]) for r in pen if r[1] <= IPEN_EFE_ELITE)
    return {
        "n": len(pen),
        "ip": round(ip_tot, 1),
        "era": round(er * 9.0 / ip_tot, 2),
        "whip": round((h + bb) / ip_tot, 2),
        "k9": round(k * 9.0 / ip_tot, 2),
        "bb9": round(bb * 9.0 / ip_tot, 2),
        "kbb": round(k / bb, 2) if bb else None,
        "top3": (round(sum(r[1] * _ip(r[2]) for r in top) / ip_top, 2)
                 if ip_top else None),
        "pct_elite": round(100.0 * ip_elite / ip_tot, 1),
        # Homogeneidad. Alta = el agregado está mintiendo sobre un cuerpo
        # desigual; no puntúa, encoge la fiabilidad del índice.
        "sigma_era": (round(varianza(eras) ** 0.5, 2) if len(eras) >= 3 else None),
        "filtrado": filtrado,
    }


# ============================================================
# [3c-bis] CAPA DE PROYECCION POR PARTIDO  (solo mlb2)
# ------------------------------------------------------------
# QUE ES. Un segundo origen para las DOS secciones mas debiles de la ficha
# —alineacion y bullpen—. Donde las claves de siempre traen ACUMULADO DE
# TEMPORADA por jugador, estas traen la PROYECCION POR PARTIDO de un modelo
# externo, con una diferencia que no es de precision sino de TIPO:
#
#   · El bullpen viene con ROL DECLARADO (SP/LR/MR/SU/CL/CC). _agg_bullpen ya
#     no tiene que inferir quien releva por un umbral de IP ni descartar al
#     abridor comparando cadenas de nombre. Las dos heuristicas mas fragiles
#     del agregado desaparecen.
#   · Trae IP PREVISTA de esta noche por brazo. El reparto de carga deja de ser
#     el 41% fijo de liga y pasa a ser un dato.
#   · La alineacion trae ORDEN y PA previstas, asi que el OPS se puede ponderar
#     por turnos en vez de promediar al primero y al noveno por igual, y trae
#     OBP y SLG por separado en vez de su suma.
#
# LO QUE NO ARREGLA, y conviene tenerlo delante:
#   · NO trae la MANO del bateador. El platoon sigue leyendose de las claves
#     crudas; si faltan, no hay platoon.
#   · Es una PROYECCION, no una medicion. Ya viene regresada a la media, asi
#     que su varianza entre equipos es MENOR que la de los acumulados. Ese es
#     justo el problema que resuelve PROY_MODO.
#
# ------------------------------------------------------------
# PROY_MODO — las dos rutas, y por que existen las dos
# ------------------------------------------------------------
# Todas las anclas del IPEN y del IOF estan MEDIDAS sobre los acumulados de
# temporada de las 18 fichas A-I. Meter datos por partido en esas anclas sin
# mas los aplasta contra el 50. Hay dos salidas y aqui estan las dos:
#
#   "off"        Ignora la proyeccion. mlb2 se comporta EXACTAMENTE como mlb.
#                Es el control de la comparacion.
#
#   "convertido" Reconstruye desde la proyeccion las MISMAS magnitudes que
#                consumen las anclas actuales (EFE, WHIP, K/BB, OPS, HR y BR
#                equivalentes de temporada) y las mete por el baremo de
#                siempre. Ventaja: la comparacion contra mlb.py es limpia,
#                mismo baremo y solo cambia el input. Coste: el paso a
#                equivalente-temporada de HR y BR necesita PROY_G_TEMP, que es
#                un factor puesto a mano.
#
#   "anclas_proy" Anclas propias en la escala natural por partido, sin
#                convertir nada. Es la ruta correcta y desde la calibracion de
#                abajo sus anclas estan MEDIDAS, no puestas a ojo. Sigue sin
#                ser comparable con mlb.py —es otro baremo— pero si lo es entre
#                fichas con proyeccion, que es lo que hace falta para leerla.
PROY_MODO = "anclas_proy"

# Partidos de temporada ya jugados. Convierte los ritmos por partido de la
# proyeccion a equivalentes de temporada, que es la escala de las anclas de
# HR y BR del IOF. NO es 162: los acumulados de las fichas son hasta la fecha.
# Es el parametro mas blando de este bloque — mueve HR y BR (35% del IOF) de
# forma proporcional, asi que un error aqui sesga los dos IOF en el MISMO
# sentido y casi no toca la diferencia entre equipos, que es lo que se lee.
PROY_G_TEMP = 132.0

# CONVERSION DE HR Y BR A EQUIVALENTE-TEMPORADA PARA LOS UMBRALES. Apagada.
#   El problema que resuelve es real: en "anclas_proy" HR y BR salen POR PARTIDO
# (0.8-1.7 y 0.5-1.1) y los umbrales que los leen son de temporada (70/90/100 en
# HR, 40/50 en BR, 10/20 en las diferencias), asi que "hr_prom >= 90" no podia
# ser cierto NUNCA y "hr_prom <= 70" no podia ser falso nunca: cada ficha se
# llevaba un -1 gratis hacia Under y su espejo Over estaba muerto.
#   Por que sigue apagada: convertir con PROY_G_TEMP deja HR_prom en 111-219
# sobre 43 fichas, y entonces la degeneracion se INVIERTE —43/43 por encima de
# 90, 0/43 por debajo de 70—. El mismo partido en ruta de temporada suma HR 95 y
# 107 por alineacion (Beisbol Z3.py) y convertido da 197.5: el factor sobrepasa
# ~2x para este uso. PROY_G_TEMP esta pensado para el IOF, donde se CANCELA
# entre los dos equipos; contra un umbral absoluto no se cancela nada.
#   Medido sobre las 43 fichas, con la oscilacion ya corregida:
#       apagada  Carreras 15/29 52%   Resultado 17/23 74%
#       activa   Carreras 15/29 52%   Resultado 15/22 68%
# Carreras no la nota —HR no entra en ese canal—; Resultado empeora 6 puntos.
# Con un factor equivocado, convertir es peor que no convertir.
#   PARA ENCENDERLA hace falta el factor MEDIDO, no puesto a ojo: la
# distribucion de las sumas de HR y SB de los bloques 'alineacion_*' de las
# fichas en ruta de temporada, que es la escala sobre la que se escribieron
# 70/90/100 y 40/50. Con eso el numero sale solo y esta linea pasa a True.
PROY_HR_BR_A_TEMPORADA = False

# Roles de alta palanca. SUSTITUYEN al "top-3 por EFE" del agregado clasico,
# que era una aproximacion: el mejor EFE del cuerpo a veces es un brazo de
# relleno con 3 entradas. Aqui el tramo que decide viene declarado.
PROY_ROLES_PALANCA = ("SU", "CL", "CC")

# Roles que NO son bullpen: se descartan del agregado. Son tres y no uno porque
# la ficha del OPENER trae dos filas de rotacion —el abridor nominal, que lanza
# una entrada, y el "primary pitcher" que lanza cinco detras—. Contar al primary
# como relevista mete 5 entradas de abridor dentro del pen y le hunde la EFE.
# ESTE ES EL CASO QUE LA HEURISTICA DE IP NUNCA PUDO RESOLVER: por umbral de
# entradas de temporada el opener parece un relevista (lo es el resto del ano) y
# el primary parece lo que sea que diga su acumulado. Con el rol declarado, los
# dos salen del pen sin ambiguedad.
PROY_ROLES_ROTACION = ("SP", "OP", "PP")
PROY_ROL_ABRIDOR   = "SP"

# --- Anclas de la ruta "anclas_proy". MEDIDAS sobre 14 lados (7 fichas con
# --- proyeccion: F4 G4 H4 I4 J4 K4 L4). Ancla = MEDIANA observada, amplitud =
# --- DOS SIGMAS, mismo metodo que IAB/IOF/IPEN clasicos. Los pesos se heredan
# --- de las tablas de temporada sin retocar: lo que se recalibra aqui es la
# --- ESCALA, no el reparto de importancia, y mezclar las dos cosas en un solo
# --- cambio haria imposible saber cual de las dos movio el indice.
#
# QUE CAMBIO RESPECTO DE LAS ANCLAS A OJO. El error dominante era de AMPLITUD,
# no de ancla: casi todas las puse el doble o el triple de anchas de lo que la
# dispersion real pide, y eso aplasta el indice contra el 50. rcorr era el caso
# extremo —.090 frente a los .043 medidos, con los 14 lados en .331-.413—: con
# aquella amplitud la metrica era practicamente una constante.
#
# CUANDO VOLVER A MEDIRLAS. 14 lados fijan bien las MEDIANAS (se movieron menos
# del 3% entre n=6 y n=14) pero las AMPLITUDES siguieron creciendo con cada
# ficha, senal de que las colas aun no se han visto. Conviene rehacerlas al
# llegar a ~30 lados. El script es una mediana y un pstdev sobre _agg_*_proj.
#              clave        etiqueta        ancla  amplitud  peso  bajo_mejor
IPEN_METRICAS_PROY = (
    ("top3",      "EFE palanca",   3.510,  1.124,  0.30,  True),
    ("era",       "EFE bullpen",   3.840,  0.971,  0.25,  True),
    ("whip",      "WHIP bullpen",  1.345,  0.211,  0.05,  True),
    ("kbb",       "K/BB",          2.345,  0.804,  0.20,  False),
    ("pct_elite", "% IP fiable",  46.300, 53.090,  0.20,  False),
)
IOF_METRICAS_PROY = (
    ("ops",   "OPS ponderado",  0.737,  0.098,  0.30,  False),
    ("hr",    "HR/juego",       1.190,  0.501,  0.25,  False),
    ("rcorr", "R por corredor", 0.367,  0.045,  0.20,  False),
    ("kbb",   "K/BB ofensiva",  2.470,  1.117,  0.15,  True),
    ("br",    "SB/juego",       0.730,  0.397,  0.10,  False),
)

# UMBRAL DE BRAZO FIABLE EN PROYECCION. El clasico IPEN_EFE_ELITE = 3.50 esta
# calibrado sobre EFE de temporada, que son valores CRUDOS con colas largas: un
# relevista real baja de 2.00 sin dificultad. Una proyeccion viene regresada a
# la media y casi nunca baja de 2.70, asi que un corte en 3.50 funciona como un
# INTERRUPTOR y no como un umbral. Medido sobre los 14 lados, la cuota de IP
# fiable con corte 3.50 daba mediana 28.4 con 2 sigma de 41.2 —una dispersion
# MAYOR que su propia mediana, CV 0.73, con cuatro cuerpos en 0.0 y uno en
# 75.0—: la metrica no separaba bullpens, separaba si un brazo cruzaba la raya.
# Con el corte en 4.00 el CV baja a 0.435 y desaparecen los ceros (min 10.8).
# Se movio el UMBRAL y no el peso a proposito: el peso es una decision sobre
# cuanto importa la profundidad del cuerpo, y esa no ha cambiado.
#   Tambien se probo la dispersion por tercios (CV 0.418, algo mejor) y se
#   descarto: mide otra cosa —lo desigual que es el cuerpo— y su direccion es
#   ambigua, porque un pen con tres brazos buenos y cinco malos puntua alto sin
#   que eso sea mejor ni peor. Cambiar la metrica es mas caro que moverle el
#   corte, y la ganancia no lo pagaba.
PROY_EFE_ELITE = 3.70

# TECHO DE SIGMA PARA ALINEACION BAJA — SOLO EN LA RUTA DE PROYECCION.
# ALIN_FILTRO_SD dice, en escala de temporada, que la celda mala es "Baja Y
# sigma BAJA": con poca dispersion el modelo aprieta el pick contra la linea y
# es cuando se le escapa. MEDIDO SOBRE LA ESCALA PROYECTADA LA CELDA MALA ES LA
# CONTRARIA, y no por poco:
#       Baja Y sigma >= 4.0   ->  1/7   14.3%
#       Baja Y sigma <  4.0   ->  3/5   60.0%
#       Alta (cualquier sigma) -> 4/4  100.0%
# El corte por ABAJO no separa nada aqui: barrer 3.0, 3.4 o 3.8 deja el conjunto
# clavado en 50%. Por eso este umbral se ANADE al de temporada en vez de
# sustituirlo — son dos cortes distintos sobre la misma variable y cada uno
# gobierna su escala.
#   POR QUE TIENE SENTIDO QUE SE INVIERTA. La banda del PIC proyectado se
#   construye con el reparto de entradas por brazo, no con el 41% fijo de liga.
#   Cuando los abridores son erraticos esa banda se ensancha y el pick que se
#   APOYA en ella (Baja) hereda una banda ancha y sesgada, que es justo el peor
#   sitio donde apoyarse. En temporada la banda no reacciona a la sigma, asi que
#   el efecto no existe y manda el mecanismo contrario.
#   LO QUE NO ESTA: n = 12 picks Baja, 7 de un lado y 5 del otro. La direccion es
#   clara y el mecanismo se sostiene, pero el NUMERO 4.0 no esta fino. Revisar al
#   llegar a ~25 picks Baja antes de darlo por bueno.
# REFUTADO FUERA DE MUESTRA — DESACTIVADO. Se calibro sobre 28 fichas, donde la
# celda "Alineacion Baja Y sigma >= 4.0" media 1/7 entre los picks publicados
# (2/7 entre los latentes). Con las 8 fichas siguientes, que NO participaron en
# la calibracion, esa misma celda salio 2/3 — MEJOR que la base del conjunto.
#       viejas (calibracion)   2/7  28.6%
#       nuevas (fuera de m.)   2/3  66.7%
# Vetarla dejaba el motor en 11/22 (50.0%) frente a 15/32 (46.9%) publicandolo
# todo: un punto y medio a cambio de callar 10 picks, 4 de ellos aciertos. Eso
# no es un filtro, es ruido con forma de regla.
#   LA LECCION, que vale mas que la constante: el 69.2% que este techo mostraba
#   se midio sobre las mismas fichas que eligieron el umbral. La meseta
#   3.60-4.00 parecia una defensa contra el sobreajuste y NO lo era: una meseta
#   sobre datos que ya viste no dice nada sobre datos que no has visto.
# Se deja el codigo y la constante en None para poder reactivarla si con mas
# fichas la celda vuelve a separar. Poner un numero la reactiva.
PROY_ALIN_SD_TECHO = None


def _proy_activa():
    """True si la capa de proyeccion debe usarse cuando haya datos."""
    return PROY_MODO in ("convertido", "anclas_proy")


def _agg_bullpen_proj(rows, legacy=None):
    """
    Agrega un cuerpo de relevo desde la tabla PROYECTADA por partido:
        (nombre, rol, W, L, SV, HLD, IP, Outs, BF, H, HR, BB, K, R, ER, EFE)

    Devuelve el MISMO dict que _agg_bullpen —mismas claves, mismos rangos— para
    que _lado_cpen, _efe_efectiva, _whip_efectivo e indice_bullpen sigan
    funcionando sin tocarlos. Lo que cambia es de donde salen los numeros:

      · El abridor se descarta por su ROL, no por su nombre.
      · 'top3' pasa a ser la EFE del tramo de ALTA PALANCA (setup + cerrador o
        comite), ponderada por las entradas previstas de cada uno. Si la ficha
        no marca esos roles, cae al top-3 por EFE de siempre para no perder la
        metrica de mas peso del IPEN.
      · 'ip' son las entradas que el pen cubre ESTA NOCHE, no las de la
        temporada. Es un numero util —el reparto real de carga— pero de otra
        escala, asi que el encogimiento por muestra NO puede leerlo.
      · 'ip_evid' lleva las IP de temporada de la tabla cruda, cuando la ficha
        aun las trae, y es lo que mide el encogimiento. Asi lo unico que cambia
        respecto de mlb.py es el INPUT de las tasas, no la penalizacion por
        muestra: sin esto el IPEN subiria solo por dejar de encogerse y la
        comparacion no diria nada.

    'legacy' es la lista cruda (nombre, EFE, IL, H, BB, K) del mismo lado, si
    esta. Solo se usa para ip_evid.
    """
    if not rows:
        return None

    pen = []
    for r in rows:
        if not r or len(r) < 16:
            continue
        if str(r[1]).strip().upper() in PROY_ROLES_ROTACION:
            continue
        if not r[6]:            # sin entradas previstas no participa
            continue
        pen.append(r)
    if not pen:
        return None

    ip_tot = sum(float(r[6]) for r in pen)
    if ip_tot <= 0:
        return None
    er = sum(float(r[14]) for r in pen)
    h  = sum(float(r[9]) for r in pen)
    bb = sum(float(r[11]) for r in pen)
    k  = sum(float(r[12]) for r in pen)
    eras = [float(r[15]) for r in pen]

    # --- Tramo de ALTA PALANCA por rol declarado ---
    pal = [r for r in pen
           if str(r[1]).strip().upper() in PROY_ROLES_PALANCA]
    if not pal:
        # Sin roles marcados: mismo proxy que el agregado clasico.
        pal = sorted(pen, key=lambda r: float(r[15]))[:3]
    ip_pal = sum(float(r[6]) for r in pal)
    top3 = (round(sum(float(r[15]) * float(r[6]) for r in pal) / ip_pal, 2)
            if ip_pal else None)

    ip_elite = sum(float(r[6]) for r in pen
                   if float(r[15]) <= PROY_EFE_ELITE)

    ip_evid = None
    if legacy:
        _v = [x for x in legacy
              if x and len(x) >= 6 and x[1] is not None and _ip(x[2]) > 0]
        if _v:
            ip_evid = round(sum(_ip(x[2]) for x in _v
                                if _ip(x[2]) < UMB_IP_ROTACION), 1) or None

    return {
        "n": len(pen),
        "ip": round(ip_tot, 2),
        "ip_evid": ip_evid,
        "era": round(er * 9.0 / ip_tot, 2),
        "whip": round((h + bb) / ip_tot, 2),
        "k9": round(k * 9.0 / ip_tot, 2),
        "bb9": round(bb * 9.0 / ip_tot, 2),
        "kbb": round(k / bb, 2) if bb else None,
        "top3": top3,
        "pct_elite": round(100.0 * ip_elite / ip_tot, 1),
        "sigma_era": (round(varianza(eras) ** 0.5, 2) if len(eras) >= 3
                      else None),
        # El rol viene declarado: no hay rotacion que filtrar ni filtro que
        # pueda fallar. Nunca encoge por este motivo, y es correcto.
        "filtrado": True,
        "proy": True,
        # Reparto de carga PREVISTO. Hasta ahora el modelo lo estimaba con el
        # 41% de liga en _efe_efectiva; aqui es dato.
        "ip_pal": round(ip_pal, 2),
        "n_pal": len(pal),
    }


def _agg_rotacion_proj(rows):
    """
    Agrega las filas de ROTACION (SP/OP/PP) de la tabla proyectada.

    PARA QUE SIRVE. El motor necesita saber cuantas entradas cubre el abridor,
    porque de ese reparto salen la EFE efectiva del staff, el WHIP efectivo y la
    cuota de relevo. Hasta ahora lo ESTIMABA con la cascada de _ip_prevista:
    media de las ultimas salidas, si no IP/G de temporada, si no el limite de
    pitcheos entre 16.5, si no 5.0 por defecto. Cuatro aproximaciones en fila.
    La proyeccion trae ese numero directamente.

    Y RESUELVE EL OPENER, que la cascada no podia. En una ficha de opener el
    abridor nominal lanza UNA entrada y el primary lanza cinco detras. Estimar
    la carga desde el registro del opener da ~1 entrada de rotacion y manda las
    ocho restantes al bullpen, que es falso: la rotacion cubre seis. Sumando las
    filas SP+OP+PP sale la carga real sin caso especial.

    Devuelve None sin filas de rotacion. Con ellas:
      ip     entradas que cubre la rotacion esta noche
      era    EFE de la rotacion, ponderada por entradas (ER*9/IP)
      whip   WHIP de la rotacion, (H+BB)/IP
      n      cuantas filas la componen (2 en una ficha de opener, 1 normal)
    """
    if not rows:
        return None
    rot = [r for r in rows
           if r and len(r) >= 16 and r[6]
           and str(r[1]).strip().upper() in PROY_ROLES_ROTACION]
    if not rot:
        return None
    ip = sum(float(r[6]) for r in rot)
    if ip <= 0:
        return None
    return {"ip": round(ip, 2),
            "era": round(sum(float(r[14]) for r in rot) * 9.0 / ip, 2),
            "whip": round(sum(float(r[9]) + float(r[11]) for r in rot) / ip, 3),
            "n": len(rot)}


def _agg_alineacion_proj(ali):
    """
    Agrega una alineacion desde la tabla PROYECTADA por partido:
        (orden, PA, AB, H, 1B, 2B, 3B, HR, RBI, R, BB, K, SB, CS,
         AVG, OBP, SLG)

    Devuelve (hr, ops, br, n, kbb, rcorr) — las cuatro primeras en la misma
    forma que _agg_alineacion, mas las dos que el IOF sacaba del bloque
    "proyeccion" agregado y que aqui salen del desglose por bateador.

    LAS TRES DIFERENCIAS DE FONDO con _agg_alineacion:
      · OPS PONDERADO POR TURNOS. El clasico promedia los nueve OPS por igual;
        el primero del orden ve ~1.3 PA mas por partido que el noveno, asi que
        pesarlos igual infla la cola del lineup. Aqui se pondera por PA
        previstas. Se reconstruye como OBP+SLG, que es la definicion.
      · HR Y BR NO SE ESCALAN A NUEVE HUECOS, se sacan de las PA reales: la
        proyeccion no trae filas de relleno, trae el lineup que va a jugar.
      · rcorr se calcula con los corredores QUE CREA ESTE LINEUP (H+BB propios)
        en vez de con los que concede el staff rival. El clasico usaba el
        espejo de la proyeccion agregada porque no tenia otra cosa; teniendo el
        desglose propio, el espejo sobra y deja de arrastrar al rival dentro de
        una metrica que pretende medir a un solo equipo.
    """
    if not ali:
        return 0, 0.0, 0, 0, None, None
    reales = [b for b in ali if b and len(b) >= 17 and b[1]]
    if not reales:
        return 0, 0.0, 0, 0, None, None

    pa  = sum(float(b[1]) for b in reales)
    hr  = sum(float(b[7]) for b in reales)
    sb  = sum(float(b[12]) for b in reales)
    bb  = sum(float(b[10]) for b in reales)
    k   = sum(float(b[11]) for b in reales)
    h   = sum(float(b[3]) for b in reales)
    r   = sum(float(b[9]) for b in reales)

    ops = round(sum(float(b[1]) * (float(b[15]) + float(b[16]))
                    for b in reales) / pa, 3) if pa else 0.0
    kbb = round(k / bb, 2) if bb else None
    cor = h + bb
    rcorr = round(r / cor, 3) if cor else None

    if PROY_MODO == "anclas_proy":
        # Escala natural: HR y SB POR PARTIDO, contra IOF_METRICAS_PROY.
        return (round(hr, 2), ops, round(sb, 2), len(reales), kbb, rcorr)
    # Ruta "convertido": equivalente de temporada, que es la escala de las
    # anclas medidas de IOF_METRICAS.
    return (int(round(hr * PROY_G_TEMP)), ops, int(round(sb * PROY_G_TEMP)),
            len(reales), kbb, rcorr)


def _ip_beisbol(x):
    """
    Entradas en notacion de beisbol -> entradas decimales.
    El .1 y el .2 de una linea de box score son TERCIOS de entrada, no decimas:
    6.1 son 6 entradas y un tercio (6.333), 6.2 son 6 y dos tercios (6.667).
    Tratarlos como decimales subestima las entradas y por tanto infla toda EFE
    que se calcule sobre ellas.
    """
    if x is None:
        return 0.0
    x = float(x)
    ent = int(x)
    tercios = int(round((x - ent) * 10))
    if tercios not in (0, 1, 2):
        # Fila mal copiada (un .3 o mas no existe en notacion de beisbol). Se
        # respeta el entero y se descarta la fraccion antes que inventar.
        tercios = 0
    return round(ent + tercios / 3.0, 4)


def _registro9(p):
    """
    Deriva la curva reciente de un abridor desde su registro de ultimas salidas.

    Sustituye a los tres campos que se leian del oscilador de ZCode contando
    pixeles (efe_rango, efe_rango_reciente, efe_hace_5/10). La ficha trae ahora
    'ultimas9': una lista de la salida MAS RECIENTE a la mas antigua, con las
    columnas tal como aparecen en la tabla:

        (ip, er, h, bb, hr, efe_acum)

    'efe_acum' es la columna ERA del registro —la EFE de temporada DESPUES de esa
    salida—, que es la misma curva que dibujaba el oscilador, pero en texto.

    Devuelve None si no hay registro: todo lo que consume esto cae entonces a su
    comportamiento sin dato, no a un cero.

    Claves devueltas:
      efe9     EFE del tramo, ER*9/IP. Ponderada por entradas POR CONSTRUCCION,
               que es la unica forma correcta de agregarla: promediar las EFE de
               cada salida daria el mismo peso a una de 0.2 entradas que a una
               de 6.
      sigma    Dispersion de la EFE por salida, ponderada por entradas, dividida
               por REG_SIGMA_ESCALA para llevarla a la escala de la curva
               acumulada —que es donde estan calibrados los umbrales— y topada
               despues en REG_SIGMA_TOPE. Es la que consume el modelo.
      sigma_cruda  La dispersion por salida sin escalar ni topar. No la consume
               nadie: esta para poder auditar cuanto han intervenido las dos
               correcciones.
      actual   Ultimo valor de la columna acumulada: el NIVEL de ese abridor
               segun la propia serie. Es contra este que se votan banda y deriva,
               no contra la EFE de la tarjeta: las dos se parecen pero no salen
               del mismo calculo —Lauer marca 4.90 en tarjeta y 4.67 en la serie,
               Lynch 2.50 y 2.88— y comparar magnitudes de origen distinto es el
               defecto que se le achacaba al oscilador. Dentro de la serie el
               desfase se cancela solo.
      banda    (min, max) de la columna acumulada SIN la salida mas reciente. Se
               excluye a proposito: si el valor a juzgar entrase en su propia
               banda estaria dentro por construccion y no podria contradecirla
               nunca. Con la banda de lo ANTERIOR, un nivel que se sale de ella
               es un cambio de nivel real, que es lo que el voto quiere detectar.
      hace_5   Valor de la columna acumulada 5 salidas atras.
      hace_9   El mas antiguo del registro.
      ip_media Entradas por salida. Mejor fuente que IP/G de temporada para
               proyectar profundidad: mide lo que hace AHORA.
      whip9    (H + BB) / IP del tramo.
      hr9      HR * 9 / IP del tramo.
      n        Salidas efectivamente leidas.
      ip_total Entradas del tramo. Es el tamaño de muestra, y hace falta para
               saber cuanto pesa lo anterior.
    """
    if not p:
        return None
    filas = p.get("ultimas9")
    if not filas:
        return None
    limpias = []
    for f in filas:
        if not f or len(f) < 6:
            continue
        ip = _ip_beisbol(f[0])
        if ip <= 0:
            # Una salida de 0 entradas no puede aportar EFE (division por cero)
            # ni dispersion. Sus carreras se pierden; es preferible a inventar.
            continue
        limpias.append((ip, float(f[1]), float(f[2]), float(f[3]),
                        float(f[4]), float(f[5])))
    if not limpias:
        return None
    ip_total = sum(r[0] for r in limpias)
    if ip_total <= 0:
        return None
    er = sum(r[1] for r in limpias)
    h  = sum(r[2] for r in limpias)
    bb = sum(r[3] for r in limpias)
    hr = sum(r[4] for r in limpias)
    efe9 = er * 9.0 / ip_total
    # Varianza de la EFE por salida, ponderada por las entradas de cada una.
    var = sum(ip * ((e * 9.0 / ip) - efe9) ** 2 for ip, e, _, _, _, _ in limpias)
    sigma_cruda = (var / ip_total) ** 0.5
    acum = [r[5] for r in limpias]
    previos = acum[1:]
    return {
        "actual": acum[0],
        "efe9": round(efe9, 2),
        "sigma": round(min(sigma_cruda / REG_SIGMA_ESCALA, REG_SIGMA_TOPE), 2),
        "sigma_cruda": round(sigma_cruda, 2),
        "banda": ((round(min(previos), 2), round(max(previos), 2))
                  if len(previos) >= 2 else None),
        "hace_5": acum[5] if len(acum) > 5 else None,
        "hace_9": acum[-1],
        "ip_media": round(ip_total / len(limpias), 2),
        "whip9": round((h + bb) / ip_total, 3),
        "hr9": round(hr * 9.0 / ip_total, 2),
        "n": len(limpias),
        "ip_total": round(ip_total, 2),
    }


def _disp_efe(p, reg=None):
    """
    σ de la curva de EFE de un abridor. Cascada de fuentes:
      1) "efe_sigma" en la ficha — override manual, manda sobre todo.
      2) el REGISTRO de ultimas salidas, ya escalado y topado. Es la σ de verdad:
         se calcula sobre las EFE de cada salida, no estimada desde el ancho de
         una banda.
      3) el ancho de "efe_rango_reciente" / "efe_rango", si la ficha todavia es
         del formato antiguo. Respaldo de migracion.
    Sin ninguna, 0.0 -> umbrales de diferencia de EFE sin cambio.
    """
    if not p:
        return 0.0
    if p.get("efe_sigma"):
        return float(p["efe_sigma"])
    if reg is None:
        reg = _registro9(p)
    if reg:
        return reg["sigma"]
    for clave in ("efe_rango_reciente", "efe_rango"):
        rango = p.get(clave)
        if rango and len(rango) == 2 and rango[1] > rango[0]:
            return round((rango[1] - rango[0]) / DISP_RANGO_A_SIGMA, 2)
    return 0.0


def _rango_ok(r):
    return bool(r) and len(r) == 2 and r[1] > r[0]


def oscilacion_efe(p, reg=None):
    """
    OSCILACIÓN DE EFE de un abridor: Baja · Neutra · Alta.

    No es una nota del lanzador ni una medida de confianza: es el veredicto de la
    CURVA sobre su propio escalar EFE. Baja = la curva sostiene la EFE. Alta = la
    curva la desmiente.

    La EFE que se juzga sigue siendo la de TEMPORADA. Lo que cambia respecto a la
    version anterior es de donde sale la curva contra la que se la compara: antes
    del oscilador de ZCode leido a ojo, ahora de la columna de EFE acumulada del
    registro de ultimas salidas. Es la misma magnitud, exacta.

    QUE SE JUZGA. Con registro, el numero sometido a los tres votos es el ULTIMO
    VALOR DE LA SERIE, no la EFE de la tarjeta. Las dos se parecen pero no salen
    del mismo calculo —Lauer marca 4.90 en tarjeta y 4.67 en la serie, Lynch 2.50
    y 2.88— y someter una a los votos de la otra reintroduce el defecto que tenia
    el oscilador: comparar magnitudes de origen distinto. Dentro de la serie el
    desfase se cancela. La EFE de temporada NO pierde su papel: sigue siendo la
    que mandan todos los calculos del modelo, y sigue siendo la que se corrige en
    el bloque de sesgo de mas abajo.

    Se vota con los TRES momentos de esa curva:
      1) banda del registro — recorrido de la EFE acumulada en las salidas
         ANTERIORES. CONFIRMA si el nivel cae dentro y cerca del centro;
         CONTRADICE si cae fuera o pegado a un borde.
      2) hace_5   — CONFIRMA si el nivel apenas se ha movido desde ahi.
      3) hace_9   — igual, sobre la ventana larga (era hace_10 con el oscilador).
    >= 2 confirmaciones -> Baja · >= 2 contradicciones -> Alta · resto -> Neutra.

    ANCLAJE (regla dura): la banda debe formar parte de la mayoria. Para Baja
    hacen falta banda que confirme MÁS al menos uno de los dos puntos de deriva;
    para Alta, banda que contradiga MÁS al menos uno. Los puntos de deriva son
    fotos de un instante y pueden coincidir por azar; la banda es donde vive el
    abridor. Sin banda no hay veredicto: Neutra.

    Devuelve {nivel, confirman, contradicen, votos, efe_rep, sesgo, direccion,
    lectura} o None sin datos.
    """
    if not p or not p.get("efe"):
        return None
    if reg is None:
        reg = _registro9(p)
    if reg:
        rec = reg["banda"]
        _h5, _h9 = reg["hace_5"], reg["hace_9"]
        _nivel = reg["actual"]
    else:
        # Ficha en formato antiguo: se sigue leyendo del oscilador. Respaldo de
        # migracion, se retira cuando los 15 ejecutores lleven registro.
        if not _rango_ok(p.get("efe_rango")):
            return None
        rec = p.get("efe_rango_reciente")
        _h5, _h9 = p.get("efe_hace_5"), p.get("efe_hace_10")
        _nivel = None
    efe = float(p["efe"])
    # Sin registro no hay serie propia y se juzga la EFE de temporada, como antes.
    if _nivel is None:
        _nivel = efe
    _nivel = float(_nivel)
    votos = []

    # ---- VOTO 1: banda reciente (ancla) ----
    if _rango_ok(rec):
        b_lo, b_hi = float(rec[0]), float(rec[1])
        ancho = b_hi - b_lo
        centro = (b_hi + b_lo) / 2.0
        # Posición: 0 en el centro de la banda, 1 en cualquiera de los bordes.
        # Fuera de la banda se pasa de 1 y contradice sin discusión.
        borde = abs(_nivel - centro) / (ancho / 2.0) if ancho else 0.0
        if borde <= OSC_BORDE_CONFIRMA:
            v_banda = "confirma"
        elif borde >= OSC_BORDE_CONTRADICE:
            v_banda = "contradice"
        else:
            v_banda = "neutro"
        votos.append(("banda {:.2f}-{:.2f}".format(b_lo, b_hi), v_banda,
                      "nivel {:.2f} al {:.0f}% del borde".format(
                          _nivel, min(borde, 1.5) * 100)))
    else:
        b_lo = b_hi = centro = None
        v_banda = None
        votos.append(("banda reciente", "ausente", "sin dato"))

    # ---- VOTOS 2 y 3: los dos puntos de deriva ----
    for val, et in ((_h5, "hace 5"), (_h9, "hace 9")):
        if not val:
            votos.append((et, "ausente", "sin dato"))
            continue
        d = abs(_nivel - float(val))
        if d <= OSC_DERIVA_CONFIRMA:
            v = "confirma"
        elif d >= OSC_DERIVA_CONTRADICE:
            v = "contradice"
        else:
            v = "neutro"
        votos.append((et, v, "{:+.2f}".format(float(val) - _nivel)))

    confirman  = sum(1 for _, v, _ in votos if v == "confirma")
    contradicen = sum(1 for _, v, _ in votos if v == "contradice")
    # Recuento SOBRE LOS PUNTOS DE DERIVA, para la regla de anclaje: la banda no
    # puede formar mayoría sola.
    der_conf = sum(1 for n, v, _ in votos if v == "confirma" and n != votos[0][0])
    der_cont = sum(1 for n, v, _ in votos if v == "contradice" and n != votos[0][0])

    if v_banda == "confirma" and der_conf >= 1:
        nivel = "Baja"
    elif v_banda == "contradice" and der_cont >= 1:
        nivel = "Alta"
    else:
        nivel = "Neutra"

    # ---- SESGO: hacia dónde falla la EFE cuando la oscilación es Alta ----
    # El ANCLA es el FIP si la ficha lo trae: es la estimación del nivel real del
    # abridor quitando defensa y secuencia, y por tanto un punto de reversión
    # mucho mejor que el centro de una banda, que solo describe dónde ha estado.
    # Sin FIP se revierte al centro de la banda reciente, como antes.
    ancla = float(p["fip"]) if p.get("fip") else centro
    if ancla is None:
        efe_rep, sesgo, direccion = None, None, "Indeterminado"
        motivo_sesgo = "sin banda reciente ni FIP"
    else:
        h5, h10 = _h5, _h9
        if h5 and h10:
            # Coherencia de la deriva: se mide sobre la MISMA serie de la que
            # salen los dos puntos, por el mismo motivo que los votos.
            coherente = (_nivel - float(h5)) * (float(h5) - float(h10)) > 0
            peso_mom = CEFE_MOM_COHERENTE if coherente else CEFE_MOM_SUELTA
            motivo_sesgo = "deriva {}".format("coherente" if coherente else "suelta")
        else:
            peso_mom = CEFE_MOM_SUELTA
            motivo_sesgo = "sin deriva medible"
        # Crédito peso_mom a la lectura actual, el resto revierte al ancla.
        efe_rep = round(efe + (ancla - efe) * (1.0 - peso_mom), 2)
        sesgo = round(efe_rep - efe, 2)
        if abs(sesgo) < CEFE_SESGO_MIN:
            direccion = "Estable"
        elif sesgo > 0:
            direccion = "Al alza"
        else:
            direccion = "A la baja"

    if _efe_fuera_rango(p):
        lectura = "EFE fuera de su propia curva"
    elif nivel == "Baja":
        lectura = "la curva sostiene la EFE"
    elif nivel == "Alta":
        lectura = "la curva desmiente la EFE: oscila {} (~{:.2f}, {:+.2f})".format(
            direccion.lower(), efe_rep, sesgo)
    elif direccion == "Indeterminado":
        lectura = "sin banda reciente: oscilacion no determinable"
    else:
        lectura = "la curva ni sostiene ni desmiente la EFE"

    # Línea corta para [4]: la banda reciente y qué hace la EFE dentro de ella.
    _bnd = "{:.2f}-{:.2f}".format(b_lo, b_hi) if centro is not None else "N/D"
    if centro is None:
        _txt = "EFE sin banda reciente"
    elif nivel == "Baja":
        _txt = "EFE curva sostienible"
    elif nivel == "Alta":
        _txt = "EFE oscila {} (~{:.2f})".format(direccion.lower(), efe_rep)
    else:
        _txt = "EFE oscilacion neutra"
    salida = "[{}] {}".format(_bnd, _txt)

    return {"salida": salida,
            "nivel": nivel, "confirman": confirman, "contradicen": contradicen,
            "votos": votos, "efe": efe, "efe_rep": efe_rep, "sesgo": sesgo,
            "direccion": direccion, "motivo_sesgo": motivo_sesgo if centro is not None else "",
            "lectura": lectura}


def _efe_fuera_rango(p, reg=None):
    """
    True si la EFE de temporada cae fuera de su propia curva. Los dos datos salen
    de la MISMA serie —la columna de EFE acumulada del registro es esa EFE de
    temporada en cada fecha—, asi que quedar fuera es imposible salvo que algo
    este roto: filas de otro lanzador, columnas mal copiadas, o una tarjeta y un
    registro de fechas distintas. No es incertidumbre de modelo, es integridad, y
    por eso no se pondera por entradas.

    Con registro la banda de referencia es la del propio registro. Sin el, se
    sigue leyendo "efe_rango" del formato antiguo. Una banda degenerada (un solo
    valor) no puede juzgar nada y devuelve False.
    """
    if not p:
        return False
    efe = p.get("efe")
    if not efe:
        return False
    if reg is None:
        reg = _registro9(p)
    rango = reg["banda"] if reg else p.get("efe_rango")
    if not rango or len(rango) != 2 or rango[1] <= rango[0]:
        return False
    return not (rango[0] <= efe <= rango[1])


def _ip_abridor(lim):
    """Entradas previstas a partir del límite de pitcheos. Vía de respaldo:
    solo se usa cuando la ficha no trae IP y G."""
    if not lim:
        return IP_ABRIDOR_DEFECTO
    return round(min(IP_MAX_ABRIDOR, lim / PITCHES_POR_ENTRADA), 2)


def _ip_prevista(p, reg=None):
    """
    Entradas que se espera que cubra el abridor. Cascada de fuentes, de la más
    fiable a la menos:
      1) IP media de las ULTIMAS SALIDAS — lo que hace AHORA. Va por delante del
         acumulado de temporada porque la profundidad de un abridor cambia dentro
         del año: vuelve de lesion, le acortan la cuerda, pasa al bullpen. Un
         promedio de 20 aperturas arrastra un rol que quiza ya no tiene.
      2) IP / G de la ficha — su acumulado de temporada.
      3) límite de pitcheos / 16.5 — una proyección, no una medida.
      4) el defecto de 5.0.
    Un abridor con parte de lesión ('estado' no vacío) no puede proyectarse a su
    profundidad habitual: se le aplica un tope.
    """
    if not p:
        return IP_ABRIDOR_DEFECTO
    if reg is None:
        reg = _registro9(p)
    ip, g = p.get("ip"), p.get("g")
    if reg and reg["ip_media"]:
        base = reg["ip_media"]
    elif ip and g:
        base = ip / float(g)
    elif p.get("limite_pitches"):
        base = p["limite_pitches"] / PITCHES_POR_ENTRADA
    else:
        base = IP_ABRIDOR_DEFECTO
    base = min(IP_MAX_ABRIDOR, base)
    if p.get("estado"):
        base = min(base, IP_TOPE_LESION)
    return round(base, 2)


def _efe_efectiva(efe_ab, ip_ab, pen):
    """
    EFE esperada del STAFF sobre 9 entradas: mezcla la del abridor con la del
    bullpen según cuántas entradas cubre cada uno. Sin datos de pen devuelve la
    del abridor tal cual. Es el arreglo del caso 'opener': una EFE de abridor de
    7.17 pesa ~1 entrada, no 9.
    """
    if not efe_ab:
        return None
    if pen is None:
        return round(efe_ab, 2)
    ip_rel = max(0.0, 9.0 - ip_ab)
    return round((efe_ab * ip_ab + pen["era"] * ip_rel) / 9.0, 2)


def _ge_opt(v, thr):
    """v >= thr, con AUSENCIA de dato (None) resuelta como NO cumple."""
    return v is not None and v >= thr


def _le_opt(v, thr):
    """v <= thr, con AUSENCIA de dato (None) resuelta como NO cumple.

    Es la mitad importante: sin esta guarda, un abridor sin EFE se leía como
    EFE 0.00 y aprobaba TODOS los triggers Under (<= 3.50, <= 3.00) por falta de
    datos, empujando al Under cualquier partido a medio cargar.
    """
    return v is not None and v <= thr


def _whip_efectivo(whip_ab, ip_ab, pen):
    """
    WHIP esperado del STAFF sobre 9 entradas: mezcla el del abridor con el del
    bullpen según cuántas entradas cubre cada uno. Mismo reparto que
    _efe_efectiva, porque el tráfico en bases se acumula igual que las carreras.

    Sin WHIP de abridor devuelve el del bullpen (comportamiento anterior): los
    archivos que aún no cargan ese campo siguen funcionando. Sin bullpen devuelve
    el del abridor. Sin ninguno de los dos, None.
    """
    if not whip_ab:
        return round(pen["whip"], 2) if pen else None
    if pen is None:
        return round(whip_ab, 2)
    ip_rel = max(0.0, 9.0 - ip_ab)
    return round((whip_ab * ip_ab + pen["whip"] * ip_rel) / 9.0, 2)


def lectura_whip(whip_ab, whip_pen):
    """
    Lectura de totales de UN equipo a partir de sus dos WHIP.
      OVER  -> media >= 1.25 y AMBOS >= 1.18
      UNDER -> media <= 1.20 y AMBOS <= 1.30
      resto -> Neutro
    Devuelve (media, veredicto). Sin alguno de los dos datos: (None, "Neutro").
    """
    if not whip_ab or not whip_pen:
        return None, "Neutro"
    m = round((whip_ab + whip_pen) / 2.0, 3)
    if m >= UMB_WHIPM_OVER and min(whip_ab, whip_pen) >= UMB_WHIPM_COH_O:
        return m, "Over"
    if m <= UMB_WHIPM_UNDER and max(whip_ab, whip_pen) <= UMB_WHIPM_COH_U:
        return m, "Under"
    return m, "Neutro"


def direccion_whip(ver_vis, ver_loc):
    """Dirección del partido a partir de las dos lecturas de equipo."""
    lados = {ver_vis, ver_loc}
    if "Over" in lados and "Under" in lados:
        return "Conflicto"
    if "Over" in lados:
        return "Over"
    if "Under" in lados:
        return "Under"
    return "Neutro"


def _platoon_ventaja(mano_bateador, mano_pitcher):
    """True si el bateador tiene ventaja de platoon (mano opuesta al abridor;
    los switch 'S' siempre tienen ventaja)."""
    mb = str(mano_bateador).upper()
    mp = str(mano_pitcher).upper()
    return mb == "S" or (mb in ("L", "R") and mb != mp)


def _bat_valido(b):
    """
    False para las filas de relleno ("R", 0, 0.0, 0) que la extracción añade
    cuando un equipo muestra menos bateadores que las 9 del formato. Promediar
    incluyéndolas hunde el OPS (en un caso real, 0.635 en vez de 0.714) y falsea
    el conteo de platoon, porque la mano por defecto "R" cuenta como ventaja
    frente a un abridor zurdo.
    """
    return not (b[1] == 0 and b[2] == 0 and b[3] == 0)


def _agg_alineacion(ali):
    """
    (HR_total, OPS_medio, BR_total, n_bateadores) de [(mano,HR,OPS,BR), ...].
    Los tres se calculan SOLO sobre los bateadores con datos.

    HR Y BR TAMBIÉN SE ESCALAN, aunque sean sumas y no promedios. El relleno no
    les añade nada —suma cero—, pero por eso mismo una alineación de 8 sale
    sistemáticamente por debajo de una de 9, y estos dos números se usan
    COMPARANDO un equipo con otro: el sesgo de EQUIPO reparte puntos por
    diferencias de 10 y 20 HR, y el IOF los normaliza contra una escala fija. Se
    promedian por bateador presente y se llevan a los 9 huecos del formato, que
    es la misma regla que el OPS. Con la alineación completa no cambia nada.
    """
    if not ali:
        return 0, 0.0, 0, 0
    reales = [b for b in ali if _bat_valido(b)]
    if not reales:
        return 0, 0.0, 0, 0
    k = 9.0 / len(reales)
    hr = int(round(sum(b[1] for b in reales) * k))
    br = int(round(sum(b[3] for b in reales) * k))
    ops = round(sum(b[2] for b in reales) / len(reales), 3)
    return hr, ops, br, len(reales)


# ============================================================
# [3d] IAB — ÍNDICE DE ABRIDOR
# ------------------------------------------------------------
# Un solo número por abridor, 0-100, MÁS ALTO = MEJOR LANZADOR (más supresión de
# carreras). Reúne las diez métricas que la ficha ya trae y que hasta ahora se
# leían sueltas, cada una con su peso.
#
# POR QUÉ UN ÍNDICE Y NO MÁS TRIGGERS. Las diez métricas están correlacionadas
# entre sí y ninguna manda por encima de las demás: un abridor con EFE 2.90 pero
# WHIP reciente de 1.156 y 5.8 entradas por salida no es el mismo objeto que uno
# con la misma EFE, WHIP 0.87 y 6.1 entradas. Leerlas de una en una obliga a
# decidir a ojo cuál pesa hoy; el índice fija ese reparto por escrito.
#
# CÓMO SE NORMALIZA. Cada métrica se convierte a una subnota 0-100 contra un
# ANCLA (el valor de liga) y una AMPLITUD (cuánto hay que separarse del ancla
# para llegar a los extremos):
#     subnota = 50 + 50 * (ancla − valor) / amplitud     [métricas donde
#                                                         bajo es mejor]
#     subnota = 50 + 50 * (valor − ancla) / amplitud     [donde alto es mejor]
# recortada a [0, 100]. Un abridor exactamente de liga saca 50 en esa métrica.
#
# DE DÓNDE SALEN LAS ANCLAS Y LAS AMPLITUDES. Todas están MEDIDAS sobre los 30
# abridores de los ejecutores A-I: el ancla es la MEDIANA observada y la amplitud
# son DOS SIGMAS. Con eso, un abridor mediano de tu propio conjunto saca 50 y las
# colas caen cerca de 0 y 100 sin apelmazarse contra el tope.
#   · La primera versión usó valores "típicos de MLB" a ojo y saturaba el 24% de
#     las subnotas. Los errores gordos estaban en QS% (puse 45, la mediana real
#     es 34.8) y K/9 (puse 8.5, la real es 7.79).
#   · Las tres de FORMA (efe9/whip9/hr9) están calibradas sobre solo 10
#     abridores, los únicos con registro de últimas salidas. Son las anclas menos
#     firmes del bloque.
# SON RELATIVAS A TU CONJUNTO, no a la liga. Conviene volver a medirlas cuando el
# número de fichas crezca; el script que las calcula es una mediana y un pstdev
# sobre _iab_metricas de cada abridor.
#
# DATO AUSENTE. No participa: su peso se reparte entre las que sí están, igual
# que hace _media_validos en el resto del modelo. Un abridor sin FIP no cobra un
# 0 en FIP, se le juzga con las nueve restantes.
#
#            clave        etiqueta      ancla  amplitud  peso   bajo_mejor
IAB_METRICAS = (
    # --- NIVEL DE TEMPORADA (40%) — lo que ha hecho en el año ---
    ("fip",     "FIP",          3.65,   1.96,   0.15,  True),
    ("efe",     "EFE",          3.80,   2.10,   0.10,  True),
    ("whip",    "WHIP",         1.30,   0.31,   0.10,  True),
    ("baa",     "BAA",          0.240,  0.051,  0.05,  True),
    # --- FORMA RECIENTE (25%) — últimas 9 salidas ---
    ("efe9",    "EFE ult9",     4.03,   2.68,   0.10,  True),
    ("whip9",   "WHIP ult9",    1.28,   0.40,   0.10,  True),
    ("hr9",     "HR/9 ult9",    1.06,   1.41,   0.05,  True),
    # --- PROFUNDIDAD (20%) — cuántas entradas quita al bullpen ---
    ("qs_pct",  "QS%",         42.30,  23.14,   0.12,  False),
    ("ip_sal",  "IP/salida",    5.20,   1.26,   0.08,  False),
    # --- DOMINANCIA (15%) — outs que no dependen de la defensa ---
    ("k9",      "K/9",          8.98,   2.62,   0.15,  False),
)
# FIP pesa más que EFE a propósito: es el mismo objeto sin el ruido de la
# defensa. K/9 lleva el peso más alto junto al FIP porque el ponche es el único
# out que no puede convertirse en carrera por un error o una mala secuencia.
# QS% pesa más que IP/salida porque une profundidad Y contención: seis entradas
# concediendo seis carreras no son una quality start.

# --- MODIFICADORES DE FIABILIDAD ---
# No suman ni restan puntos: ENCOGEN la nota hacia 50. Un índice construido
# sobre poca muestra o sobre una curva que se desmiente a sí misma no es un 30
# ni un 70, es un "no se sabe", y 50 es exactamente eso. Misma lógica que la
# capa de calidad de confianza_run: el modelo se penaliza por no saber.
IAB_IP_PLENO    = 100.0   # IP de temporada a partir de las cuales no se encoge
IAB_ENC_MUESTRA = 0.30    # encogimiento máximo por muestra corta
IAB_ENC_OSC_ALTA, IAB_ENC_OSC_NEUTRA = 0.15, 0.05   # curva de EFE que desmiente
IAB_ENC_LESION  = 0.20    # parte de lesión en la ficha
IAB_ENC_TOPE    = 0.60    # encogimiento total máximo
# Bandas de lectura del índice final.
IAB_ALTO, IAB_MEDIO = 65.0, 45.0


def _subnota(v, ancla, amp, bajo_mejor):
    """
    Normaliza una métrica cruda a una subnota 0-100 contra su ancla y amplitud.
    50 = exactamente el ancla. Común al IAB y al IOF.
    """
    if v is None or not amp:
        return None
    bruto = 50.0 + 50.0 * ((ancla - v) if bajo_mejor else (v - ancla)) / amp
    return max(0.0, min(100.0, bruto))


def _ponderar(tabla, vals):
    """
    Promedio ponderado de subnotas sobre una tabla (clave, etiqueta, ancla,
    amplitud, peso, bajo_mejor). Devuelve (bruto, subnotas) con los pesos ya
    RENORMALIZADOS sobre las métricas presentes: un dato ausente no puntúa 0,
    cede su peso al resto. Sin ninguna métrica devuelve (None, []).
    """
    subnotas, suma, peso_tot = [], 0.0, 0.0
    for clave, etq, ancla, amp, peso, bajo_mejor in tabla:
        v = vals.get(clave)
        sub = _subnota(v, ancla, amp, bajo_mejor)
        if sub is None:
            continue
        subnotas.append((etq, v, round(sub, 1), peso))
        suma += sub * peso
        peso_tot += peso
    if not peso_tot:
        return None, []
    return (suma / peso_tot,
            [(e, v, s, round(pe / peso_tot, 3)) for e, v, s, pe in subnotas])


def _iab_metricas(p, reg):
    """
    Extrae de la ficha del abridor las diez magnitudes que consume el IAB.
    Devuelve un dict {clave: valor o None}. Las que la ficha no trae salen None
    y quedan fuera del promedio ponderado.
    """
    if not p:
        return {}
    ip_temp = _ip(str(p.get("ip"))) if p.get("ip") else 0.0
    g = p.get("g") or 0
    k = p.get("k") or 0
    return {
        "fip":    p.get("fip") or None,
        "efe":    p.get("efe") or None,
        "whip":   p.get("whip") or None,
        "baa":    p.get("baa") or None,
        "efe9":   reg["efe9"] if reg else None,
        "whip9":  reg["whip9"] if reg else None,
        "hr9":    reg["hr9"] if reg else None,
        "qs_pct": (round(100.0 * p["qs"] / g, 1) if p.get("qs") and g else None),
        # IP por salida: MEDIA de la de temporada y la de las últimas 9. Usar
        # solo la reciente la hacía frágil a una salida suelta — a Fried, una
        # apertura de 0.2 IP entre nueve le hundía la media a 4.52 frente a sus
        # 5.81 de temporada, y esa métrica pesa un 8%. Con una sola de las dos
        # fuentes se usa esa.
        "ip_sal": _media_validos([
            round(ip_temp / g, 2) if ip_temp and g else None,
            reg["ip_media"] if reg and reg.get("ip_media") else None,
        ]) or None,
        # K/9 de temporada. Activa el campo "k" de la ficha, que hasta ahora se
        # extraía en cada partido sin que lo consumiera nada.
        "k9":     (round(k * 9.0 / ip_temp, 2) if k and ip_temp else None),
        "_ip_temp": ip_temp,
    }


def indice_abridor(p, reg=None, osc=None):
    """
    IAB de un abridor. Devuelve None sin ficha; si no hay ninguna métrica
    legible devuelve el índice neutro con la nota a 50.

    Salida:
      valor    índice final 0-100 tras encoger por fiabilidad
      bruto    índice antes de encoger
      nivel    Alto / Medio / Bajo
      subnotas [(etiqueta, valor_crudo, subnota, peso_efectivo), ...]
      encoge   [(motivo, magnitud), ...]
      n        métricas que participaron
    """
    if not p:
        return None
    vals = _iab_metricas(p, reg)
    if not vals:
        return None

    bruto, subnotas = _ponderar(IAB_METRICAS, vals)
    if bruto is None:
        return {"valor": 50.0, "bruto": 50.0, "nivel": "Medio",
                "subnotas": [], "encoge": [], "n": 0}

    # --- encogimiento por fiabilidad ---
    enc, motivos = 0.0, []
    ip_temp = vals.get("_ip_temp") or 0.0
    if ip_temp < IAB_IP_PLENO:
        e = round(IAB_ENC_MUESTRA * (1.0 - ip_temp / IAB_IP_PLENO), 3)
        enc += e
        motivos.append(("muestra corta ({:.1f} IP)".format(ip_temp), e))
    if osc and osc.get("nivel") == "Alta":
        enc += IAB_ENC_OSC_ALTA
        motivos.append(("oscilacion EFE Alta", IAB_ENC_OSC_ALTA))
    elif osc and osc.get("nivel") == "Neutra":
        enc += IAB_ENC_OSC_NEUTRA
        motivos.append(("oscilacion EFE Neutra", IAB_ENC_OSC_NEUTRA))
    if p.get("estado"):
        enc += IAB_ENC_LESION
        motivos.append(("parte: {}".format(p["estado"]), IAB_ENC_LESION))
    enc = min(enc, IAB_ENC_TOPE)

    valor = 50.0 + (bruto - 50.0) * (1.0 - enc)
    nivel = ("Alto" if valor >= IAB_ALTO
             else "Medio" if valor >= IAB_MEDIO else "Bajo")
    return {"valor": round(valor, 1), "bruto": round(bruto, 1), "nivel": nivel,
            "subnotas": subnotas, "encoge": motivos, "n": len(subnotas)}


# ============================================================
# [3e] IOF — ÍNDICE DE OFENSIVA
# ------------------------------------------------------------
# El gemelo del IAB para el lado que batea. Un número por equipo, 0-100, MÁS
# ALTO = MEJOR OFENSIVA (más producción de carreras). Mismo método: cada métrica
# se normaliza contra un ancla (la MEDIANA de las 18 alineaciones de A-I) con
# una amplitud de DOS SIGMAS, y se promedian con pesos.
#
# QUÉ MIDE. El PODER POTENCIAL del equipo, no lo que ya produjo. Por eso quedan
# fuera las carreras a favor de los últimos 5 y 10 partidos: son resultado, no
# capacidad, y arrastran la secuencia y el pitcheo de los rivales pasados.
# También queda fuera el platoon, que no es una propiedad del equipo sino del
# emparejamiento de esta noche.
#
# LOS TRES EJES:
#   PEGADA      OPS y HR — cuánto daño hace cuando conecta.
#   DISCIPLINA  K/BB — cuántos corredores pone en base sin depender de conectar.
#   CONVERSIÓN  R por corredor — cuánto convierte de lo que crea.
#
# ADVERTENCIA IMPORTANTE. K/BB y R por corredor solo existen en el bloque
# "proyeccion", que hoy está en 5 de las 15 fichas. En las otras 10 el índice se
# calcula solo con OPS, HR y BR —el 65% del peso— y se encoge hacia 50 para
# reflejar que le falta un tercio de la evidencia. Además son magnitudes
# PROYECTADAS por un tercero, no medidas, así que el IOF deja de ser una lectura
# enteramente independiente. Es una decisión consciente, no un descuido.
#
#            clave      etiqueta      ancla   amplitud  peso   bajo_mejor
IOF_METRICAS = (
    # --- PEGADA (55%) ---
    ("ops",   "OPS medio",     0.752,   0.101,   0.30,  False),
    ("hr",    "HR alineacion", 88.5,   36.91,    0.25,  False),
    # --- CONVERSIÓN (20%) ---
    ("rcorr", "R por corredor", 0.378,  0.084,   0.20,  False),
    # --- DISCIPLINA (15%) — MÁS BAJO ES MEJOR ---
    ("kbb",   "K/BB ofensiva",  2.52,   1.090,   0.15,  True),
    # --- VELOCIDAD (10%) ---
    ("br",    "BR alineacion", 62.0,   46.47,    0.10,  False),
)
# OPS lleva el peso mayor porque resume en un número embasarse y pegar fuerte.
# HR va detrás porque es la forma de carrera que no necesita secuencia ni depende
# del rival. R por corredor entra al 20% porque separa al equipo que anota
# porque crea tráfico del que anota porque lo aprovecha. K/BB al 15%: la
# disciplina crea corredores, pero de menor valor esperado que un extrabase. BR
# cierra con el mínimo — robar bases mueve carreras, bastantes menos que el
# resto.
#
# Anclas y amplitudes: mediana y 2σ de las 18 alineaciones de A-I. Las cinco
# métricas tienen cobertura completa en ese conjunto, incluidas K/BB y R por
# corredor: los nueve ejecutores traen bloque de proyección.

# --- ENCOGIMIENTO HACIA 50 ---
# Alineación incompleta: con filas de relleno el OPS se promedia solo sobre los
# bateadores reales, pero HR y BR son SUMAS y quedan infravalorados.
IOF_ENC_BATEADOR = 0.10   # por cada bateador que falta respecto de nueve
# Sin bloque de proyección faltan las dos métricas de conversión y disciplina,
# el 35% del peso. El índice sigue siendo legible pero vale menos.
IOF_ENC_SIN_PRY  = 0.15
IOF_ENC_TOPE     = 0.50
IOF_ALTO, IOF_MEDIO = 60.0, 45.0
# Suelo de ofensiva para PUBLICAR un pick de ganador. Ver el bloque del filtro en
# render. Vale el MAYOR de los dos IOF, no el del equipo predicho.
#   AVISO SOBRE QUÉ MIDE IOF, porque este umbral podría leerse mal. Medido contra
#   las carreras que anota cada equipo (108 equipos-partido), IOF NO predice
#   producción: r = +0.079, y los tramos salen planos y desordenados —Bajo 4.08,
#   Medio 4.82, Alto 4.04 carreras de media—. Este filtro NO dice "batean, luego
#   anotan"; dice, empíricamente, que un pick de ganador sin ninguna ofensiva
#   detrás no se sostiene. El mecanismo está sin explicar y conviene que se note.
GANA_IOF_MIN = 52.0
# Corte del AVISO de ofensiva rival sobre el pick "Gana". No filtra: sólo marca.
# 45 y no 40 porque a 45 el grupo conserva n=68 con +9.4 puntos sobre el mercado,
# mientras que 40 deja n=44; para un aviso que sólo pretende ACUMULAR casos, la
# cobertura vale más que el margen. Ver el bloque del aviso en render().
GANA_IOF_RIVAL_AVISO = 45.0


def indice_ofensiva(ops, hr, br, kbb=None, rcorr=None, n_bat=9,
                    proy=False):
    """
    IOF de una ofensiva. Devuelve None sin ningún dato utilizable.

    Salida idéntica en forma a la de indice_abridor: valor / bruto / nivel /
    subnotas / encoge / n, para que las dos se lean y se impriman igual.
    """
    vals = {"ops": ops or None, "hr": hr or None, "br": br or None,
            "kbb": kbb or None, "rcorr": rcorr or None}
    bruto, subnotas = _ponderar(
        IOF_METRICAS_PROY if (proy and PROY_MODO == "anclas_proy")
        else IOF_METRICAS, vals)
    if bruto is None:
        return None

    enc, motivos = 0.0, []
    faltan = max(0, 9 - (n_bat or 0))
    if faltan:
        e = round(IOF_ENC_BATEADOR * faltan, 3)
        enc += e
        motivos.append(("alineacion incompleta ({} de 9)".format(n_bat), e))
    if kbb is None and rcorr is None:
        enc += IOF_ENC_SIN_PRY
        motivos.append(("sin bloque de proyeccion", IOF_ENC_SIN_PRY))
    enc = min(enc, IOF_ENC_TOPE)

    valor = 50.0 + (bruto - 50.0) * (1.0 - enc)
    nivel = ("Alto" if valor >= IOF_ALTO
             else "Medio" if valor >= IOF_MEDIO else "Bajo")
    return {"valor": round(valor, 1), "bruto": round(bruto, 1), "nivel": nivel,
            "subnotas": subnotas, "encoge": motivos, "n": len(subnotas)}


# ============================================================
# [3f] IPEN — ÍNDICE DE BULLPEN
# ------------------------------------------------------------
# Tercer índice de la familia (IAB abridor, IOF ofensiva, IPEN bullpen). Misma
# escala 0-100, MÁS ALTO = MEJOR CUERPO DE RELEVO, mismo método de anclas
# medidas y encogimiento por fiabilidad.
#
# POR QUÉ NO ES UN IAB CON OTROS NÚMEROS. El abridor es UN lanzador; el bullpen
# es una DISTRIBUCIÓN. Medido sobre los 18 cuerpos de A-I, los agregados se
# aplastan —el WHIP de bullpen tiene un coeficiente de variación de 0.07 frente
# al 0.26 del WHIP de abridor— porque promediar ocho brazos borra la variación.
# Dos cuerpos con la misma EFE agregada se comportan de forma opuesta en un
# partido cerrado si uno tiene tres brazos dominantes y cinco malos y el otro
# ocho medianos. Por eso el índice carga la mitad de su peso en la FORMA del
# cuerpo (Top-3 y cuota élite) y no en sus medias.
#
# LÍMITES ESTRUCTURALES, que conviene tener presentes al leerlo:
#   · No hay FORMA RECIENTE. El IAB dedica un 25% a las últimas 9 salidas; aquí
#     no existe equivalente, la tabla de bullpen es acumulado de temporada.
#   · No hay CARGA DE TRABAJO. Un cuerpo excelente con sus tres mejores brazos
#     quemados ayer es un cuerpo malo esta noche, y ese dato no está en la ficha.
#   · No hay ROLES marcados. El Top-3 por EFE es una aproximación al tramo de
#     alta palanca y puede fallar: el mejor EFE a veces es un brazo de relleno.
#   · No hay MANO del relevista. La columna T existe en la imagen pero la
#     directriz de extracción ordena ignorarla, así que no se puede construir el
#     equivalente al platoon del IOF.
#
#            clave        etiqueta       ancla  amplitud  peso   bajo_mejor
IPEN_METRICAS = (
    # --- ALTA PALANCA (30%) — los brazos que de verdad lanzan ---
    ("top3",      "Top-3 EFE",     2.41,   0.92,   0.30,  True),
    # --- CALIDAD AGREGADA (30%) ---
    ("era",       "EFE bullpen",   3.60,   1.14,   0.25,  True),
    ("whip",      "WHIP bullpen",  1.23,   0.15,   0.05,  True),
    # --- DOMINANCIA (20%) ---
    ("kbb",       "K/BB",          2.58,   0.65,   0.20,  False),
    # --- FORMA DEL CUERPO (20%) ---
    ("pct_elite", "% IP elite",   47.65,  44.82,   0.20,  False),
)
# Top-3 lleva el peso mayor porque es lo más parecido al bullpen que se ve en el
# tramo que decide. La cuota élite mide profundidad real. El WHIP agregado se
# queda en un 5% casi testimonial: con un CV de 0.07 aporta poco más que ruido,
# y se conserva solo para que el tráfico en bases no desaparezca del índice.
# K/BB se prefiere a K/9 y BB/9 por separado — discrimina más (0.14 frente a
# 0.09 y 0.11) y dice en un número lo que las otras dos dicen a medias.
#
# Anclas y amplitudes: mediana y 2σ de los 18 bullpens de A-I.
IPEN_EFE_ELITE = 3.50     # EFE por debajo de la cual un brazo cuenta como fiable

# --- ENCOGIMIENTO HACIA 50 ---
IPEN_IP_PLENO    = 250.0  # IP agregadas a partir de las cuales no se encoge
IPEN_ENC_MUESTRA = 0.25
IPEN_SIGMA_ALTA  = 1.50   # σ de EFE entre brazos por encima de la cual el
IPEN_ENC_SIGMA   = 0.15   #   agregado deja de representar al cuerpo
IPEN_ENC_SIN_FILTRO = 0.15  # no se pudo separar la rotación: hay abridores dentro
IPEN_BRAZOS_MIN  = 6
IPEN_ENC_BRAZOS  = 0.10
IPEN_ENC_TOPE    = 0.60
IPEN_ALTO, IPEN_MEDIO = 60.0, 45.0


# ============================================================
# INCLINACIÓN — ¿cuánto se inclina el modelo hacia el lado que predice?
# ------------------------------------------------------------
# Sustituye a la vieja terna confianza / calidad / fuerza. Aquella medía tres
# cosas distintas con tres números que se anulaban entre sí —el mínimo hacía que
# en cada partido uno de los dos sobrara— y ninguno decía lo único que se quiere
# saber al leer una salida: si el resto del modelo apunta al mismo sitio.
#
# QUÉ MIDE. Cuántas FAMILIAS de lectores independientes apuntan al lado predicho,
# sobre las que tienen algo que decir. Nada más.
#
# POR QUÉ FAMILIAS Y NO LECTORES SUELTOS. Contando lectores uno a uno la medida
# saturaba: 6 de 9 partidos daban el 100%, porque lean_t y dir_whip salen de los
# mismos fundamentales, PIC IAB y PIC IEF del mismo índice, y el RUN de los
# mismos casos que construyen su Idx. Sumarlos era contar la misma evidencia
# tres veces — el mismo defecto que tenía el IPEN con la EFE. Agrupados, cada
# familia vota una vez por mayoría interna y el empate se abstiene.
#
# LO QUE NO ES. No es una probabilidad de acierto ni una nota de calidad. Dos
# familias pueden coincidir y estar equivocadas las dos. Es una medida de
# ACUERDO INTERNO del modelo, y solo eso.
INCL_ALTA, INCL_MEDIA = 75.0, 50.0   # % de familias a favor
# ============================================================
# INDICADORES DE CONFIANZA — dos, uno por renglón, y distintos a propósito
# ------------------------------------------------------------
# SUSTITUYEN al conteo de familias que había aquí, que estaba INVERTIDO: sobre 31
# partidos "Alta" acertaba menos que "Baja" en los DOS renglones (Carreras 78.6%
# frente a 86.7%; Resultado 88.9% frente a 100%), y la etiqueta máxima de
# Carreras —Alta 4-0— iba 1-2. El caso B1 lo resume: salió con Alta 4-0 en las
# tres familias y falló los tres renglones.
#   POR QUÉ SE INVERTÍA. Las familias NO son independientes: todas derivan del
#   mismo tronco (CP, PIC, IAB, IPEN, IOF). Un 4-0 no cuenta cuatro evidencias
#   que coinciden, cuenta cuatro derivadas de la misma lectura. La unanimidad
#   medía REDUNDANCIA, no respaldo — y por eso predecía el fallo: el escenario de
#   4-0 es aquel en que la lectura de volumen domina el árbol entero, así que
#   cuando esa lectura se equivoca, todas las familias se equivocan a la vez y
#   con el sello de máxima confianza.
#
# CARRERAS — un solo componente: |PIC - CP|, la contradicción entre las dos
# lecturas del volumen. Sobre los 31: <2.0 -> 7-0-1, 2.0-4.0 -> 12-2,
# >=4.0 -> 6-3. Monótono, y el corte de 4.0 NO se ajustó aquí: salió de las 9
# emisiones del caso J y se sostuvo al aplicarlo a los 31 sin retocarlo.
#   LO QUE SE PROBÓ Y SE DESCARTÓ, y por qué no se vuelve a intentar:
#   · contar cuántos de IAB/IPEN/IOF apoyan la dirección -> 0/3 50%, 1/3 83%,
#     2/3 88%, 3/3 80%. Plano. Los tres índices YA están dentro del PIC, así que
#     contarlos aparte repite el defecto de redundancia que hundió lo anterior.
#   · contar cuántas lecturas (CP, PIC) caen del lado publicado de la línea ->
#     2/2 80%, 1/2 81.8%, 0/2 88.9%. Plano y algo invertido. El lado se decide
#     por PIC vs CP, una comparación RELATIVA que no mira la línea; medir la
#     posición ABSOLUTA respecto de ella mide la parte débil del modelo (elegir
#     el lado por PIC contra la línea daba 11-3-1, frente al 13-1-1 del relativo).
#
# RESULTADO — dos componentes, porque aquí SÍ hay equipo predicho y el barrido de
# índices es información nueva:
#   1. la misma |PIC - CP| con el mismo corte 4.0 (13-0 por debajo, 1-1 por
#      encima): si el modelo no sabe qué partido mira, no puede elegir lado.
#   2. el barrido IAB/IPEN/IOF CON EL SIGNO DE CADA CASO. Esto es lo que no se
#      puede aplicar globalmente:
#        · J  confirma con 3/3 A FAVOR del predicho  -> 4-0
#        · K  confirma con 0-1/3, o sea EN CONTRA    -> 6-0
#      K apuesta al underdog por diseño y gana cuando los fundamentales lo
#      contradicen; que lo respalden es señal de que ya no es underdog. Su único
#      fallo (B1) está en 2/3. Aplicar la regla de J a K degradaría justo las
#      seis emisiones que van 6-0.
UMB_CONF_ALTA = 2.0   # |PIC - CP| por debajo del cual la lectura es coherente
# ZONA PISO UNDER — la línea muy por debajo del CP. Cuando la casa fija el total
# 1.5 carreras o más POR DEBAJO de lo que estos equipos vienen anotando, el
# partido se va Under en 8 de 9 (34 partidos), frente al 60% de la zona neutra. Y
# no son unders raspados: la media de esos ocho es 3.6 carreras por debajo de la
# línea —K se fue 7, J y A 5, I 4—. La lectura es que la casa ve algo que el
# promedio recorrido no recoge, y baja la línea con razón.
#   ASIMÉTRICO: el lado contrario (línea 1.5+ POR ENCIMA del CP) no tiene señal,
#   va 2-2. La marca solo existe para este lado.
#   ES UNA MARCA, NO UN FILTRO NI UN PIVOTE. Se evaluó voltear a Under los Over
#   publicados en esta zona y el resultado global NO cambia: 26-7 con pivote y
#   26-7 sin él.
#
# LA ZONA TIENE TECHO — REVISADO CON 46 PARTIDOS Y MARCADORES CORREGIDOS.
# La marca era un umbral abierto: "1.5 o más por debajo del CP". Medida entera va
# 7/10 en Under, que parece bien hasta que se mira la MAGNITUD: la mediana del
# exceso es -2.00 pero la MEDIA es -0.65, y esa distancia delata que unos pocos
# casos tiran fortísimo al otro lado. Ordenando los diez por tamaño de la brecha
# aparece una línea divisoria que no es sutil:
#       brecha 1.5-2.0   F1 -3.5 · A -5.0 · J -5.0 · K -7.0 · L -3.5
#                        -> 5/5 Under, exceso mediano -5.0
#       brecha >= 2.5    B +9.0 · F -0.5 · T1 +5.5 · I +4.0 · Y -0.5
#                        -> 2/5 Under, exceso mediano +4.0
# Los tres desastres históricos de esta marca (B, T1, I) son los tres de brecha
# grande. Por encima de 2.5 la señal NO se debilita: se INVIERTE.
#   POR QUÉ TIENE SENTIDO. Que la casa baje la línea 1.6 carreras es un ajuste
#   fino y conviene hacerle caso. Que la baje 4.3 ya no es afinar: o el CP está
#   inflado por un partido suelto, o la línea responde a algo que no es el ritmo
#   anotador. En cualquiera de los dos casos, la premisa "la casa ve algo que el
#   promedio no recoge" deja de sostenerse.
#   Y EN EL CONJUNTO COMPLETO la brecha NO sirve como variable continua: sobre los
#   46, su correlación con el exceso sobre la línea es +0.03, o sea nada. Solo la
#   franja 1.5-2.5 tiene señal (5/5, mediana -5.0) contra un 52% de base.
# PROVISIONAL, Y A PROPÓSITO. Son 10 partidos, 5 por lado, y el corte se encontró
# DESPUÉS de ver los fallos — el sobreajuste que se descarta en el resto del
# módulo. Se aplica igualmente porque el 5/5 es perfecto, porque los excesos son
# enormes en las dos direcciones (-5.0 contra +4.0, no décimas) y porque hay un
# motivo por el que 4 carreras no significan lo mismo que 1.6. Un solo partido
# nuevo puede cambiar la conclusión: reevaluar cuando entren fichas.
UMB_PISO_UNDER      = 1.5  # CP - línea desde el cual se marca la zona
UMB_PISO_UNDER_TOPE = 2.5  # ... y por encima del cual la señal se invierte
# Línea de totales a partir de la cual NO se convierte un dog a Under 3.5. Ver la
# conversión en render. Cualquier valor en 9.0-9.5 da la misma partición sobre las
# fichas de hoy: el corte lo fija una sola observación.
CONV_UNDER_LINEA_MAX = 9.5
# El corte bajo es UMB_J_DISC (4.0), definido con el caso J: mismo número, mismo
# significado, y se declara una sola vez a propósito.


# ============================================================
# ALINEACIÓN — el Rango como indicador CONTRARIAN
# ============================================================
# QUÉ MIDE. Cuánto CONTRADICE la banda del PIC al lado que se publica en
# "Carreras". Alta = la banda entera cae al lado opuesto del pick; Baja = la
# banda está del mismo lado que el pick, que es donde vive el problema.
#
# POR QUÉ ES CONTRARIAN, MEDIDO SOBRE 44 PARTIDOS (A-S1, H es push):
# La banda está sesgada al alza de forma sistemática y comprobable. Contiene el
# total real solo en 11 de 44 partidos, y su centro queda +1.56 carreras por
# encima del resultado real de media (mediana +1.85). No es un marco de
# incertidumbre: es una estimación con sesgo.
#   Consecuencia directa: cuando el pick va CONTRA su propia banda, gana; cuando
#   se apoya en ella, hereda el sesgo. Registros de la columna Carreras:
#       Alineacion Alta   (frac >= 1.00)   7/8   87.5%
#       Alineacion Media  (frac >= 0.50)   6/6  100.0%
#       Alta + Media juntas               13/14  92.9%
#       Alineacion Baja  (frac <  0.50)   20/30  66.7%
#   10 de los 11 fallos de Carreras están en Baja. El único que contradijo la
#   banda y falló es A1.
#
# CÓMO SE CALCULA. frac = fracción de la banda que cae al lado CONTRARIO del
# pick, recortada a [0, 1]:
#     pick Under -> (hi - linea) / (hi - lo)     cuánta banda queda por ARRIBA
#     pick Over  -> (linea - lo) / (hi - lo)     cuánta banda queda por ABAJO
# El recorte a 1.0 importa: sin él, una banda a 6 carreras de la línea puntuaría
# 3.4 y "contradice por completo" dejaría de ser un techo. Todo lo que esté
# íntegramente al otro lado es lo mismo: Alta.
ALIN_ALTA  = 1.00   # banda ÍNTEGRA al lado contrario: contradice por completo
ALIN_MEDIA = 0.50   # mayoría de la banda al lado contrario: contradice en gran medida
# FILTRO ALINEACIÓN + VOLATILIDAD. La segunda variable que separa los fallos es
# la σ del conjunto corto (Desv. Estandar (P)), y separa AL REVÉS de lo que la
# intuición dice: σ >= 3.5 va 22/25 (88.0%) y σ < 3.5 va 11/19 (57.9%). Con poca
# dispersión proyectada el modelo aprieta el pick contra la línea, y es justo
# cuando el partido se le escapa (M línea 7.0 cayó 12; P1 Over 9.5 cayó 7).
#   Cruzadas las dos, el corte más limpio de todo el conjunto:
#       Baja Y σ < 3.5   ->  7/15  46.7%   (34% del volumen, 8 de los 11 fallos)
#       resto            -> 26/29  89.7%
#   Por eso este cruce SÍ suprime la señal. Cuesta 8 aciertos y elimina 8 fallos.
#   Peor cuadrante dentro de la zona: Under alineado con σ < 3.5, 3/8 (37.5%);
#   su espejo, Under alineado con σ >= 3.5, va 5/5.
ALIN_FILTRO_SD = 3.5   # σ del conjunto por debajo de la cual Baja no se publica
# SEGUNDO DESCARTE: ALINEACIÓN ALTA FABRICADA POR EL PIVOTE.
# Con 54 partidos, Alineación Alta se desplomó de 7/9 a 7/12 y quedó POR DEBAJO de
# Baja. No es que la métrica dejara de funcionar: el corte lo explica entero el
# pivote de asimetría.
#       Alta SIN pivote                  4/4   100.0%
#       Alta CON pivote (volteo real)    3/8    37.5%
#       volteo real en niveles no-Alta   4/4   100.0%
# EL MECANISMO. Cuando el pivote voltea el lado a Under, la Alineación Alta LA
# FABRICA EL PROPIO VOLTEO: la banda estaba por encima de la línea, el lado nativo
# era Over, y al forzar Under la banda queda al 100% en contra por construcción.
# La Alineación funciona porque mide que el modelo ELIGE contradecir su banda; aquí
# no elige nada, el pivote le pisa la lectura. Los cinco fallos son idénticos en
# forma —A1, N1, U1, Y1, B2, todos Under pivotado contra bandas altas, con totales
# reales de 15, 12, 11, 14 y 16 carreras— y ni uno se acercó a la línea.
#   No se toca el pivote en sí: en los demás niveles va 4/4. Lo que se retira es la
#   COMBINACIÓN de pivote con banda íntegramente contraria, que es donde el pivote
#   está apostando contra la evidencia empírica más fuerte que tiene el informe.
# EFECTO DEL FILTRO COMPLETO sobre los 53 decidibles:
#       solo Baja & σ<3.5              publica 28/38  73.7%
#       + Alta & pivote                publica 25/30  83.3%
# Cuesta 9 aciertos y quita 14 fallos.
ALIN_FILTRO_PIVOTE_ALTA = True  # descartar Alineación Alta cuando viene del pivote
# DIRECCIÓN TOTALES EXTREMA — ERA MARCA, AHORA ES FILTRO DEL CANAL "Carreras".
# QUÉ MIDE. dir_tot_var es la variación media ABSOLUTA de las dos cuotas de
# totales: cuánto se ha movido el mercado, sin dirección. Por encima del 10% la
# casa ha represado el total con fuerza, y el CP/PIC del que sale el pick se
# construye con información ANTERIOR a ese movimiento. Misma familia que
# _under_sin_dinero: el flujo de dinero contradiciendo al pick.
# LO QUE HAY MEDIDO, sobre 66 partidos con marcador. Siete fichas superan el 10%:
#       R1 22.26  ·  H 20.27  ·  K1 16.36  ·  M1 15.99  ·  P1 15.50
#       L2 14.73  ·  K2 14.25
# y AQUÍ ESTÁ LA TRAMPA DE ESTE FILTRO: las CINCO primeras —las que motivaron la
# marca y de donde salía el "1/4"— hoy no publican nada, porque otros filtros las
# cogen antes. Su registro ya no es verificable. Las únicas dos vivas son L2 y K2,
# las dos de la tanda nueva, y las dos fallan su pick de Carreras.
#       Carreras 27/32 (84.4%)  ->  27/30 (90.0%)   quita 2 picks, los 2 fallos
# O sea: la regla se sostiene sobre DOS observaciones. No sobre siete.
# ALCANCE: SOLO "Carreras". Aplicado a todos los canales quitaría también el
# conv Over 3.5 de L2 (fallo) pero el Gana de K2, que ACIERTA — y el canal Gana es
# el único que se replicó fuera de muestra (3/3). No se toca.
# EL UMBRAL NO ESTÁ AJUSTADO: cualquier corte entre 10% y 14% da la misma
# partición, y por encima de 15% no coge nada porque los valores altos ya no
# publican. Se deja el 10.0 que ya existía, sin tocarlo, para no añadir un
# parámetro elegido sobre estos dos casos.
# POR QUÉ SE APLICA IGUALMENTE, dicho sin adornos: se implementa PARA MEDIRLO con
# las fichas que entren, no porque esté demostrado. Va justo después de que la
# tanda C2-O2 tumbara el conjunto de 95.8% a 53.3% fuera de calibración, así que
# el sesgo de este módulo hacia reglas de pocos casos ya está probado. Lo único
# que distingue a ésta: no salió de un barrido, ya estaba en el modelo con su
# aviso escrito, y su primera prueba fuera de muestra la pasó 2/2. Reevaluar en
# cuanto entre otra tanda: si el registro se cae, se revierte a marca.
ALIN_DIRTOT_EXTREMO = 10.0  # % de Direccion Totales a partir del cual se marca


def alineacion_rango(banda, linea, lado):
    """
    Alineación del pick de "Carreras" contra la banda del PIC. Ver el bloque de
    constantes ALIN_*.

    banda  (lo, hi) — se ordena aquí, no se asume el orden de entrada.
    linea  la línea PUBLICADA (mercado si la hay, regla C si no).
    lado   "Over" | "Under", el lado ya pivotado.

    Devuelve None si falta cualquiera de los tres, o dict:
      frac    fracción de banda al lado contrario, recortada a [0, 1]
      cruda   la misma fracción SIN recortar (diagnóstico: cuánto se pasa)
      nivel   "Alta" | "Media" | "Baja"
    """
    if banda is None or linea is None or lado not in ("Over", "Under"):
        return None
    try:
        lo, hi = sorted((float(banda[0]), float(banda[1])))
        linea = float(linea)
    except (TypeError, ValueError, IndexError):
        return None
    ancho = hi - lo
    if ancho <= 0:
        # Banda degenerada (un solo punto): no hay fracción que repartir, así que
        # se resuelve por posición — el punto está a un lado de la línea o al otro.
        cruda = 1.0 if ((lo > linea) if lado == "Under" else (lo < linea)) else 0.0
    else:
        cruda = ((hi - linea) / ancho if lado == "Under"
                 else (linea - lo) / ancho)
    frac = max(0.0, min(1.0, cruda))
    nivel = ("Alta" if frac >= ALIN_ALTA
             else "Media" if frac >= ALIN_MEDIA
             else "Baja")
    return {"frac": round(frac, 2), "cruda": round(cruda, 2), "nivel": nivel}


# ============================================================
# RANGO 9 — la banda EMPÍRICA de las salidas de los dos abridores
# ============================================================
# QUÉ ES. La distribución de totales que sale de CRUZAR lo que cada lado anota
# contra lo que el otro permite, usando las 9 salidas de cada abridor. Nada
# estimado, nada modelado — todos los sumandos son números que ya ocurrieron.
#
# DE DÓNDE SALEN. De las dos últimas columnas de cada fila de 'ultimas9', que la
# ficha trae como (carreras_propias, carreras_rival) del partido de esa salida:
#     (5.1, 1, 4, 2, 1, 4.43, 4, 1)   ->  anotó 4, permitió 1
# _registro9() lee solo las seis primeras y las ignora; aquí se consumen.
#
# LA CONVOLUCIÓN CRUZADA, Y POR QUÉ NO SE AGRUPAN LOS TOTALES A SECAS. La primera
# versión juntaba los 18 totales de partido y sacaba sus percentiles. El defecto
# es conceptual: el total de una salida de Gore incluye la ofensiva de los Angels,
# un equipo que no juega ESTE partido. Metía rivales ajenos dentro de la banda.
# La cruzada empareja cada sumando con el equipo que sí juega:
#       anota el visitante  ×  permite el local     (9 × 9 = 81 sumas)
#       anota el local      ×  permite el visitante (9 × 9 = 81 sumas)
# y saca los percentiles de esas 162. Es la convolución de las dos mitades del
# marcador, que es la forma que tiene la distribución de un total.
#   INVARIANTE AL ORDEN DE LAS COLUMNAS. Las fichas no son consistentes: unas
#   escriben (propias, rival) y otras (visitante, local). A la cruzada le da
#   igual mientras la ficha sea consistente CONSIGO MISMA, porque voltear la
#   convención intercambia los dos productos cruzados entre sí y la unión no
#   cambia. Comprobado sobre los 37: cero fichas alteran su banda al voltearlas.
#
# POR QUÉ SUSTITUYE A LA BANDA DEL PIC COMO "Rango". La banda del PIC contenía el
# total real 11 de 44 veces (25%) con un sesgo de +1.56 carreras. Medido sobre los
# 37 partidos que traen marcadores en la ficha:
#       cruzada p20-p80        24/37  64.9%   sesgo mediano 0.00   ancho 7.0
#       totales agrupados      21/37  56.8%   sesgo mediano 0.00   ancho 6.2
# La cobertura OBSERVADA (64.9%) supera a la NOMINAL del p20-p80 (60%), y la banda
# está bien calibrada en todo el recorrido: p15-p85 da 73.0%, p22-p78 da 59.5%,
# p25-p75 da 51.4%. Elegir percentiles es elegir ancho, no corregir un sesgo.
#
# LO QUE SE PROBÓ Y NO ENTRA (mismos 37 partidos, todo contra el 64.9% de arriba):
#       + los 5 últimos partidos de cada EQUIPO ('resultados_*')  62.2%
#       centrar la banda en la línea de la casa                   59.5%
#       centrar la banda en 'proyeccion' (r_vis + r_loc)          59.5%  sesgo +1.50
#       centrar en la media de línea y proyección                 56.8%  sesgo +1.20
#       convolución solo de carreras PERMITIDAS                   56.8%  sesgo +2.00
#       recencia: las 5 salidas recientes contadas doble          67.6%  sesgo +0.50
# Dos conclusiones que merecen quedar escritas. La primera: el centro EMPÍRICO
# gana a la línea de la casa y a la proyección como centro de la banda —
# consistente con lo que ya dice el bloque de "Carreras", la línea se usa para
# publicar, no para decidir. La segunda: la recencia gana un partido de 37 y mete
# sesgo; con esta muestra eso es ruido, no señal.
#   TAMPOCO se restringe a los partidos con señal publicada. Probado, y sale PEOR
#   (59.1% frente a 64.9%): el filtro conserva los partidos con σ >= 3.5, que son
#   los de equipos volátiles, y un total volátil es justo el que peor se acota.
#   El filtro selecciona por fiabilidad del PICK, no por predecibilidad del TOTAL.
#
# LO QUE **NO** HACE: NO alimenta la Alineación. Comprobado, y el resultado es
# claro — con esta banda la Alineación DEJA DE DISCRIMINAR: sobre los mismos 37
# partidos da Media 12/18 (66.7%) y Baja 14/19 (73.7%), con el orden invertido y
# ningún caso Alta. Y tiene sentido: la Alineación funciona PORQUE la banda del
# PIC está sesgada al alza, y mide cuándo el pick se atreve a contradecir ese
# sesgo. Una banda bien centrada no tiene sesgo que contradecir. Son dos renglones
# con dos trabajos distintos y cada uno se queda con la banda que le sirve:
#     Alineacion -> banda del PIC   (indicador, validado 13/14 en Alta+Media)
#     Rango      -> estas 18 salidas (marco de referencia, calibrado)
# SECURITY UNDER — ver el renglón en render. Sólo existe sin alarma Over.
# Línea mínima de la casa para publicar un Over de Carreras SIN alarma. Ver el
# filtro _over_sin_mercado en render. Cualquier corte en 8.5-9.0 da la misma
# partición sobre las fichas de hoy.
OVER_LINEA_MIN = 9.0
# DESPIVOTE POR ALARMA — ver _despivote en render. Cuando el pivote de asimetría
# voltea la lectura a Under Y la alarma de Over extremo está encendida, las dos
# señales se contradicen: el pivote dice "el promedio no representa al partido,
# lee bajo" y la alarma dice "estos dos abridores y esta ofensiva van a producir
# carreras". MEDIDO SOBRE LOS 8 PARTIDOS DEL CONJUNTO CON ESA CONTRADICCIÓN,
# gana la alarma — el Under va 2-6:
#       id  linea  total   Over
#       O    7.5      4     falla
#       J    8.0      3     falla
#       H2   8.0     10     gana
#       U1   8.5     11     gana
#       N1   9.5     12     gana
#       Y1   9.0     14     gana
#       A1   7.5     15     gana
#       B2  10.5     16     gana
# Así que en esa combinación se RETIRA el pivote y se publica el Over de la
# línea. Sin filtro serían 6/8 (75%) contra una base del 45.5% (30 Over, 36
# Under, 1 push sobre los 67 marcadores del conjunto).
# EL CORTE DE LÍNEA. Sólo se despivota con la línea en DESPIVOTE_LINEA_MIN o por
# encima. Sobre los ocho deja fuera a O (7.5, falla) y a A1 (7.5, gana), y el
# canal queda 5-1: se cambia un pick por otro y sube la tasa al 83%. O conserva
# su Under pivotado, que acertó.
# ESTO ES UN CORTE ELEGIDO, NO MEDIDO, y conviene que quede dicho sin adornos:
#   · NO separa los fallos. J falla con línea 8.0 y se publica igual.
#   · El único fallo que retira, O, lo paga con un acierto, A1, a la misma
#     línea 7.5. Sobre estas ocho fichas es un intercambio 1 por 1.
#   · Se probaron las 34 variables del informe una a una y NINGUNA separa O y J
#     de los seis aciertos; con pares de variables aparecen 23 combinaciones que
#     separan, que es la prueba de que con dos negativos la separación sale
#     gratis. No hay discriminador que medir, y por eso el corte va por la línea.
# EL MECANISMO DE LOS FALLOS, para no buscar donde no hay. En O y en J la
# estructura es IDÉNTICA a la de los seis aciertos —ofensiva Alta contra abridor
# de IAB Bajo, que es justo lo que enciende la alarma— y aun así salieron 4 y 3
# carreras. No fallaron por una condición detectable: fallaron porque un partido
# con todo a favor del volumen a veces se queda corto. Ese ruido no se filtra.
# PROVISIONAL. Ocho observaciones, dos negativos, y un umbral puesto a mano.
DESPIVOTE_LINEA_MIN = 8.0
# ------------------------------------------------------------------
# CONVERSIÓN DEL DOG CON DIRECCIÓN UNDER — "HA +1.5" AL DOG, NO "Under 3.5"
# AL RIVAL. Ver la rama else de la conversión del underdog en render.
# EL CONJUNTO SON 13 DISPAROS con marcador. X2 no cuenta: era una copia del
# fichero de X1, el mismo partido, y sus datos se reemplazaron después.
# ATENCIÓN AL CONTAR: con la salida anterior sólo se VEÍAN 9. El Under 3.5
# aterrizaba en la celda del RIVAL y en los partidos sin lectura de volumen el
# canal "⟵ vol" la borraba a "Sin señal (sin lectura de volumen)". Los cuatro
# invisibles eran U, Y, F2 y N2, y DOS DE ELLOS FALLAN. Cualquier registro de
# este canal medido antes de aislar la conversión de "⟵ vol" está sesgado al
# alza por esa poda silenciosa.
#       id  dog            marcador dog-fav  ratio dog   HA +1.5   Under 3.5 fav
#       D   Mariners         1- 0             1.03         OK          OK
#       F   Nationals        7- 0             0.97         OK          OK
#       J2  White Sox        3- 2             0.82         OK          OK
#       T2  White Sox        3- 0             0.82         OK          OK
#       P2  White Sox        3- 4             0.82         OK        FALLA
#       U2  Diamondbacks     7- 6             0.97         OK        FALLA
#       U   White Sox        4- 3             1.20         OK        (borrado)
#       Y   Orioles          4- 3             1.17         OK        (borrado)
#       F2  Tigers           1- 4             1.07       FALLA        (borrado)
#       N2  Mariners         0-22             0.97       FALLA        (borrado)
#       G   Phillies         7- 1             1.38         OK          OK    <- puerta
#       X1  Padres           1- 2             1.35         OK          OK    <- puerta
#       C2  Orioles          1- 3             1.26       FALLA          OK    <- puerta
# REGISTRO REAL:
#       HA +1.5 al dog, sin puerta   10/13   77%
#       HA +1.5 al dog, CON puerta    8/10   80%   <- lo que se publica
#       Under 3.5 al favorito          7/ 9   78%  (sólo sobre los 9 visibles)
# ALTERNATIVAS MEDIDAS sobre los 9 que la salida anterior dejaba ver:
#       Under global a la linea   8/9  <- pero YA se publica en Carreras en los
#                                         nueve: seria la misma apuesta dos veces
#       HA +1.5 dog               8/9
#       Under 3.5 favorito        7/9   (lo anterior)
#       Under 3.5 rival           7/9
#       ML dog                    6/9
#       Gana (antes de convertir) 4/9
#       Over 3.5 favorito         3/9
#       HA -1.5 dog               3/9
# EL MECANISMO, que es lo que sostiene el cambio por encima del empate en tasa.
# La conversión existe porque el caso predice que gana el DOG y el modelo lee
# POCO VOLUMEN. "Poco volumen y el dog compite" ES el HA +1.5 al dog: no exige
# que el dog gane (ML 6/9) ni que el favorito se quede en 3 (7/9), sólo que no lo
# revienten. Es la formulación más floja de la misma lectura y por eso cobra más.
# Y NO DUPLICA NADA: el Under global va 8/9 pero ya está en el renglón Carreras
# de los nueve partidos.
# EFECTO SECUNDARIO QUE IMPORTA: la apuesta deja de viajar de columna. El Under
# aterrizaba en el RIVAL —casi siempre el favorito— y el HA se queda en el equipo
# del caso, que es el dog. Desaparece el problema del rótulo, el de pisar el pick
# que ya viviera en la celda del rival, y el borrado por "⟵ vol".
# ------------------------------------------------------------------
# PUERTA DE SEGURIDAD — CASH RATIO DEL DOG. Sólo se convierte con el cash ratio
# del dog POR DEBAJO de CONV_DOG_RATIO_MAX.
# LO QUE CUESTA: retira G (1.38), X1 (1.35) y C2 (1.26). C2 es el único fallo de
# los tres; G y X1 son aciertos.
#       sin puerta   10 aciertos / 3 fallos   sobre 13 picks   77%
#       con puerta    8 aciertos / 2 fallos   sobre 10 picks   80%
# EN UNIDADES, CONTANDO LA CUOTA REAL del hándicap (spread_current de la ficha),
# la puerta NO cuesta nada: sale gratis o a favor. Los tres retirados son
#       X1  cuota 1.43  acierto   -> retirarlo cuesta  -0.43
#       G   sin precio en la ficha, acierto (≈ -0.60)
#       C2  cuota 1.65  FALLO     -> retirarlo ahorra  +1.00
# El fallo cuesta una unidad entera y los aciertos sacrificados pagan poco: X1 a
# 1.43 es de los más baratos del grupo, o sea que el mercado ya decía que ese dog
# tenía poco margen. Sobre las 11 apuestas con precio en ficha:
#       sin puerta  +2.12 u / 11 apuestas
#       con puerta  +2.69 u /  9 apuestas
# y suponiendo 1.60 para las dos sin precio (F y G, las dos aciertos):
#       sin puerta  +3.32 u / 13 apuestas   yield 25.5%
#       con puerta  +3.29 u / 10 apuestas   yield 32.9%
# MISMO BENEFICIO CON TRES APUESTAS MENOS. Eso es lo que se le pide a una medida
# de seguridad: menos exposición sin coste. OJO CON LA TRAMPA DE CONTAR A CUOTA
# PAR — a unidad plana la puerta parece costar una apuesta ganada, y no la cuesta.
# LO QUE NO HACE: limpiar el canal. F2 (1.07) y N2 (0.97) tienen los ratios MÁS
# BAJOS de la muestra y fallan igual — N2 es el Brewers 22-0. Recorta un extremo
# caro; no distingue picks fiables de no fiables.
# EL UMBRAL DESCANSA SOBRE UN SOLO FALLO —C2— y el 1.25 cae en el hueco entre U
# (1.20) y el propio C2 (1.26), un punto de holgura a cada lado, elegido después
# de ver el marcador. Cualquier corte en 1.21-1.26 da la misma partición.
# SE PROBARON OTRAS CUATRO CONDICIONES (variación de cuota >= -0.30, Dirección
# Totales Indefinida, Curva Neutro, Desv <= 3.5) sobre los 9 visibles: las tres
# primeras se cumplen en 8 o 9 de los 9, o sea que son ciertas en el fallo porque
# son ciertas en casi todo. No aportan.
# PROVISIONAL, y de las más frágiles del módulo.
CONV_DOG_RATIO_MAX = 1.25
# VUELCO A UNDER — ver el filtro _over_sin_mercado y el renglón "Carreras" en
# render. Los partidos que caen en ese filtro no se quedan en "Sin señal": se
# publican como UNDER de la propia línea de la casa, SIEMPRE QUE la Dirección
# Totales no sea Over.
# QUÉ SE MIDIÓ. Sobre las 66 fichas con marcador, el filtro dispara en 6. El
# Under de la línea gana 5 de esas 6:
#       I2  linea 8.5  DirTot Indefinida 2.12%  total  7   OK
#       J1  linea 8.0  DirTot Indefinida 2.84%  total  4   OK
#       L1  linea 8.5  DirTot Indefinida 1.86%  total  7   OK
#       Q2  linea 8.0  DirTot Indefinida 1.05%  total  7   OK
#       R1  linea 8.5  DirTot Under      22.26% total  3   OK
#       W1  linea 8.5  DirTot Over        8.56% total 13   FALLA
# El único fallo es el único Over de Dirección Totales, de ahí la condición.
# EL MECANISMO. El filtro retira el pick porque el MODELO dice Over con línea
# baja y sin alarma: el modelo se adelanta al mercado. La Dirección Totales dice
# si el MERCADO se mueve en esa misma dirección. Cuando no acompaña, el Over del
# modelo es ruido y el partido cae corto; cuando acompaña (W1), el modelo tenía
# razón y publicar Under es apostar contra las dos partes a la vez.
# ES DIRECCIONAL, NO DE MAGNITUD, y las dos razones están medidas: el 8.56% de W1
# queda por DEBAJO de ALIN_DIRTOT_EXTREMO (10.0), así que el filtro extremo que ya
# existe no lo habría atrapado; y R1, con un 22.26% enorme, ACIERTA. Descalifica
# el signo, no el tamaño. No poner umbral de % aquí.
# LO QUE NO SEPARA, medido sobre los mismos 6, para que no se vuelva a proponer:
#   · linea - CP        Q2 (-1.6) acierta y W1 (-1.2) falla
#   · mediana del Rango L1 (10.0) acierta y W1 (10.0) falla — idénticas
#   · IOF máximo        J1 (57.4) acierta por encima de W1 (55.2)
#   · |PIC - CP|        R1 (8.31) acierta por encima de W1 (4.51)
#   · Alineación        cinco de los seis son Baja, W1 incluido
#   · techo del Rango <= 13.0 sí parte 5-0, pero el corte cae entre 13.0 y 14.0
#     con un solo punto a cada lado y sin mecanismo: es ajuste a la muestra
# LO QUE HAY QUE SABER ANTES DE FIARSE. Sobre los 66 marcadores, 38 quedaron en 8
# o menos: el Under de una línea 8.5 acierta el 57.6% POR DEFECTO. Ir 5-1 contra
# ese fondo da p ~ 0.16 — no es significativo. Y la exclusión de W1 descansa sobre
# UNA sola observación. El mecanismo es coherente, que es lo que la hace preferible
# a las otras seis alternativas, pero coherente no es medido. La condición dispara
# en 6 de 66 fichas (~9%), así que llegar a 15 casos son unas 170 fichas.
# PROVISIONAL. Revisar con 15 casos, no antes.
SEC_UNDER_MARGEN = 1.0   # carreras sobre el techo del Rango
SEC_UNDER_TOPE   = 13.5  # línea máxima publicable

# ---------------------------------------------------------------------------
# TOTAL PICK — el renglon apostable de totales, sustituye a "Carreras" en [7].
#
# QUE ES. Un modal de dos ramas que NO usa el lado que decide el motor. El lado
# lo fija la ALARMA OVER, leida a traves de Security: Security se publica
# exactamente cuando NO hay alarma, asi que "hay Security" == "el motor no ve
# un partido alto".
#     Security activo            -> UNDER a CP + TP_CP_OFFSET  (ver el bloque
#                                   de TP_CP_OFFSET: el ancla NO es la linea)
#     sin Security y sigmaA alta -> OVER  a linea - TP_OFFSET
#     sin Security y sigmaA baja -> no se publica
#
# POR QUE. Medido sobre las 43 fichas con marcador, jugando a la LINEA limpia,
# la particion por Security separa el canal en dos regimenes opuestos:
#       con Security   Over 4 · Under 17    ->  9/19  47%   (total real medio 7.17)
#       sin Security   Over 12 · Under 5    -> 12/17  71%   (total real medio 8.42)
# El motor ya sabia cuales eran los partidos altos —su alarma— y no lo estaba
# usando para elegir el lado.
#
# EL FILTRO DE LA RAMA OVER. Dentro de las 19 sin Security, la sigma de
# abridores es lo que separa:
#       sigmaA >= 4.0   9/10  90%      sigmaA < 4.0   4/9  44%
# Dos abridores erraticos son partidos que se disparan. NOTA: esto contradice a
# SA_TECHO_CARRERAS, que hoy SILENCIA por sigmaA >= 4.58 — el mismo dato leido
# al reves. No se toca ese techo aqui; queda anotado.
#
# RESULTADO del conjunto: publica 34/43 con 28/34 (82.4%), frente al 21/36
# (58.3%) sobre 38 del canal "Carreras".
#
# LO QUE HAY QUE DESCONTAR, y es la mitad. El desplazamiento de 2 carreras
# aporta por si solo: "Under a linea+2 SIEMPRE, sin mirar nada" da 31/43 (72.1%)
# y "Over a linea-2 SIEMPRE" da 30/43 (69.8%). La logica sube de ~70% a 82%.
# Y ese colchon no es gratis: un Under 9.5 con linea 7.5 cotiza sobre -250, con
# equilibrio en el 71-75%. La rama Over (90%) lo pasa; la Under (79%) va justa.
#
# TAMANOS. La rama Over son 10 fichas con 1 fallo. TP_SIGMA_MIN se eligio
# mirando esos 19 resultados: NO tiene validacion fuera de muestra.
TP_OFFSET    = 2.0   # carreras que se desplaza la linea en la rama Over
TP_SIGMA_MIN = 4.0   # sigma de abridores minima para publicar la rama Over

# ANCLA DE LA RAMA UNDER: el CP, no la linea. El Under se publica sobre
# CP + TP_CP_OFFSET, redondeado al medio punto (que es como cotizan los totales
# alternativos), en vez de sobre linea + TP_OFFSET.
#   POR QUE. Un offset fijo sobre la linea le pone el mismo colchon a todos los
# partidos, y el colchon no vale lo mismo en todos: la varianza de carreras
# crece con el nivel del partido. Medido sobre las 24 fichas de la rama, el
# acierto caia en gradiente monotono segun la linea de mercado:
#       linea 5.5-7.0   4/4  100%      linea 7.5   10/12  83%
#       linea 8.0       1/2   50%      linea 8.5    4/6   67%
#   ->  linea <= 7.5   14/16  87.5%    linea >= 8.0  5/8   62.5%
# El CP reparte el numero partido a partido y corrige eso solo:
#       linea + 2        19/24  79.2%   numero medio 9.60
#       CP + 0.5         22/24  91.7%   numero medio 9.19
# Acierta MAS con un numero MAS BAJO, o sea con mejor cuota. Y cuatro de los
# cinco fallos del ancla vieja tenian el CP muy por encima del numero que se
# publicaba (B22 CP 12.2, B27 9.3, B29 9.8, B40 11.4): el CP ya avisaba.
#   EL OFFSET NO ESTA FINO. 0.5, 1.0 y 1.5 dan los tres 22/24; se elige el mas
# bajo porque paga mas. Esa meseta es EN MUESTRA y no demuestra robustez —es
# justo lo que parecia PROY_ALIN_SD_TECHO antes de caerse—. Lo que sostiene el
# cambio es que el ancla nueva gana a la vieja a numero medio MENOR, no el 0.5.
#   La rama Over sigue en linea - TP_OFFSET: alli el CP no sirve, porque esta
# sesgado alto (+0.80 sobre el total real) y eso endurece el Over en vez de
# ayudarlo. Medido: con ancla CP la rama Over se queda en 50%.
TP_CP_OFFSET = 0.5   # carreras sobre el CP en la rama Under
RANGO9_MIN  = 5     # salidas con marcador exigidas A CADA abridor
# VSA_MIN — salidas con marcador exigidas a CADA abridor para publicar la
# Varianza Segun Abridor. Mas bajo que RANGO9_MIN (5) a proposito: el Rango
# cruza cada salida de un lado con cada una del otro y con muestras cortas el
# producto se vuelve ruido; la VSA solo describe la dispersion de un lado, y con
# 4 salidas ya dice algo. Es cifra de contexto, no gobierna nada.
VSA_MIN     = 4
# ------------------------------------------------------------------
# SIGMA EN USO. El modulo tuvo dos varianzas y ahora usa UNA: la de abridores.
# SIGMA_FUENTE = "A" -> sigma de abridores (VSA); "P" -> la antigua de equipos.
# Cuando la ficha no permite calcular la de abridores (ultimas9 de seis
# columnas, sin marcadores) se cae a la de equipos: es preferible gatear con la
# sigma vieja que dejar la ficha SIN gatear, que es lo que pasaria con None.
SIGMA_FUENTE = "A"
# Umbrales espejo, uno por consumidor. NO son los de sigma P: la de abridores
# corre mas alta (media 4.09 contra 3.68, mediana 4.07 contra 3.61), asi que
# trasladar el mismo numero moveria cada corte de percentil. Estos salen de
# igualar el CUANTIL del corte viejo y despues barrer el entorno contra
# marcador real.
# FILTRO DE ALINEACION BAJA + SIGMA: RETIRADO (0.00 lo desactiva).
#   Retiraba el pick cuando la Alineacion salia "Baja" y la sigma del conjunto
# quedaba por debajo del corte. Se calibro con "Baja + sigma baja va 7/15; el
# resto 26/29", celdas de 15 y 29 medidas sobre el lote que eligio el corte.
#   MEDIDO sobre las 43 fichas con marcador de este lote: callaba 7 picks y
# volteaba un octavo (la ficha 4, por su interaccion con el rescate [O]). De los
# 8, SEIS eran aciertos:
#       5  Over 8.5 OK    24 Under 7.5 OK    26 Under 5.5 OK
#       47 Over 7.5 OK    48 Under 8.5 OK    4  Under 7.5 OK (venia FALLA)
#       7  Over 8.5 FALLA 40 Under 7.5 FALLA
#   Efecto en el canal, con la separacion calibracion/validacion:
#       con filtro   Carreras 15/29 52%   CAL 13/24 54%   VAL 2/5 40%
#       sin filtro   Carreras 21/36 58%   CAL 17/29 59%   VAL 4/7 57%
# Es el UNICO cambio de esta serie que se sostiene en las dos columnas —59% y
# 57%, dos puntos de diferencia— frente al patron de caida a la mitad que
# tumbo a PROY_ALIN_SD_TECHO y a la celda Alta del CPA. Y no empata con el
# fondo: el fondo siempre-Under va 57.5% sobre 40 picks y esto es 21/36
# repartiendo Over y Under.
#   La validacion son 7 picks. Poner 3.81 lo reactiva.
SA_ALIN_FILTRO   = 0.00   # era 3.81, espejo de ALIN_FILTRO_SD 3.5 (pct 40)
SA_GUARD_DS      = 4.58   # espejo de GUARD_DS_UMBRAL 4.0  (pct 68)
SA_GUARD_DS_ALT  = 5.38   # espejo de GUARD_DS_UMBRAL_ALT 5.0 (pct 93)
SA_GUARD_DSWD    = 4.58   # espejo de GUARD_DSWD_DS 4.0   (pct 68)
SA_RUN_K         = 4.78   # espejo de RUN_K_DSV 4.5        (pct 80)
SA_RUN_KO        = 3.81   # espejo de RUN_KO_DSV 3.5       (pct 40)
SA_CPA_DIR_MIN   = 3.81   # espejo de CPA_DIR_SIGMA_MIN 3.5
SA_CPA_UNDER_MAX = 4.58   # espejo de CPA_UNDER_SIGMA_MAX 4.0
# ------------------------------------------------------------------
# TECHO GLOBAL DE VOLATILIDAD SOBRE EL CANAL CARRERAS — el uso de la sigma de
# abridores que el reemplazo NO cubre.
# QUE LO HACE DISTINTO de SA_CPA_UNDER_MAX: aquella solo mira el Under, y solo
# dentro de la rama de direccion del CPA. Este mira TODO pick de Carreras, de
# los dos lados y venga de la rama que venga (incluido el vuelco, que es por
# donde se colaban dos de los fallos).
# POR QUE HACE FALTA. Con el reemplazo hecho, los CUATRO fallos que quedaban en
# el canal tenian sigma A >= 4.62 —N2 5.38, R 4.94, W2 4.69, Z1 4.62— y dos de
# ellos, W2 y Z1, son OVER: ninguna guarda del modulo los tocaba. La sigma de
# equipos no los ve: sus sigma P son 4.11, 2.88, 2.37 y 2.96, es decir, tres de
# los cuatro por DEBAJO de la media. Separacion de medias sobre los 36 picks
# graduables con sigma A: acierto 4.03, fallo 4.91, gap +0.88.
# EL NUMERO NO SE AJUSTO AQUI, y es deliberado: es el MISMO 4.58 de
# SA_CPA_UNDER_MAX, que sale del mapa de cuantiles. El barrido da 4.62 como
# corte de coste minimo, y no se usa justamente porque cae en el hueco entre el
# ultimo fallo y el siguiente acierto: es el sobreajuste que el modulo ya
# rechazo para CPA_UNDER_SIGMA_MAX, y aceptarlo aqui seria incoherente.
# AVISO, EN GRANDE. Con 4.58 el canal queda 28/28 = 100%. UN 100% CON CUATRO
# NEGATIVOS NO ES UNA VIRTUD, ES UNA ADVERTENCIA: son 36 observaciones y cuatro
# fallos, y cualquier variable con el signo correcto separa eso. La cifra que
# hay que vigilar no es la tasa sino el COSTE: retira 8 picks, 4 de ellos
# aciertos (B2, O1, Q, R2). Es un canje 1:1, caro.
# QUE REVISAR: el primer fallo con sigma A < 4.58 obliga a remedir el techo
# entero. Si el tramo >= 4.58 se llena de aciertos, el techo sobra.
# Poner SA_TECHO_CARRERAS = 0 lo desactiva sin tocar nada mas.
SA_TECHO_CARRERAS = 4.58
# ------------------------------------------------------------------
# CONDICIONANTE DEL "HA +1.5" — las dos patas que tiene que tener un handicap
# de una carrera y media. Se exigen LAS DOS (Y logica), no una cualquiera:
#   · HA_EFE9_RIVAL  — la EFE de las ultimas 9 salidas del abridor RIVAL por
#     encima del corte: el rival no tiene una defensa impasable, hay carreras
#     que sacarle.
#   · HA_WHIP9_PROPIO — el WHIP de las ultimas 9 del abridor del equipo
#     PREDICHO por debajo del corte: aunque enfrente aprieten, el nuestro no
#     regala trafico y el partido no se desborda.
# Las dos juntas describen el unico escenario en que 1.5 carreras de colchon
# significan algo: rival al que se le anota y propio que no desborda. Con una
# sola pata el handicap se apoya a medias en el mercado.
# LAS DOS CIFRAS SALEN DE 'ultimas9' (_registro9: efe9 y whip9), no de la
# tarjeta de temporada ni del staff: es la forma reciente del abridor que sale
# hoy, que es lo que el handicap de un partido necesita.
# SIN DATO NO SE RETIRA. Si la ficha no permite calcular NINGUNA de las dos, el
# pick se publica igual y se marca. Una condicion que no se puede evaluar no es
# una condicion incumplida, y retirar por falta de ficha castigaria al ejecutor
# en vez de al pick.
HA_EFE9_RIVAL  = 3.50   # EFE ultimas 9 del abridor rival, POR ENCIMA
HA_WHIP9_PROPIO = 1.15  # WHIP ultimas 9 del abridor propio, POR DEBAJO
RANGO9_P_LO = 0.20  # percentil inferior de la banda
RANGO9_P_HI = 0.80  # percentil superior
# ESTOS PERCENTILES SE FUERON A p10-p75 Y HAN VUELTO. Vale la pena dejar escrito
# el episodio entero, porque es el ejemplo más limpio de sobreajuste del módulo.
# Con 38 partidos el p20-p80 mostraba un sesgo mediano de +1.00 y se recalibró a
# p10-p75, que sobre ESA muestra daba sesgo +0.03 y algo más de cobertura. Al
# entrar 8 fichas nuevas (U1..B2) y pasar a 46 partidos con banda:
#       p10-p75   29/46  63.0%   sesgo -1.30   ancho 8.0   <- se pasó al otro lado
#       p20-p80   27/46  58.7%   sesgo  0.00   ancho 7.0   <- vuelve a estar centrado
# O sea: el sesgo de +1.00 era ruido de muestreo, no un defecto de la banda, y la
# "corrección" lo único que hizo fue perseguirlo hasta el lado contrario. Ocho
# partidos bastaron para invertir el signo. La lección operativa: no recalibrar
# percentiles contra un sesgo medido sobre menos de ~50 observaciones.
# ALTERNATIVAS MEDIDAS SOBRE LOS 46, todas con sesgo mediano 0.00:
#       p20-p80   27/46  58.7%   ancho 7.0   <- elegida, nominal 60%
#       p20-p82   28/46  60.9%   ancho 7.0
#       p18-p82   29/46  63.0%   ancho 8.0
#       p15-p85   30/46  65.2%   ancho 9.0   nominal 70%
# Se mantiene p20-p80 por ser la simétrica y la que menos se ha tocado: su
# cobertura observada (58.7%) sigue pegada a la nominal (60%), que es la propiedad
# que hace publicable la banda. p20-p82 daría 2 puntos más al mismo ancho, pero
# ese 82 no responde a nada salvo a estos 46 partidos — el mismo error otra vez.
# PELIGRO OVER EXTREMO — la marca que sustituye a la vieja tolerancia de techo.
# HUBO una tolerancia de +1 carrera sobre el p80. Se retiró. Subía la cobertura de
# 24/37 a 26/37, pero al precio de romper lo único que hacía publicable esta banda
# —el sesgo mediano pasaba de 0.00 a +0.50 y el ancho de 7.0 a 8.0— y los dos
# partidos que rescataba (M y N1) eran justo los dos que se habían mirado para
# fijar el número. Ensanchar el techo no era conocimiento: era mover la portería.
#
# LO QUE SE ENCONTRÓ EN SU LUGAR. Revisadas ~30 variables de [6] y [7] contra los
# partidos que rebasan el techo, solo una separa: la relación CP / PIC. Sobre los
# 37, contando fugas por encima del p80 CRUDO:
#       PIC >  CP  (22 partidos)   6 fugas   27.3%
#       PIC <= CP  (15 partidos)   1 fuga     6.7%
# Y encaja con el mecanismo: el PIC es la previsión de los dos abridores y el CP el
# promedio recorrido. Cuando el PIC pide MÁS que el CP está viendo un duelo peor de
# lo que sugieren los partidos recientes — y el Rango se construye precisamente con
# partidos recientes, o sea con la lectura que se queda corta.
#   NO ES UN PREDICTOR, ES UN AVISO. 6 de 22 es 27%: dentro de la condición, 16 de
#   22 se quedan dentro del techo. Marca dónde el techo es frágil, no qué partido
#   se va a disparar. Por eso se imprime al lado del Rango y no toca el número.
#   EL CONTRAEJEMPLO, QUE EXISTE: M rebasó el p80 (12 contra 11.0) con el PIC 3.5
#   carreras POR DEBAJO del CP — la separación más negativa de todo el grupo. Un
#   partido puede irse alto sin que ninguna de las dos lecturas lo anticipe.
# EL UMBRAL DE PIC-CP ES CERO, y no por comodidad: la fuga con menor separación es
# O1 con +0.80, así que cualquier corte por encima de 0.8 empieza a perder casos y
# por debajo no cambia nada (0.25, 0.50 y 0.80 marcan 21 en vez de 22 y capturan
# los mismos 6). Subirlo a 1.0 pierde P, O1 y N1 de golpe.
RANGO9_ALERTA_PIC_CP = 0.0  # PIC - CP por encima del cual se abre el peligro
# SEGUNDA CONDICIÓN: LA MEJOR DE LAS DOS OFENSIVAS. PIC > CP solo, marcaba 22 de 37
# —el 60% de las salidas— con 6 fugas dentro: 27% de precisión. Un aviso que salta
# en tres de cada cinco partidos y acierta uno de cada cuatro no informa, decora.
# Exigir además que el MAYOR de los dos índices IOF llegue a 55 recorta la marca a
# 13 sin perder ninguna de las 6 fugas:
#       solo PIC > CP        marca 22   6 dentro  27%   fuera 1/15  ( 6.7%)  x4.1
#       + IOF max >= 55      marca 13   6 dentro  46%   fuera 1/24  ( 4.2%)  x11.1
# POR QUÉ ESTA VARIABLE Y NO OTRA. Se barrieron ~30 campos de [6] y [7] y hay
# decenas de reglas que "funcionan" — con 6 positivos, cualquier barrido las
# encuentra, todas con el umbral pegado al caso frontera. IOF es la única que
# resiste dos pruebas:
#   1) MONOTONÍA. Subiendo el corte de 45 a 57.8 la precisión sube 33 -> 38 -> 43
#      -> 46 -> 60% SIN perder ninguna fuga. Un corte afortunado da un pico
#      aislado; una relación real da una pendiente, y esto es una pendiente.
#   2) MECANISMO. IOF max es "al menos uno de los dos equipos batea bien", que es
#      la vía por la que un partido se dispara. Compárese con HR prom, que parecía
#      la buena por medianas (109 en las fugas contra 96.75) y se cae con dos
#      contraejemplos brutales: J y N, los dos partidos con MÁS HR de todo el
#      conjunto (116), acabaron en 3 y 2 carreras.
# RECALIBRACIÓN DEL UMBRAL, Y AVISO DE QUE ESTA MARCA SE HA DEBILITADO.
# El umbral fue 55.0, elegido por caer en un hueco (53.8 y 56.1 a los lados) en vez
# de sobre una observación. Dos cosas lo invalidaron a la vez:
#   1) Se corrigieron seis marcadores del conjunto de control y se arregló la ficha
#      de N1, que llevaba los lanzadores copiados de M1 — N1 era una de las fugas
#      que sostenían la marca y ha dejado de serlo.
#   2) El Rango pasó de p20-p80 a p10-p75. Un techo más bajo se rompe más: las
#      fugas suben de 7 sobre 37 a 9 sobre 38 (23.7% de tasa base).
# Remedido todo, con las fugas contadas contra el techo NUEVO:
#       IOF >= 50.0   marca 16   37.5%   sin marca 13.6%   x2.8
#       IOF >= 55.0   marca 13   38.5%   sin marca 16.0%   x2.4
#       IOF >= 57.8   marca 10   50.0%   sin marca 14.3%   x3.5   <- elegido
#       IOF >= 58.0   marca  9   44.4%   sin marca 17.2%   x2.6
#       IOF >= 60.0   marca  7   42.9%   sin marca 19.4%   x2.2
# 57.8 es ahora el mejor por precisión Y por razón, con 58.0 y 60.0 cayendo a
# ambos lados: el óptimo está mejor delimitado que antes. Pero sigue siendo el IOF
# exacto de P, con J1 a 0.4 por debajo, así que es un corte frágil — la diferencia
# entre 50% y 38.5% depende de tres partidos que no se fugaron (J1, X, I).
#
# REMEDIDO CONTRA LOS 54 MARCADORES REALES (46 fichas con Rango; las 8 de A-H no
# lo tienen porque su 'ultimas9' viene sin marcadores). Es la primera vez que
# esto se mide con el conjunto entero y con los resultados confirmados, y la
# marca sale MEJOR de lo que estaba escrito arriba:
#       BANDA        dentro 27/46 (58.7%)  ·  techo 10  ·  piso 9
#                    sesgo mediano contra la mediana de la banda: 0.0
#       ALARMA       enciende en 15 de 46 (32.6%)
#                    avisa 7 de las 10 fugas por el techo          70.0%
#                    precisión  7/15   46.7%
#                    sin alarma 3/31    9.7%      -> separación x4.8
# La banda cae a 58.7% de cobertura, prácticamente el 60% NOMINAL del p20-p80:
# los percentiles están donde dicen estar, y el sesgo es cero exacto. La lectura
# de antes (64.9% sobre 37) era optimista por muestra, no por construcción.
# La separación de la alarma sube de x3.5 a x4.8 y su precisión de 38.5% a 46.7%.
# LAS TRES FUGAS QUE NO AVISA SIGUEN SIENDO LAS MISMAS —M, I1 y T1— que ya
# estaban nombradas abajo, medidas ahora contra marcador real. Y de las 8 alarmas
# que no se fugaron, 6 acabaron DENTRO de la banda y 2 por debajo del piso (Z1 y
# J): cuando la alarma se equivoca no lo hace por poco, y conviene leerla como
# "este partido tiene techo alto", no como "este partido se dispara".
# LEER ESTA MARCA CON LA FUERZA QUE TIENE HOY, QUE ES MENOS DE LA QUE TUVO. Cuando
# se introdujo separaba x11.1; ahora x3.5 sobre una tasa base del 23.7%. Sigue
# informando —50% contra 14.3%— pero ya no es un aviso fuerte. Se barrieron otra
# vez ~30 variables de [6] y [7] y ninguna combinación robusta la mejora: la única
# que aparece es HR >= 104 (50%, x4.3), descartada porque J y N son los dos
# partidos con MÁS HR del conjunto (116) y acabaron en 3 y 2 carreras.
# LO QUE SIGUE SIN CAPTURAR: M, I1 y T1, que rebasaron el techo sin cumplir las dos
# condiciones. M lo hizo además con el PIC POR DEBAJO del CP — ninguna regla que
# empiece por PIC > CP lo verá nunca, y está bien que así sea: forzar la marca para
# cubrirlos obligaría a abrirla tanto que dejaría de servir.
RANGO9_ALERTA_IOF = 57.8  # el MAYOR de los dos IOF exigido para marcar
# EL MÍNIMO POR ABRIDOR, NO SOBRE EL CONJUNTO. Con un mínimo sobre los 18 juntos,
# una ficha con 9 salidas de un abridor y 0 del otro pasaría el corte y publicaría
# como "el rango de este duelo" el recorrido de un solo lanzador. Exigirlo a cada
# uno cuesta cobertura y la paga: de los 45 ejecutores, 8 fichas (A-H) traen
# 'ultimas9' de seis columnas, sin marcadores, y ahí el renglón dice N/A en vez de
# inventar. Y (6 salidas), H1 (7) y K1 (6) sí entran: 5 es suficiente para un
# percentil, y descartarlas por no llegar a 9 tiraría duelos completos.


# ============================================================
# CPA — CARRERAS PROMEDIO SEGÚN ABRIDOR
# ============================================================
# QUÉ ES. La suma de dos medias: las carreras que ha RECIBIDO cada equipo en las
# salidas de su abridor de hoy (columna 7 de ultimas9), promediadas por salida.
# CPA = media(permitidas por el equipo visitante) + media(permitidas por el local)
# Sale de las mismas filas que el Rango y exige el mismo mínimo (RANGO9_MIN = 5
# salidas con marcador A CADA abridor); si el Rango no se puede calcular, tampoco
# hay CPA.
#
# QUÉ NO ES. No es el Rango ni una versión resumida suya: el Rango CRUZA lo que un
# lado anota contra lo que el OTRO permite, y el CPA no cruza nada —es la lectura
# más pobre que admiten esas filas—. Tampoco es el CP, que promedia los últimos 5
# partidos del EQUIPO sin mirar quién lanzaba, ni el PIC, que sale del IAB y no
# toca marcadores.
#
# LO QUE ESTÁ MEDIDO, sobre 80 fichas con marcador (I..L3, sin A-H por falta de
# columnas de marcador, sin M3-Q3, y sin I1/J1 por ser duplicados de A1/F1):
#
#   CPA contra el TOTAL REAL del partido
#       Pearson r = 0.377   (R2 = 0.142)     Spearman = 0.357
#       sin el 22-0 de N2:  r = 0.336
#       media CPA 9.61  ·  media total real 8.89  ->  sesgo +0.73
#       error absoluto medio 3.72 carreras
#       terciles:  CPA 4.6-8.7 -> 6.62 reales · 8.8-10.3 -> 9.42 · 10.3-15.0 -> 10.50
#
#   media de UN lado contra las carreras REALES del rival (160 observaciones)
#       Pearson r = 0.205   (R2 = 0.042)     Spearman = 0.199
#       terciles: 1.33-4.11 -> 4.08 reales · 4.12-5.33 -> 3.98 · 5.38-8.56 -> 5.26
#
# CÓMO SE LEE ESO. El agregado (los dos lados sumados) ordena: sus terciles son
# monótonos y separan ~3.9 carreras entre el tercio bajo y el alto. El lado suelto
# NO ordena —el tercil bajo tiene MÁS carreras reales que el medio—, así que el
# reparto por equipo no se publica y no debe usarse. Y ni siquiera el agregado
# predice un partido: 0.14 de varianza explicada con 3.72 de error absoluto es un
# marco de referencia, no una previsión. Por eso el renglón es de CONTEXTO.
#
# EL SESGO NO SE CORRIGE EN LA CIFRA. El +0.73 está medido sobre las mismas 80
# fichas de las que sale, y restarlo dejaría un número calibrado a su propia
# muestra que ya no sería la media de nada. Se documenta aquí y quien lea el
# renglón lo aplica de cabeza.
CPA_SESGO = 0.73   # carreras que el CPA sobreestima el total real (NO se aplica)
# ------------------------------------------------------------------
# RESCATE DE Over 3.5 POR CPA — el ÚNICO uso del CPA que decide algo publicado.
# QUÉ HACE. Un caso de equipo "Over 3.5" que había disparado y se quedaba fuera
# del renglón "Resultado" vuelve a entrar si el entorno de carreras de los dos
# abridores lo respalda: CPA del partido >= 10.0 Y CPA del rival >= 5.0.
# POR QUÉ ESAS DOS Y ESE VALOR. Se eligieron por respaldo en DOS escalas
# distintas, que es lo que faltaba en los cortes que probamos antes:
#   · sobre los 19 casos "Over 3.5" retirados (base 12/19, 63%):
#         CPA partido >= 10.0   9/11  82%   |  por debajo  3/8  38%
#         CPA rival   >=  5.0  10/13  77%   |  por debajo  2/6  33%
#   · sobre las 164 observaciones de equipo con marcador (base 99/164, 60.4%):
#         CPA rival >= 5.0                 51/75  68%
#         CPA partido >= 10.0              50/72  69%
#         las dos a la vez                 40/53  75%
# Un corte que solo funciona en la muestra pequeña es ajuste; éste sube en las dos.
# POR QUÉ EL CPA DEL PARTIDO Y NO SOLO EL DEL RIVAL. Contra las carreras que anota
# un equipo, el CPA del partido correlaciona +0.281 y el del rival +0.210. Es
# contraintuitivo —lo que anotas debería depender de lo que concede el rival— y
# dice qué hay dentro de la columna: el CPA no mide defensa, mide NIVEL DE
# CARRERAS del entorno de ese abridor, y por eso la suma informa más que un lado.
# LO QUE NO HACE. No toca los Over 3.5 que YA se publican (van 14/17, 82.4%): ahí
# el único corte que arregla los fallos es CPA rival >= 4.0, y ese corte no
# discrimina NADA en población (61% contra un fondo de 60.4%) — es un hueco de 17
# observaciones. Y no crea Under 3.5: la línea está sesgada al Over (60.4% de los
# equipos anotan >=4) y el extremo bajo del CPA no separa (rival < 3.5 da 57%,
# rival < 2.5 se desploma a 17%, que es la forma del ruido).
# SOLO ENTRA EN CELDA VACÍA. Si el lado ya publica otra cosa, no la desplaza.
# ------------------------------------------------------------------
# FILTRO "OVER SIN SU PROPIO DUELO" — interruptor. Retira el Over de "Carreras"
# cuando el CPA no llega al CP: los abridores de hoy están apagando el marcador
# respecto a la marcha reciente de los equipos, y el Over se publica contra su
# propio duelo de pitcheo. Ver el desglose Over/Under en este mismo bloque.
# NO toca el renglón "Resultado": se aplica al imprimir "Carreras" y en ningún
# sitio más, que es exactamente el alcance sobre el que está medido.
# ACTIVO. Medido de punta a punta sobre las 82 fichas con marcador:
#       Carreras   39/48  81.2%  ->  36/41  87.8%
#       solo Over  17/21  81.0%  ->  14/14 100.0%
#       Under      22/27  81.5%  ->  sin tocar, por construcción
#       Resultado  37/44  84.1%  ->  sin tocar
#       CONJUNTO   76/92  82.6%  ->  73/85  85.9%
# RETIRA 7 PICKS: los fallos J, D2, F3, G3 y los aciertos A2, M2, S2. O sea que
# el lado retirado va 3/7 (43% de aciertos), no "casi todo fallos": el filtro
# compra 6.6 puntos de tasa pagando 7 picks de 48 y tirando 3 aciertos por cada
# 4 fallos que evita. Es un cambio de VOLUMEN por TASA y hay que leerlo así.
# EL 14/14 ES LO QUE SOSTIENE LA REGLA Y ES SU PARTE MÁS FRÁGIL. No es un 100%:
# es la ausencia de un fallo que con 14 observaciones podía no haber aparecido
# todavía. Aguantó intacto al entrar las fichas de la serie 3, que es lo único
# que hoy lo respalda además del mecanismo.
# CRITERIO DE REVISIÓN, fijado al activarlo: EL PRIMER FALLO en el lado que el
# filtro deja pasar (Over con CPA > CP) obliga a remedir la regla entera. Toda
# ella descansa en que ese lado siga limpio.
CPA_FILTRO_OVER = True
# ------------------------------------------------------------------
# LA VARIANZA COMO CONDICIÓN DEL CPA. Dos usos distintos y con signos distintos.
#
# 1) CPA_DIR_SIGMA_MIN — la DIRECCIÓN del CPA solo vale con equipos volátiles.
#    Dirección CPA - CP sobre los 79 graduables, partida por la σ del conjunto:
#         σ < 3.5    17/35   48.6%      (fondo siempre-Under de ese tramo: 69.2%)
#         σ >= 3.5   32/44   72.7%
#    Con equipos estables el CPA no solo no aporta: va POR DEBAJO del fondo. El
#    corte 3.5 no se eligió aquí — es el mismo ALIN_FILTRO_SD que el módulo ya
#    usaba para otra cosa, y parte esta muestra en 35 y 44. Eso es lo que lo
#    separa de un umbral ajustado.
#    EL CPA Y LA σ SON INDEPENDIENTES: r = +0.019 sobre las 82 fichas. Por eso
#    combinarlos añade información en vez de repetirla. (El CP sí arrastra la σ,
#    r = +0.332, y la dispersión PROPIA del CPA es el mismo dato dos veces:
#    r = +0.635 con el propio CPA, así que no se usa.)
#    AVISO GRANDE, MEDIDO DESPUÉS DE CABLEARLA. La evidencia de arriba es de
#    SEÑAL CRUDA (el signo contra la línea, sin filtros). De punta a punta, con
#    todos los filtros del módulo detrás, esta condición NO aporta y resta un
#    poco:
#         punto de partida        Carreras 36/41 87.8%   conjunto 73/85 85.9%
#         solo dirección σ>=3.5   Carreras 34/39 87.2%   conjunto 71/83 85.5%
#         solo guarda Under       Carreras 32/35 91.4%   conjunto 69/79 87.3%
#         las dos (estado actual) Carreras 30/33 90.9%   conjunto 67/77 87.0%
#    Retira 2 picks y los dos eran ACIERTOS. El motivo es que los filtros que ya
#    existen —ALIN_FILTRO_SD el primero, con el MISMO 3.5— ya se llevaban casi
#    todos los casos de σ baja, así que la condición llega tarde y solo recorta.
#    Queda ACTIVA por decisión explícita, no porque la medición la respalde:
#    poner CPA_DIR_SIGMA_MIN = 0 la desactiva sin tocar nada más.
CPA_DIR_SIGMA_MIN = 3.5
#
# 2) CPA_UNDER_SIGMA_MAX — la varianza es riesgo de UN SOLO LADO.
#    Picks publicados de "Carreras", partidos por σ:
#         Over   σ < 4.0   9/9  100%   |  σ >= 4.0   5/5  100%
#         Under  σ < 4.0  17/19  89.5% |  σ >= 4.0   5/8   62.5%
#                σ >= 4.5  1/3  33.3%  |  σ >= 5.0   0/2   0%
#    Un Under muere con un solo partido desbocado; al Over la volatilidad le da
#    igual. Los CINCO fallos que quedaban en Carreras son los cinco Under, y los
#    dos peores son I1 (σ 5.92, salieron 15) e I3 (σ 6.08, salieron 11).
#    CORRECCIÓN, y afecta a la evidencia de arriba: el registro de marcadores por
#    ejecutor da a I1 un partido PROPIO (3-2 = 5 sobre línea 7.5), no el 10-5 = 15
#    que trae su ficha copiado de A1. Con ese marcador I1 es un ACIERTO del Under,
#    no un fallo, y esta tabla se apoya en un negativo que no existe. Lo mismo con
#    J1, que la ficha copia de F1. Las dos únicas discrepancias ficha/registro son
#    esas. El barrido de abajo NO está rehecho con la corrección.
#    POR QUÉ 4.0 Y NO 5.0. El corte 5.0 retira 2 fallos y CERO aciertos y se ve
#    perfecto, pero descansa en DOS observaciones y cae en el hueco justo debajo
#    de I1 e I3 con el siguiente valor en 4.11: es la misma forma de sobreajuste
#    que se rechazó para los Over 3.5 publicados, y aceptarla aquí solo porque el
#    resultado gusta sería incoherente. El 4.0 tiene 8 observaciones a su derecha.
#    LO QUE CUESTA, y hay que leerlo entero: aislada retira 8 Under (5 aciertos y
#    3 fallos); junto a la condición de dirección son 6 aciertos y 2 fallos. Sube
#    la tasa y baja el volumen; no es gratis, y con la dirección activa lo es
#    menos todavía.
#      barrido completo, para cuando haya más fichas:
#         >= 4.00  retira 8 (5 ok, 3 fallo)  Carreras 31/33 93.9%  conj 88.3%
#         >= 4.25  retira 4 (2 ok, 2 fallo)  Carreras 34/37 91.9%  conj 87.7%
#         >= 4.50  retira 3 (1 ok, 2 fallo)  Carreras 35/38 92.1%  conj 87.8%
#         >= 5.00  retira 2 (0 ok, 2 fallo)  Carreras 36/39 92.3%  conj 88.0%
CPA_UNDER_SIGMA_MAX = 4.0
#
# QUÉ REVISAR SEGÚN ENTREN PARTIDOS (los tres criterios, juntos y por escrito):
#   · CPA_FILTRO_OVER: el PRIMER Over con CPA > CP que falle obliga a remedir la
#     regla entera. Hoy ese lado va 14/14 y es lo único que la sostiene.
#   · CPA_DIR_SIGMA_MIN: vigilar que el tramo σ < 3.5 siga por debajo del fondo.
#     Si sube al nivel del tramo alto, la condición sobra.
#   · CPA_UNDER_SIGMA_MAX: rehacer el barrido de arriba cada ~20 Under nuevos. Si
#     el tramo 4.0-4.5 se llena de aciertos, subir el corte a 4.5 o 5.0; si el
#     tramo por debajo de 4.0 empieza a fallar, el corte no era la variable.
CPA_RESCATE_LINEA   = 3.5    # solo la línea 3.5; los "Over 4.5" retirados van 1/8
CPA_RESCATE_PARTIDO = 10.0   # CPA de los dos abridores sumado
CPA_RESCATE_RIVAL   = 5.0    # CPA del lado contrario (lo que concede el rival)
# ------------------------------------------------------------------
# INTERRUPTOR DE DIRECCIÓN. Gobierna UNA sola línea del módulo: la que fija _dir
# del renglón "Carreras" en [7], hoy _pic["total_iab"] > _cp. Nada más lo lee.
#   "pic"      comportamiento actual, el módulo no cambia en nada
#   "cpa"      CPA - CP decide siempre
#   "regimen"  CPA - CP decide SOLO con Oscilación de EFE Alta; PIC en el resto
#   "regimen_ctp"  igual, pero con CTP - CP en lugar de CPA - CP en Alta
#                  MEDIDO Y DESCARTADO: mueve una ficha y a peor. Ver CPA_*.
# ACTIVO EN "regimen". "pic" se conserva y devuelve el módulo byte a byte al
# comportamiento anterior: es la vuelta atrás si el régimen Alta no aguanta al
# crecer la muestra, y es como se midieron los otros dos modos.
#
# LOS TRES MODOS, CORRIDOS ENTEROS sobre las 80 fichas con marcador —no el signo
# suelto: el pick que sale por el otro extremo, con pivote, despivote y filtros
# aplicados—:
#       modo       publica   acierto        Over          Under
#       pic          47      35/45  77.8%   17/23  74%    18/22  82%
#       cpa          50      38/48  79.2%   14/14 100%    24/34  71%
#       regimen      48      38/46  82.6%   17/21  81%    21/25  84%
#
# EL MODO GLOBAL TAMBIÉN SUBE, y hay que decirlo, pero lo hace a lo bruto: cambia
# 17 fichas, recupera 4 fallos y ROMPE 2 aciertos (A2 y M2, las dos con Oscilación
# Neutra, que es justo el régimen donde el PIC es el mejor de los dos), y de los 6
# picks que añade fallan 4 (G2, I, M, S1: Neutra o Baja). Sube la media moviendo
# fichas que el mecanismo no dice que haya que mover.
#
# EL MODO POR RÉGIMEN toca TRES fichas, las tres de Oscilación Alta: V2 y X2 eran
# fallos y pasan a acierto, y O2 no publicaba y ahora publica y acierta. NO ROMPE
# NINGÚN ACIERTO. Cero fichas movidas fuera del régimen donde está medido que el
# PIC no aporta. Es la misma predicción del mecanismo, sin una ficha de más.
#
# LO QUE SIGUE SIN ESTAR RESUELTO. Tres fichas movidas es una muestra de tres. El
# 82.6% no es "el módulo ahora acierta más": es el 77.8% de siempre más dos
# aciertos que caben en un pañuelo. Lo que sostiene el cambio no es ese número,
# es que la condición se eligió por mecanismo ANTES de mirar qué fichas movía y
# que no tocó nada fuera de ella.
CPA_DIRECCION_MODO = "regimen"
#
# ------------------------------------------------------------------
# MEDIDO CONTRA LOS PICKS, que es lo que importa. Mismas 80 fichas; "Carreras"
# publica dirección en 47 y 45 tienen resultado (2 push): 35/45, 77.8%.
#
# LO QUE SEPARA:  CPA - CP, con umbral CERO
#       CPA >  CP    22/24   91.7%
#       CPA <= CP    13/21   61.9%
# Y TODA LA SEPARACIÓN VIVE EN EL LADO OVER:
#       Over   con CPA >  CP   14/14   100%
#       Over   con CPA <= CP    3/9     33%
#       Under  con CPA >  CP    8/10    80%
#       Under  con CPA <= CP   10/12    83%   <- no separa nada
# De los 10 fallos, 6 son Over con CPA <= CP (D2, F3, G3, J, V2, X2). El coste de
# marcarlos son 3 aciertos Over.
#
# EL MECANISMO, que es lo que hace la regla preferible al ajuste. Un Over pide que
# el partido corra MÁS de lo normal. El CP dice cuánto ha corrido el EQUIPO en sus
# últimos 5; el CPA, cuánto han corrido las salidas de LOS DOS ABRIDORES de hoy.
# Cuando el CPA queda por debajo del CP, los abridores de este partido están
# apagando el marcador respecto a la marcha del equipo, y el Over se publica
# contra su propio duelo de pitcheo. En el Under ese contraste no dice nada: un
# Under no necesita que el duelo sea mejor de lo normal, le basta con que no sea
# peor. Es el mismo signo, el mismo umbral cero y la misma lógica que
# RANGO9_ALERTA_PIC_CP, con el CPA en el sitio del PIC.
#
# NO ES EL |PIC - CP|. Sobre estas 45 fichas el disc de CARRERAS no separa
# (|PIC-CP| < 2 -> 78%, >= 2 -> 78%), y dentro de las 12 con |PIC-CP| >= 4 el
# CPA vuelve a partirlas 7/7 contra 3/5. Son lecturas distintas: el PIC sale del
# IAB y no toca marcadores, el CPA es marcador puro.
#
# LO QUE NO SIRVE: el reparto por lado en los CASOS SIN PUBLICAR. Sobre los 26
# "Equipo Over X.5" retirados (12 aciertan, 46.2%), el CPA del rival —las
# carreras que el rival concede, o sea lo que este equipo debería anotar— da
# 0/6 cuando no llega a la línea y 12/20 cuando la pasa. Parece un veto, pero al
# separar por línea se ve que casi todo el efecto es la LÍNEA: las de 3.5 van
# 11/18 (61%) y las de 4.5 van 1/8 (12%), y dentro de cada una el CPA apenas
# mueve. En los 19 "Equipo Gana" retirados no hay nada que rescatar: van 3/19
# (15.8%), el filtro ya acierta al retirarlos.
#
# ------------------------------------------------------------------
# COMO GENERADOR DE DIRECCIÓN: CPA - CP contra PIC - CP, evaluado desde cero
# sobre las 80 fichas (78 con resultado, 2 push), sin filtrar por lo publicado y
# midiendo el signo contra la LÍNEA DE MERCADO:
#       CPA - CP > 0 -> Over      49/78   62.8%   (Over 28/48 · Under 21/30)
#       PIC - CP > 0 -> Over      44/78   56.4%   (Over 27/51 · Under 17/27)
#       CPA vs línea              43/78   55.1%
#       PIC vs línea              43/78   55.1%
#       CP  vs línea              37/78   47.4%
#       SIEMPRE Under             41/78   52.6%   <- el fondo contra el que se mide
# CARA A CARA, en las 23 fichas donde los dos signos discrepan: CPA 14, PIC 9.
# Sin el 22-0 de N2: CPA 62%, PIC 57%.
#
# LO QUE ESO VALE Y LO QUE NO. El 14-9 tiene p = 0.41: no separa a nadie. Contra
# el azar puro, el CPA sí llega (49/78, p = 0.03) y el PIC no (44/78, p = 0.31),
# pero el fondo real no es el azar sino "siempre Under" (52.6%), y sobre ESE fondo
# el CPA gana 10 puntos con 78 observaciones. Es una ventaja, no un veredicto.
#
# EL DATO QUE PESA MÁS QUE EL MARCADOR GLOBAL: en los DOS la precisión CAE cuando
# la brecha CRECE, que es justo al revés de lo que hace una señal direccional.
#       |CPA-CP|  chica 19/26 73%   media 16/26 62%   grande 14/26 54%
#       |PIC-CP|  chica 16/25 64%   media 14/25 56%   grande 14/28 50%
# Una brecha grande no dice "Over con fuerza": dice que las dos lecturas no se
# entienden. Ni CPA-CP ni PIC-CP son generadores de dirección; son medidas de
# COHERENCIA, y así es como el módulo ya usa la del PIC (UMB_CONF_ALTA, UMB_J_DISC,
# RANGO9_ALERTA_PIC_CP). El CPA hereda esa misma naturaleza, no otra.
#
# Y NINGUNO ES LA FUENTE DEL ACIERTO PUBLICADO. Sobre las 45 fichas con pick y
# resultado: el pick va 35/45 (78%), CPA-CP 32/45 (71%) y PIC-CP 30/45 (67%). El
# pick coincide con el signo del PIC en 39/47 y con el del CPA en 26/47 —el PIC
# está dentro de la maquinaria y el CPA no—, y aun así el pick le saca 11 puntos.
# Lo que separa no es el signo de ninguna de las dos: son los filtros.
#
# ------------------------------------------------------------------
# CPFA, CFB Y CTP — LAS DOS VENTANAS Y EL COMPUESTO
#
# TRES CANTIDADES QUE SE CONFUNDEN CON FACILIDAD. Las dos primeras son de la
# MISMA columna leída en sitios distintos; la tercera las junta:
#
#   CPFA  ultimas9, columna 6. Lo que ANOTA el equipo de cada abridor en las 9
#         salidas de ESE abridor, los dos lados sumados. Ventana: el abridor.
#   CFB   resultados_*, últimos 5. Lo que ANOTA cada equipo por partido con
#         cualquier abridor, los dos lados sumados. Ventana: el equipo.
#         Es la MITAD OFENSIVA DEL CP —CP = (CFB + CCB)/2— y por eso comparte
#         con él fuente y ventana exactas, que es lo que hace comparable
#         cualquier cosa contra el CP.
#   CTP   (CPA + CFB) / 2. Media del pitcheo reciente del ABRIDOR y la ofensiva
#         reciente del EQUIPO. Mezcla las dos ventanas a propósito.
#
# CPFA Y CFB NO SON LA MISMA COSA y coincidir sería casualidad: el CPFA aísla los
# partidos del abridor de hoy, el CFB incluye todos los del equipo. N2: CPFA 6.00
# contra CFB 9.00.
#
# EL CFB SE CALCULA DESDE resultados_*, NO DESDE cf_cc_*. El campo cf_cc_* es un
# resumen que NO cuadra con los resultados en 12 de las 95 fichas: en A..H acumula
# 10 partidos en vez de 5, y en I, R, W2 y X1 hay erratas de 1-2 carreras. El
# módulo nunca lo lee —el CP sale de resultados_*—, así que no contamina nada
# publicado, pero tomar el CFB de ahí habría metido el error en el compuesto.
#
# CONTRA EL TOTAL REAL (79 fichas graduables, media real 8.86):
#       CPA    media  9.54   sesgo +0.68   r = +0.394   MAE 3.72
#       CTP    media  9.07   sesgo +0.21   r = +0.308   MAE 3.64
#       CP     media  8.72   sesgo -0.14   r = +0.031   MAE 3.89
#       CFB    media  8.60   sesgo -0.26   r = -0.000   MAE 3.96
#       CPFA   media  8.35   sesgo -0.51   r = -0.058   MAE 3.98
# LAS DOS LECTURAS OFENSIVAS SUELTAS NO VALEN: CFB da r = -0.000 y CPFA r = -0.058
# contra el total. Y no es raro: esas carreras se anotaron contra pitcheos ajenos
# que hoy no juegan. Solo el CPA, que mide al abridor que SÍ lanza hoy, ordena.
#
# ¿PROCEDE EL CTP EN LUGAR DEL CP COMO REFERENCIA? NO. Medido sobre los 79
# graduables —los 82 con marcador real menos I1 (linea 0, sin total de mercado) y
# menos los push E3 y H3—, con el CPA de señal y sin separar por oscilación:
#
#       CPA vs CTP     40 aciertos  39 fallos    50.6%
#       CPA vs CP      49 aciertos  30 fallos    62.0%      <- vigente
#       fondo siempre-Under                      53.2%
#
# Discrepan en 17 fichas: el CTP acierta 4 y el CP acierta 13. Por régimen el CP
# gana en los tres: Alta 11/14 contra 7/14, Neutra 26/45 contra 24/45, Baja 12/20
# contra 9/20. El CTP como referencia no llega ni al fondo.
#
# COMO SEÑAL CONTRA EL CP (el uso inverso) el CTP tampoco mejora nada:
#       CTP - CP   48/79  60.8%       CPA - CP   49/79  62.0%
#       CFB - CP   46/79  58.2%
# Ojo con el CFB aquí, porque su cifra engaña: CFB > CP equivale por álgebra a
# CFB > CCB —comprobado en las 95—, o sea a que los dos equipos juntos hayan
# anotado más de lo que recibieron. Eso no pregunta si el partido es alto o bajo:
# dos equipos que van 2-1 y dos que van 8-7 caen del mismo lado.
#
# EL MODO "regimen_ctp" QUEDA MEDIDO Y DESCARTADO. Con el CTP en lugar del CPA en
# Oscilación Alta mueve UNA ficha (V2: Under 9.0 acierta -> Over 9.0 falla) y el
# conjunto baja de 82.9% a 81.7%. Se conserva el modo para poder repetir la
# comparación cuando crezca la muestra, no porque haya nada que activar.
#
# NOTA HISTÓRICA, para que nadie recalcule y se asuste. Antes de esta corrección
# el módulo llamaba CTP a (CPFA + CPA)/2 —las dos columnas de ultimas9, que por
# álgebra son el total medio de los partidos que lanzaron esos dos abridores—. Esa
# cantidad da, sobre las mismas 79: r = +0.316 contra el total y 52/79 (65.8%)
# como señal contra el CP, el mejor número de dirección del bloque; su régimen
# Alta va 13/14. NO ES EL CTP y ya no se calcula, pero el dato queda escrito
# porque es la mejor pista suelta que ha salido de aquí y merece volver a mirarse.
#
# ------------------------------------------------------------------
# EL DISCRIMINADOR: OSCILACIÓN DE EFE. Partidas las 78 fichas por osc_partido, el
# reparto deja de ser "uno es algo mejor que el otro" y pasa a ser DOS RÉGIMENES.
#
#   OSCILACIÓN ALTA   n = 14   (fondo siempre-Under 8/14, 57%)
#       CPA - CP     11/14   79%      (Over 6/9 67%  ·  Under 5/5 100%)
#       PIC - CP      5/14   36%      (Over 4/11 36% ·  Under 1/3  33%)
#       cara a cara en las 6 que discrepan:   CPA 6  ·  PIC 0
#
#   OSCILACIÓN NEUTRA n = 44   (fondo 25/44, 57%)
#       PIC - CP     29/44   66%      (Over 16/28 57% ·  Under 13/16 81%)
#       CPA - CP     26/44   59%      (Over 13/25 52% ·  Under 13/19 68%)
#       cara a cara en las 13 que discrepan:  PIC 8  ·  CPA 5
#
#   OSCILACIÓN BAJA   n = 20   (fondo 8/20, 40%)
#       CPA - CP     12/20   60%      (Over 9/14 64% ·  Under 3/6 50%)
#       PIC - CP     10/20   50%      (Over 7/12 58% ·  Under 3/8 38%)
#       cara a cara en las 4 que discrepan:   CPA 3  ·  PIC 1
#
# EL MECANISMO, y es directo. El PIC sale del IAB, que se construye con la TARJETA
# DE TEMPORADA del abridor. El CPA sale exclusivamente de los MARCADORES de sus
# últimas salidas. La Oscilación mide precisamente cuánto se separa la curva
# reciente de cada abridor de su propia EFE de temporada. Cuando esa separación es
# ALTA la tarjeta ha dejado de describir al lanzador que sale hoy, y con ella se
# cae el PIC —36%, POR DEBAJO del fondo siempre-Under, o sea que en ese régimen
# apunta al revés—; el CPA, que no mira la tarjeta, es lo único que queda en pie.
# Con la Oscilación Neutra pasa lo contrario: la tarjeta describe bien, y el PIC,
# que ve más cosas del partido, recupera la ventaja.
#
# LO QUE ESTO AGUANTA. El 6-0 del cara a cara en Alta es lo más fuerte que hay
# aquí (p = 0.031) y el 11/14 del CPA roza (p = 0.057); el 5/14 del PIC por sí
# solo no es significativo (p = 0.42) —lo que dice no es "el PIC falla" sino "el
# PIC no aporta"—. Y son tres cortes por dos señales mirados a la vez sobre 78
# fichas: catorce observaciones en la celda que decide. La coherencia del
# mecanismo es lo que lo hace publicable como hallazgo; la muestra, no.
# EL RÉGIMEN BAJA NO ESTÁ RESUELTO: los dos rondan el azar y el fondo se invierte
# (40% Under), así que ahí no hay lectura que dar todavía.
#
# CONCLUSIÓN OPERATIVA. No sustituir PIC-CP por CPA-CP en ningún sitio donde hoy
# decida dirección: en Neutra —52 de las 80 fichas— el PIC es el mejor de los dos,
# y ése es el régimen dominante. Lo que sí está medido es que en OSCILACIÓN ALTA
# la lectura del PIC no vale y la del CPA sí, que es una condición que el módulo
# ya sabe calcular y ya usa en otros casos (ver los _k_osc / _ko_osc / _dg_osc).
# Lo otro medido a favor del CPA es OTRA cosa —marcar el Over que se
# publica contra su propio duelo de pitcheo, arriba— y ahí sigue siendo lo único
# que vale la pena vigilar.
#
# NADA LO CONSUME TODAVÍA. El CPA se imprime en [6] y ahí termina. La regla
# Over + CPA <= CP está para vigilarse, NO cableada: 23 Over con marcador es
# muestra corta, un 14/14 no se cree, y el umbral cero es el único punto del
# barrido que no se eligió mirando el resultado. Revisar con ~40 Over.


def _percentil(xs, p):
    """
    Percentil por interpolación lineal entre los dos puntos vecinos. No se usa
    statistics.quantiles porque su reparto de posiciones cambia entre versiones
    de Python y este número acaba impreso en un informe.
    """
    xs = sorted(xs)
    if not xs:
        return None
    if len(xs) == 1:
        return float(xs[0])
    i = (len(xs) - 1) * float(p)
    lo = int(i)
    hi = min(lo + 1, len(xs) - 1)
    return float(xs[lo]) + (float(xs[hi]) - float(xs[lo])) * (i - lo)


# ============================================================
# [3e-bis] CHEQUEO DE DATOS DE ENTRADA DEL EJECUTOR
# ------------------------------------------------------------
# POR QUÉ EXISTE. El modelo degrada en silencio. Cuando falta un dato, cada
# función hace lo razonable —el IOF encoge, el Rango dice N/A, la EFE efectiva
# cae al bullpen— y el informe sale igual de limpio que uno completo. Eso está
# bien para no reventar, y es pésimo para leer: I1 publicó "Under 10.0 (mod)"
# con 'linea': 0 en la ficha, o sea que el número contra el que se apuesta lo
# puso el modelo y NO el mercado, y nada en el informe lo gritaba. Este renglón
# existe para que un hueco de entrada se vea ANTES de leer los picks.
#
# NO ES UN FILTRO. No retira nada ni cambia ninguna salida: sólo dice qué falta.
# La decisión de apostar con datos incompletos es de quien lee.
#
# QUÉ CUENTA COMO FALTA, y qué no. Se avisa de lo que el modelo consume de
# verdad. Los campos que sólo se imprimen no entran: un 'ultimo_juego' vacío no
# cambia un pick y saturaría el renglón. Las 'ultimas9' se miran en dos niveles
# porque las dos carencias son distintas y se arreglan en sitios distintos:
#   - POCAS SALIDAS  -> abridor con historial corto; no hay nada que buscar.
#   - SIN MARCADORES -> la ficha trae 6 columnas en vez de 8. Es formato, y se
#     puede completar. Sin ellos no hay Rango, que es un renglón entero.
CHK_ULTIMAS9_MIN = RANGO9_MIN   # mismo mínimo que exige el Rango, no otro
CHK_BATEADORES   = 9


def chequeo_datos(mercado, totales=None):
    """
    Inventario de huecos en la ficha. Devuelve (completo, faltas).

    faltas  lista de textos cortos, ya ordenada de más a menos grave: primero lo
            que afecta a los dos lados (la línea), después cada lado.

    Nunca lanza: una ficha rota tiene que poder describirse.
    """
    faltas = []
    mercado = mercado or {}
    fund = mercado.get("fundamentales") or {}

    # --- Línea de totales. La más grave: sin ella el pick de Carreras se
    # publica contra una línea inventada por el modelo, y además ningún filtro
    # que use la línea llega a mirarlo.
    try:
        _lin = float((totales or {}).get("linea"))
    except (TypeError, ValueError):
        _lin = None
    if not _lin:
        faltas.append("LINEA de totales")

    if not fund:
        faltas.append("bloque 'fundamentales' entero")
        return (False, faltas)

    lz = fund.get("lanzadores") or {}
    pens = fund.get("bullpen") or {}
    for lado, etq in (("visitante", "vis"), ("local", "loc")):
        hue = []

        # --- Abridor ---
        ab = lz.get(lado) or {}
        if not ab:
            hue.append("abridor")
        else:
            for campo, nom in (("nombre", "nombre"), ("efe", "EFE"),
                               ("whip", "WHIP"), ("fip", "FIP"), ("ip", "IP")):
                if not ab.get(campo):
                    hue.append("pitcher:" + nom)
            u9 = ab.get("ultimas9") or []
            if len(u9) < CHK_ULTIMAS9_MIN:
                hue.append("salidas abridor ({} de {})".format(
                    len(u9), CHK_ULTIMAS9_MIN))
            elif not any(f and len(f) >= 8 for f in u9):
                hue.append("marcadores en ultimas9 (sin Rango)")

        # --- Alineación ---
        # SE MIRA LA PROYECTADA SI LA HAY, y solo entonces la cruda. Desde que
        # el platoon se retiro, 'alineacion_*' cruda ya no entra en las fichas
        # con proyeccion: seguir exigiendola marcaba un hueco en las 35 por un
        # dato que el motor ya no consume. El hueco de verdad es no tener
        # NINGUNA de las dos.
        alp = fund.get("alineacion_proj_" + lado) or []
        al = fund.get("alineacion_" + lado) or []
        if alp:
            if len(alp) < CHK_BATEADORES:
                hue.append("alineacion proyectada ({} de {} bateadores)".format(
                    len(alp), CHK_BATEADORES))
            # Sin OBP+SLG el IOF proyectado pierde su metrica de mas peso.
            if sum(1 for b in alp if len(b) > 16 and b[15] and b[16]) < len(alp):
                hue.append("OBP/SLG de algun bateador")
        elif not al:
            hue.append("alineacion")
        else:
            if len(al) < CHK_BATEADORES:
                hue.append("alineacion ({} de {} bateadores)".format(
                    len(al), CHK_BATEADORES))
            # OPS en blanco deja al IOF sin su métrica de más peso.
            if sum(1 for b in al if len(b) > 2 and b[2]) < len(al):
                hue.append("OPS de algun bateador")

        # --- Bullpen ---
        pen = _agg_bullpen(pens.get(lado), ab.get("nombre"),
                           (fund.get("bullpen_proj") or {}).get(lado))
        if pen is None:
            hue.append("bullpen")
        elif pen.get("proy"):
            # La proyeccion no tiene "muestra corta": el volumen de entradas
            # que reporta es la carga de esta noche, no el historial.
            if (pen.get("n") or 0) < 4:
                hue.append("bullpen proyectado corto ({} brazos)".format(
                    pen.get("n")))
        elif (pen.get("ip") or 0) < UMB_IP_PEN_MIN:
            hue.append("bullpen corto ({:.0f} IP)".format(pen["ip"]))
        elif not pen.get("filtrado", True):
            hue.append("bullpen sin filtrar rotacion")

        # --- Proyección agregada RETIRADA de los datos de entrada. Ya no se
        # marca como hueco: el bloque salio de las fichas a proposito, y
        # exigirlo marcaria un hueco en todas por un dato que no existe.
        # Lo que alimentaba —contraste RUN, WHIP proyectado, carreras sucias—
        # simplemente deja de calcularse; analizar_proyeccion(None, ...)
        # devuelve None y la fuerza no recibe sus puntos.

        # --- Historial del equipo ---
        if not mercado.get("resultados_" + lado):
            hue.append("resultados 5P")
        if not mercado.get("racha_" + lado):
            hue.append("racha")

        if hue:
            faltas.append("{}: {}".format(etq, ", ".join(hue)))

    return (not faltas, faltas)


def rango9(lanzadores):
    """
    Banda de totales por convolución cruzada de las salidas de los dos abridores.
    Ver el bloque de constantes RANGO9_*.

    lanzadores  el dict fundamentales["lanzadores"], con "visitante" y "local".

    Devuelve None si no hay banda, o dict con la banda. Cuando NO se puede
    calcular devuelve un dict con "lo" a None y "motivo" explicando por qué: las
    dos causas —la ficha no trae marcadores, o los trae pero no hay salidas
    suficientes— mandan a revisar sitios distintos y el renglón tiene que
    distinguirlas. Con banda, "motivo" es None.

      lo, hi    banda p20-p80 de las sumas cruzadas, redondeada a 0.1
      mediana   mediana de las sumas cruzadas
      n         salidas leídas en total (lo que el renglón anuncia)
      n_vis     salidas del abridor visitante
      n_loc     salidas del abridor local
      n_pares   sumas cruzadas de las que salen los percentiles
      sumas     la lista completa, ordenada (para auditar el renglón)
      cpa       CARRERAS PROMEDIO SEGÚN ABRIDOR: cpa_vis + cpa_loc
      cpa_vis   carreras RECIBIDAS por el equipo visitante, por salida de su
                abridor (media de la columna 7 de sus ultimas9)
      cpa_loc   lo mismo del lado local
      cpfa      CARRERAS PROMEDIO A FAVOR SEGÚN ABRIDOR, el espejo del CPA:
                lo que cada equipo ANOTA por salida de su abridor (columna 6),
                los dos lados sumados. El CPA lee la columna 7 del mismo
                registro: uno mide cómo responde su ofensiva cuando sale ese
                abridor, el otro lo que su lado concede. Coinciden solo por
                casualidad.
    El CTP no sale de aquí: mezcla el CPA de este registro con el CFB, que vive
    en resultados_* y no en ultimas9. Se compone en render(). Ver el bloque CPA_*.

    SOBRE EL CPA. Sale de las MISMAS filas que la banda, pero no es la banda: la
    banda cruza lo que un lado anota contra lo que el otro permite; el CPA solo
    promedia lo que cada equipo RECIBIÓ en las aperturas de su abridor y suma los
    dos lados. Es la lectura más pobre posible de esas filas —una media, sin
    cruzar nada— y por eso se publica como cifra de contexto en [6] y no gobierna
    nada. Ver el bloque de constantes CPA_* para lo que está medido de él.
    """
    def _falta(motivo):
        return {"lo": None, "hi": None, "motivo": motivo}

    lanzadores = lanzadores or {}
    por_lado = {}
    for lado in ("visitante", "local"):
        anota, permite = [], []
        filas = ((lanzadores.get(lado) or {}).get("ultimas9") or [])
        for f in filas:
            # Solo filas con las dos columnas de marcador. Una ficha de seis
            # columnas no aporta aquí, y media fila no se completa a ojo.
            if not f or len(f) < 8:
                continue
            try:
                anota.append(float(f[6]))
                permite.append(float(f[7]))
            except (TypeError, ValueError):
                continue
        if len(anota) < RANGO9_MIN:
            # Las dos causas se separan: sin ninguna fila con marcador el
            # problema es el FORMATO de la ficha (columnas que faltan); con
            # alguna, el problema es la MUESTRA (abridor con pocas salidas, un
            # debutante o un opener recién subido). Arreglos distintos.
            if not anota:
                return _falta("ficha {} sin marcadores en ultimas9".format(lado))
            return _falta("abridor {} con {} salida{} (min {})".format(
                lado, len(anota), "" if len(anota) == 1 else "s", RANGO9_MIN))
        por_lado[lado] = (anota, permite)
    # Los dos productos cruzados: lo que anota cada lado contra lo que permite el
    # OTRO. Nunca un lado contra sí mismo — eso reintroduciría el rival ajeno que
    # la cruzada existe para quitar.
    a_vis, p_vis = por_lado["visitante"]
    a_loc, p_loc = por_lado["local"]
    _cpa_vis = sum(p_vis) / len(p_vis)
    _cpa_loc = sum(p_loc) / len(p_loc)
    _cpfa_vis = sum(a_vis) / len(a_vis)
    _cpfa_loc = sum(a_loc) / len(a_loc)
    sumas = sorted([x + y for x in a_vis for y in p_loc]
                   + [x + y for x in a_loc for y in p_vis])
    n = len(sumas)
    mitad = n // 2
    return {
        "lo": round(_percentil(sumas, RANGO9_P_LO), 1),
        "hi": round(_percentil(sumas, RANGO9_P_HI), 1),
        "mediana": round(sumas[mitad] if n % 2
                         else (sumas[mitad - 1] + sumas[mitad]) / 2.0, 1),
        "n": len(a_vis) + len(a_loc),
        "n_vis": len(a_vis),
        "n_loc": len(a_loc),
        "n_pares": n,
        "sumas": sumas,
        "cpa": round(_cpa_vis + _cpa_loc, 2),
        "cpfa": round(_cpfa_vis + _cpfa_loc, 2),
        "cpa_vis": round(_cpa_vis, 2),
        "cpa_loc": round(_cpa_loc, 2),
        "motivo": None,
    }


def _fam(votos, lado):
    """
    Voto de UNA familia: mayoría simple de sus lectores. Devuelve el lado, o
    "contra", o None si empatan o si ninguno tiene dato. La abstención por empate
    es deliberada: una familia dividida no es media familia a cada lado, es una
    familia que no sabe.
    """
    a = sum(1 for x in votos if x == lado)
    c = sum(1 for x in votos if x is not None and x != lado)
    return lado if a > c else "contra" if c > a else None


def inclinacion(familias, lado, tope=None):
    """
    Nivel de inclinación a partir de los votos de las familias.
    'tope' fuerza el nivel hacia abajo cuando algo invalida la lectura.
    """
    a = sum(1 for f in familias if f == lado)
    c = sum(1 for f in familias if f == "contra")
    if not (a + c):
        return {"nivel": "N/D", "a": 0, "c": 0, "pct": None, "tope": None}
    pct = 100.0 * a / (a + c)
    niv = ("Alta" if pct >= INCL_ALTA else
           "Media" if pct >= INCL_MEDIA else "Baja")
    if tope:
        niv = tope
    return {"nivel": niv, "a": a, "c": c, "pct": round(pct), "tope": tope}


def predictor_iab(fund, linea_5p=None):
    """
    PIC. Dos lecturas del mismo partido, con dos entradas distintas y a propósito:

      DIRECCIÓN  <- IAB medio (solo abridores). Es el que SEPARA: sus
                    predicciones quedan a 2.84 carreras del hándicap de media,
                    frente a 1.53 del índice efectivo. Una dirección necesita
                    distancia a la línea, y mezclar el IPEN —que es plano— la
                    comprime hasta volverla una moneda al aire.
      CARRERAS   <- IEF medio (abridor + bullpen, ponderados por las entradas
                    previstas de cada uno, igual que _efe_efectiva). Es el que
                    ACIERTA EL NÚMERO: el bullpen lanza el 41% de las entradas y
                    dejarlo fuera mete un sesgo sistemático. Sobre los 9 de
                    control el sesgo cae de +1.20 a +0.66 y la banda pasa a
                    cubrir 6/9, que es el ~68% que le toca.

    Devuelve None sin los dos abridores. Si falta el bullpen de un lado, ese lado
    cae al IAB solo: es lo que hay, y es mejor que inventar un IPEN neutro.

    Salida:
      total      carreras previstas — la cifra que se publica (base IEF)
      total_iab  la del IAB solo, de la que sale la dirección
      dir        Over/Under contra el hándicap del 5P
      contradice el total IEF cae al lado OPUESTO de la dirección. No es un
                 error: significa que el bullpen es lo que cambia el partido.
      vis/loc    reparto por equipo — NO se imprime, no es fiable (ver PIC_*)
    """
    if not fund:
        return None
    iab_vis, iab_loc = fund.get("iab_vis"), fund.get("iab_loc")
    if not iab_vis or not iab_loc:
        return None
    iv, il = iab_vis["valor"], iab_loc["valor"]
    medio = (iv + il) / 2.0
    total_iab = max(PIC_MIN, min(PIC_MAX,
                    PIC_ANCLA_TOTAL - PIC_PENDIENTE * (medio - 50.0)))

    # --- índice EFECTIVO por lado: abridor y bullpen segun entradas previstas ---
    def _ief(sfx, iab_val):
        pen = fund.get("ipen_" + sfx)
        if pen is None:
            return iab_val
        ipa = min(9.0, max(0.0, fund.get("ip_ab_" + sfx) or IP_ABRIDOR_DEFECTO))
        return (iab_val * ipa + pen["valor"] * (9.0 - ipa)) / 9.0

    ief_medio = (_ief("vis", iv) + _ief("loc", il)) / 2.0
    total = max(PIC_MIN, min(PIC_MAX,
                PIC_ANCLA_TOTAL - PIC_PEND_IEF * (ief_medio - 50.0)))

    # Cada lado contra el IAB del abridor RIVAL.
    r_vis = PIC_ANCLA_LADO - PIC_PEND_LADO * (il - 50.0)
    r_loc = PIC_ANCLA_LADO - PIC_PEND_LADO * (iv - 50.0)
    brecha_iab = abs(iv - il)

    hcap = None if linea_5p is None else round(linea_5p * 2) / 2.0
    direccion = None if hcap is None else ("Over" if total_iab > hcap else "Under")
    lado_ief = None if hcap is None else ("Over" if total > hcap else "Under")

    return {"total": round(total, 2),
            "total_iab": round(total_iab, 2),
            "banda": (round(max(0.0, total - PIC_BANDA_IEF), 1),
                      round(total + PIC_BANDA_IEF, 1)),
            "vis": round(r_vis, 2), "loc": round(r_loc, 2),
            "iab_vis": iv, "iab_loc": il, "iab_medio": round(medio, 1),
            "ief_medio": round(ief_medio, 1),
            "extrapola": not (PIC_CAL_MIN <= medio <= PIC_CAL_MAX),
            "dir": direccion, "hcap": hcap, "linea_5p": linea_5p,
            "contradice": (direccion is not None and lado_ief != direccion),
            "brecha_iab": round(brecha_iab, 1),
            "asimetrico": brecha_iab > PIC_ASIM}


def indice_bullpen(pen):
    """
    IPEN de un cuerpo de relevo, a partir del agregado de _agg_bullpen.
    Devuelve None sin bullpen. Salida idéntica en forma a indice_abridor e
    indice_ofensiva, para que los tres se lean y se impriman igual.
    """
    if not pen:
        return None
    _tabla = (IPEN_METRICAS_PROY
              if (pen.get("proy") and PROY_MODO == "anclas_proy")
              else IPEN_METRICAS)
    bruto, subnotas = _ponderar(_tabla, pen)
    if bruto is None:
        return None

    enc, motivos = 0.0, []
    # Con proyeccion, 'ip' son las entradas de ESTA NOCHE (~3) y no miden
    # evidencia. El encogimiento por muestra lee 'ip_evid' —las IP de temporada
    # de los mismos brazos— para que lo unico que cambie frente a mlb.py sea el
    # input de las tasas y no la penalizacion. Sin ip_evid no se encoge: una
    # proyeccion sobre 10.000 partidos no es una muestra corta.
    if pen.get("proy"):
        ip_tot = pen.get("ip_evid")
        if ip_tot is None:
            ip_tot = IPEN_IP_PLENO
    else:
        ip_tot = pen.get("ip") or 0.0
    if ip_tot < IPEN_IP_PLENO:
        e = round(IPEN_ENC_MUESTRA * (1.0 - ip_tot / IPEN_IP_PLENO), 3)
        enc += e
        motivos.append(("muestra corta ({:.0f} IP)".format(ip_tot), e))
    _sg = pen.get("sigma_era")
    if _sg is not None and _sg > IPEN_SIGMA_ALTA:
        enc += IPEN_ENC_SIGMA
        motivos.append(("cuerpo desigual (sigma EFE {:.2f})".format(_sg),
                        IPEN_ENC_SIGMA))
    if not pen.get("filtrado", True):
        enc += IPEN_ENC_SIN_FILTRO
        motivos.append(("sin filtrar rotacion", IPEN_ENC_SIN_FILTRO))
    if (pen.get("n") or 0) < IPEN_BRAZOS_MIN:
        enc += IPEN_ENC_BRAZOS
        motivos.append(("solo {} brazos".format(pen.get("n")), IPEN_ENC_BRAZOS))
    enc = min(enc, IPEN_ENC_TOPE)

    valor = 50.0 + (bruto - 50.0) * (1.0 - enc)
    nivel = ("Alto" if valor >= IPEN_ALTO
             else "Medio" if valor >= IPEN_MEDIO else "Bajo")
    return {"valor": round(valor, 1), "bruto": round(bruto, 1), "nivel": nivel,
            "subnotas": subnotas, "encoge": motivos, "n": len(subnotas)}


# ============================================================
# [3g] CPEN — CARRERAS DE UN PARTIDO SIN ABRIDORES
# ------------------------------------------------------------
# LA PREGUNTA QUE CONTESTA. Si los abridores no existieran —ni el visitante ni el
# local— y las nueve entradas de cada lado las lanzara ENTERAS el cuerpo de
# relevo, ¿cuántas carreras tendría este partido? No es una predicción del
# partido real: es un CONTRAFACTUAL. Su utilidad es que aísla la mitad del
# pitcheo que el PIC, el IAB y el Rango no miran, y que en el béisbol de hoy tira
# el 41% de las entradas.
#
# POR QUÉ LA ESCALA ES DIRECTA Y NO UNA REGRESIÓN. La EFE ya está en unidades de
# "carreras por nueve entradas". Si el pen cubre las nueve, su EFE ES su
# aportación al marcador, y el total del partido es la suma de las dos. No hay
# que ajustar ninguna pendiente para eso, y ajustarla sale PEOR: la regresión
# lineal sobre los 54 marcadores reales da exactamente el mismo MAE (3.77) que la
# escala directa, así que el parámetro no compra nada.
#
# LA MUESTRA, Y UNA CORRECCIÓN QUE HAY QUE LEER ANTES DE TOCAR ESTOS NÚMEROS.
# Este bloque se escribió primero contra las 8 fichas (A-H) que traían
# "resultado" dentro del ejecutor. Con los 54 marcadores reales encima, DOS
# conclusiones de aquella versión resultaron falsas, y las dos en la dirección
# que hace daño —parecían buenas noticias—:
#     lo que decían los 8            lo que dicen los 54
#     CPEN r = +0.563               CPEN r = +0.281
#     CPEN MAE 3.37 < linea 3.56    CPEN MAE 3.77 > linea 3.65  (la casa GANA)
#     IOF no aporta; k<0 mejor      IOF SÍ aporta, con k>0; k<0 refutado
# Ocho partidos daban el doble de correlación y el signo invertido del término de
# ofensiva. No es que la calibración anterior estuviera mal hecha: es que 8
# observaciones no distinguen una relación de un accidente, por limpio que salga
# el barrido. Cualquier revisión futura de CPEN se mide contra los 54.
#
# LOS ESCENARIOS QUE SE PROBARON. Trece candidatos de bullpen solo, construidos
# con lo que trae 'bullpen' (nombre, EFE, IL, H, BB, K), medidos contra los 54
# totales reales. Gana la FAMILIA que separa el top-3 del resto del cuerpo —
# 50/50, cuota élite y los dos repartos quedan por delante de la EFE agregada, del
# WHIP, del kwERA y del IPEN— y dentro de ella se elige el reparto por cuota
# élite, por mecanismo: el reparto de entradas es literal, no una ponderación de
# conveniencia. Coincide con lo que ya dice _agg_bullpen: lo que separa a un
# bullpen de otro es la DISTRIBUCIÓN de sus brazos, no su media.
#
# EL TÉRMINO DE OFENSIVA (IOF). CPEN solo es ciego a la mitad que hace las
# carreras, y eso se vio en un caso concreto antes de poder medirlo: la ficha B
# acabó 17 y CPEN la puso en 7.4. Metiendo IOF el barrido sobre los 54 es claro y
# monótono, y el óptimo es ancho:
#       k     r      MAE          (k = carreras por cada 10 puntos de IOF)
#       0.0  0.281   3.77
#       0.5  0.358   3.68
#       1.0  0.375   3.64   <- elegido
#       1.5  0.360   3.67
#       2.0  0.338   3.72
# Tres decisiones dentro de esto, cada una con su razón:
#   1) EL MÁXIMO DE LOS DOS IOF, no la media. Basta que UNA ofensiva batee para
#      que el partido se dispare (r 0.375 contra 0.341 con la media). Es la misma
#      lectura que ya usa RANGO9_ALERTA_IOF, y por la misma razón.
#   2) k = 1.0 EXACTO, que además de estar en el centro de la meseta es una
#      unidad legible: una carrera por cada 10 puntos de IOF sobre 50.
#   3) EL FACTOR SE QUEDA EN 1.20. Sin IOF el factor que centra los 54 es 1.355;
#      con IOF puesto, 1.20 deja el sesgo en -0.21 y el MAE en su mínimo. El
#      término de ofensiva absorbe el centrado, que es lo que debe pasar si lo que
#      faltaba era ofensiva y no escala.
# LO QUE **NO** FUNCIONÓ, para que no se vuelva a probar: la ofensiva CRUZADA
# (cada pen contra el bate del otro, que es lo mecánicamente correcto) sale peor
# que el máximo global (0.343 contra 0.375); el multiplicativo, peor; el mínimo de
# los dos IOF, peor. Y IOF SOLA contra el total real es r = +0.189: no sustituye a
# CPEN, lo corrige.
#
# DÓNDE QUEDA ESTO FRENTE A LA CASA. MAE 3.64 contra 3.65 de la línea, y 3.72 en
# leave-one-out recalibrando el factor sin cada partido. Es un EMPATE con el
# mercado, no una ventaja, y hay que leerlo como tal.
#
# LO ÚNICO QUE DISCRIMINA DE VERDAD, Y ES EL TRAMO ALTO. Partiendo los 54 por
# cuartiles de la métrica, el total real medio sale:
#       Bajo  (<= 7.4)  n=13   media  8.38   mediana  7.0
#       Medio           n=28   media  7.57   mediana  7.0
#       Alto  (>= 9.4)  n=13   media 11.69   mediana 12.0
# El tramo Alto separa con fuerza; el Bajo NO se distingue del Medio. Contra la
# línea de la casa el Alto va 9-4 a Over (69.2%) frente a un 45% de base (24-28
# sobre las 53 fichas con línea) — pero son 13 partidos y eso no es significativo
# (p ~ 0.13). Se publica como marcador blando de Over y NADA MÁS: 13 partidos con
# el umbral puesto sobre su propio cuartil es exactamente la situación en la que
# este módulo ya se equivocó una vez (ver RANGO9_ALERTA_IOF).
#
# NO ENTRA EN NINGÚN FILTRO NI EN NINGÚN CASO, y hay una vía cerrada que conviene
# dejar escrita porque parecía buena. Se probó usar CPEN como VETO del canal de
# Carreras: vetar el pick publicado cuando CPEN contradice su dirección y ninguna
# ofensiva llega a IOF 57.8 (la idea era que IOF rescatara los picks de Over que
# CPEN contradice, y de hecho los rescata: los tres conv Over 3.5 que CPEN niega
# tienen IOF 75.7, 73.2 y 68.5). Medido contra los resultados reales, el veto
# quita TRES ACIERTOS Y CERO FALLOS: Carreras cae de 25/30 (83.3%) a 22/27
# (81.5%). Y el conjunto vetado depende de un offset de centrado tan frágil que
# moverlo una décima de carrera —de -0.60 a -0.50, que es la mediana bien medida—
# cambia el veto de 3 picks a 7 y se come dos aciertos del canal conv Over 3.5,
# que va 6/6.
#   TAMBIÉN SE PROBÓ LA VERSIÓN MÍNIMA, la única que no necesita offset: vetar
#   sólo cuando el TRAMO contradice al pick, que es donde la métrica sí tiene
#   fuerza medida. Los dos lados, contra los 30 picks de Carreras:
#       tramo Alto contra picks Under   quita 1 fallo (T1) y 2 aciertos (F, Y)
#       tramo Bajo contra picks Over    quita 0 fallos y 3 aciertos (B, E1, Q)
#   Aplicando los dos, Carreras pasa de 25/30 (83.3%) a 20/24 (83.3%). El mismo
#   porcentaje con seis picks menos: la regla no aporta NADA, sólo encoge el
#   volumen. Es el resultado más limpio de todo el ejercicio y es negativo.
# POR QUÉ NO LOS ALCANZA. Los 5 fallos de Carreras son I1, J1, L1, R1 y T1, y
# CUATRO caen en el tramo Medio (CPEN 9.0, 8.3, 7.7, 7.9), que es exactamente la
# banda donde el tramo no discrimina. El único que la métrica marca es T1, y lo
# marca al precio de marcar también F e Y, que aciertan. CPEN NO SIRVE PARA
# FILTRAR CARRERAS: es un marco de referencia y ahí se queda.
CPEN_FACTOR      = 1.20   # ER de temporada -> R de un partido de solo relevo
CPEN_IP_JUEGO    = 9.0    # entradas que cubre cada cuerpo en el contrafactual
CPEN_IP_TOP_MIN  = 1.0    # el top-3 nunca cubre menos de 1 entrada
CPEN_IP_TOP_MAX  = 6.0    # ni más de 6: las otras 3 las lanza alguien peor
CPEN_IOF_PESO    = 1.0    # carreras por cada 10 puntos del MAYOR IOF sobre 50
CPEN_IOF_BASE    = 50.0   # IOF neutro: por debajo resta, por encima suma
# Bandas de lectura. Cuartiles de la métrica sobre las 54 fichas: p25 7.43 ·
# mediana 8.47 · p75 9.36 · recorrido 6.4-12.8. El corte Alto SÍ está validado
# contra marcadores (total real medio 11.69 frente a 7.57 del tramo Medio); el
# corte Bajo NO discrimina —su media real es 8.38, por encima del Medio— y se
# mantiene sólo para que el renglón tenga tres palabras en vez de dos.
CPEN_ALTO, CPEN_BAJO = 9.4, 7.4


def carreras_solo_bullpen(fund, iof_vis=None, iof_loc=None):
    """
    CPEN: carreras totales de un partido jugado ENTERO por los dos bullpens.
    Ver el bloque de constantes CPEN_*.

    fund              el dict 'fundamentales' de la ficha (usa 'bullpen' y, para
                      descartar al abridor del día del agregado, 'lanzadores').
    iof_vis, iof_loc  los dos IOF, en valor (no el dict). Opcionales: sin ellos
                      la métrica se queda en el pen solo, que es la versión con
                      r = +0.281 en vez de +0.375. Se pasan desde render, que es
                      donde vive el fund calculado por evaluar().

    Devuelve None si no hay bullpen en ninguno de los dos lados. Si falta UN
    lado devuelve el dict con ese lado a None y "motivo" puesto: media ficha no
    se completa a ojo, y un total con un solo cuerpo no es un total.

      total     carreras del partido contrafactual (métrica publicable)
      nivel     Alto / Medio / Bajo según CPEN_ALTO/CPEN_BAJO
      pen       la parte de pitcheo sola, antes del término de ofensiva
      aj_iof    lo que sumó (o restó) la ofensiva; None sin IOF
      iof_max   el mayor de los dos IOF, que es el que manda; None sin IOF
      vis, loc  el desglose por lado (dict de _lado_cpen)
      motivo    None con los dos lados; el texto de la falta si no
    """
    fund = fund or {}
    pens = fund.get("bullpen") or {}
    lz = fund.get("lanzadores") or {}
    if not pens:
        return None

    lados = {}
    for lado in ("visitante", "local"):
        pen = _agg_bullpen(pens.get(lado), (lz.get(lado) or {}).get("nombre"),
                           (fund.get("bullpen_proj") or {}).get(lado))
        lados[lado] = _lado_cpen(pen)

    vis, loc = lados["visitante"], lados["local"]
    if vis is None or loc is None:
        falta = "visitante" if vis is None else "local"
        return {"total": None, "nivel": None, "vis": vis, "loc": loc,
                "pen": None, "aj_iof": None, "iof_max": None,
                "motivo": "sin bullpen utilizable del {}".format(falta)}

    pen_total = CPEN_FACTOR * (vis["carreras"] + loc["carreras"])

    # EL MAYOR DE LOS DOS IOF, no la media: basta que una ofensiva batee. Con un
    # solo IOF presente se usa ese —es el único bate del que hay lectura, y
    # tratarlo como ausente sería tirar la mitad del término.
    iofs = [v for v in (iof_vis, iof_loc) if v is not None]
    if iofs:
        iof_max = max(iofs)
        aj = CPEN_IOF_PESO * (iof_max - CPEN_IOF_BASE) / 10.0
    else:
        iof_max, aj = None, None

    total = round(pen_total + (aj or 0.0), 1)
    nivel = ("Alto" if total >= CPEN_ALTO
             else "Bajo" if total <= CPEN_BAJO else "Medio")
    return {"total": total, "nivel": nivel, "vis": vis, "loc": loc,
            "pen": round(pen_total, 2),
            "aj_iof": (round(aj, 2) if aj is not None else None),
            "iof_max": iof_max, "motivo": None}


def _lado_cpen(pen):
    """
    Carreras que un cuerpo de relevo concede cubriendo las nueve entradas.

    EL REPARTO. No se promedia el cuerpo: se le da al top-3 las entradas que de
    verdad puede cubrir y el resto se lanza al agregado. Las entradas del top-3
    salen de 'pct_elite' —la cuota de trabajo que el cuerpo tiene en brazos por
    debajo de IPEN_EFE_ELITE— acotada entre 1 y 6. El acote es lo que impide los
    dos absurdos: un cuerpo sin nadie fiable igual tiene que lanzar la novena, y
    un cuerpo entero de brazos élite no lanza nueve entradas de élite porque el
    cuarto y el quinto ya no son el top-3.

    Devuelve None sin agregado. Con agregado pero sin top-3 (menos de 3 brazos
    con EFE) cae al agregado a secas: es lo que hay, y es mejor que devolver N/A
    por una ficha corta.
    """
    if not pen:
        return None
    era = pen.get("era")
    if era is None:
        return None
    top3 = pen.get("top3")
    if top3 is None:
        return {"carreras": round(era, 2), "era": era, "top3": None,
                "ip_top": None, "pct_elite": pen.get("pct_elite"),
                "reparto": False}

    q = (pen.get("pct_elite") or 0.0) / 100.0
    ip_top = min(CPEN_IP_TOP_MAX, max(CPEN_IP_TOP_MIN, CPEN_IP_JUEGO * q))
    carreras = (ip_top * top3 + (CPEN_IP_JUEGO - ip_top) * era) / CPEN_IP_JUEGO
    return {"carreras": round(carreras, 2), "era": era, "top3": top3,
            "ip_top": round(ip_top, 1), "pct_elite": pen.get("pct_elite"),
            "reparto": True}


# ============================================================
# [3h] CAB — CARRERAS PREVISTAS DEL ABRIDOR
# ------------------------------------------------------------
# QUÉ RESPONDE, Y POR QUÉ NO LO RESPONDÍA NADA. El IAB dice si un abridor es
# BUENO (0-100, relativo al conjunto); el PIC convierte los dos IAB en un total
# de partido. Ninguno de los dos dice la cifra que de verdad se quiere para leer
# un mercado de equipo o una primera mitad: CUÁNTAS CARRERAS se espera que
# conceda ESTE abridor en la salida de HOY. Eso es el CAB.
#
# El CAB no compite con el IAB ni lo sustituye: son dos lecturas del mismo
# lanzador con propósitos distintos. El IAB ordena abridores entre sí; el CAB
# pone una cifra en la escala del marcador. Un abridor puede tener IAB Bajo y
# CAB bajo a la vez —si le van a durar tres entradas, concede poco porque lanza
# poco—, y esa distinción es exactamente la que el IAB no sabe hacer.
#
# EL MÉTODO, EN TRES PASOS.
#
#   1. TODAS LAS MÉTRICAS A LA MISMA ESCALA. El problema de la rúbrica cualitativa
#      (WHIP 🟢 / BAA 🟡 / EFE 🔴 y un promedio de semáforos) es que tira la
#      magnitud: un WHIP de 1.41 y uno de 1.95 son los dos "🔴" y no son el mismo
#      lanzador. Aquí cada métrica se traduce a su EQUIVALENTE EN EFE mediante su
#      propia ancla y amplitud —las MISMAS que ya usa el IAB, medidas sobre el
#      conjunto—, con la regla de que un valor a z sigmas de su ancla equivale a
#      la EFE que está a z sigmas de la suya:
#
#          efe_eq = EFE_ancla ± (EFE_amp / amp_metrica) * (valor - ancla_metrica)
#
#      Así un WHIP de 1.61 no es "🔴", es "equivale a una EFE de 5.87", y el
#      promedio de las ocho traducciones es una cifra de carreras, no un color.
#      Reutilizar las anclas del IAB no es pereza: son las únicas calibraciones
#      MEDIDAS que hay en el archivo, y tener dos juegos de anclas distintos para
#      el mismo abridor sería la incoherencia que el modelo lleva evitando.
#
#   2. LA MEZCLA, con pesos DISTINTOS a los del IAB. El IAB pondera CALIDAD, y
#      por eso premia profundidad (QS%, IP/salida = 20%). El CAB pondera TASA de
#      carreras, y la profundidad no entra en la tasa: entra después, al
#      multiplicar por las entradas. Sacarla de aquí es obligatorio o se cuenta
#      dos veces. FIP manda por delante de EFE por lo de siempre —es la misma
#      magnitud sin el ruido de la defensa— y la forma reciente pesa un 23%.
#
#   3. TASA -> CARRERAS. La tasa mezclada se encoge hacia la media del conjunto
#      según la muestra (un abridor de 30 entradas no ha demostrado su 6.40) y se
#      ajusta por la OFENSIVA RIVAL de esta noche vía su IOF; después se multiplica
#      por las entradas previstas (_ip_prevista, la misma cascada que ya usa la
#      EFE efectiva). El resultado son CARRERAS LIMPIAS de la salida; "cab_total"
#      les añade el recargo de sucias.
#
# LO QUE EL CAB NO SABE. No hay parque, ni clima, ni catcher, ni orden de la
# alineación rival —solo su IOF agregado—, ni descanso entre salidas más allá del
# tope por parte de lesión que ya aplica _ip_prevista. Y las anclas son del
# conjunto A-I, no de la liga: un CAB de 4.20 significa "cuatro y pico contra los
# abridores que este archivo ha visto", no contra MLB.
#
# ESTADO: PROVISIONAL, y con el mismo criterio que se aplicó al IAB, al IPEN y al
# IOF cuando entraron — se PUBLICA y NINGÚN trigger lo consume.
#
# ------------------------------------------------------------
# MEDIDO CONTRA 100 MARCADORES REALES (los 100 ejecutores con marcador de
# score_ejecutores_121). Lo que se encontró, y lo que NO:
#
# 1. CORRELACIÓN — SÍ, y es la mejor del archivo. Contra el total real:
#        CAB staff 9 (suma)   r = +0.348
#        PIC IEF              r = +0.285
#        PIC IAB              r = +0.248
#        LA LÍNEA DE LA CASA  r = +0.201
#    Bate al mercado sobre este conjunto, y conserva r = +0.284 en la parte
#    ORTOGONAL a la línea —información que la casa no tiene—, frente al +0.214
#    del PIC. Por lado (200 observaciones, carreras que concede cada equipo) la
#    tasa da r = +0.253, por delante del IAB invertido (+0.222).
#    OJO: r = +0.86 entre CAB staff y PIC IEF. NO es un canal nuevo, es el mismo
#    objeto mejor medido. No se pueden contar como dos evidencias.
#
# 2. LOS TRAMOS SON MONÓTONOS, que es más importante que la r. Carreras
#    concedidas según el nivel del CAB:  Bajo 3.70 (n=43) · Medio 4.30 (n=125) ·
#    Alto 5.28 (n=32). Es la primera magnitud de la familia que ordena de verdad
#    —el IOF, medido igual, salía plano y desordenado (4.08 / 4.82 / 4.04)—.
#
# 3. SESGO CONOCIDO Y SIN CORREGIR: el CAB queda -0.96 carreras por debajo del
#    total real medio y -0.42 por debajo de la línea, y por eso dice "Under" en
#    el 74% de los partidos. Su sigma es 0.79 contra 4.55 del total real: es un
#    predictor de la MEDIA, no del partido. NO se ha recentrado a propósito —
#    recentrarlo no mejora nada (ver 4) y falsearía la escala de carreras
#    limpias sobre la que está construido—, pero cualquiera que compare el CAB
#    con una línea tiene que restar ese sesgo primero.
#
# 4. COMO FILTRO DIRECCIONAL — NO SIRVE, y conviene que quede escrito para que
#    nadie lo vuelva a intentar. Enfrentado a la línea acierta 53/96 = 55.2%, y
#    corregido del sesgo de (3) se queda igual: 55.2%. La mejora aparente en los
#    desacuerdos grandes (70% con |CAB-línea| > 1.5) es el sesgo Under sobre un
#    conjunto con 53.6% de Unders, y desaparece al recentrar.
#    UN ESPEJISMO QUE COSTÓ DESCARTAR: "el CAB contradice el pick publicado" daba
#    14/14 = 100% en el canal Carreras. Es una confusión completa: el CAB casi
#    siempre dice Under, así que "contradice" no era más que otra etiqueta para
#    "el pick era Over", y los picks Over fueron 12/12 por su cuenta. Cruzado por
#    dirección el efecto se evapora.
#
# 5. DISCRIMINAR ACIERTOS DE FALLOS — NO ESTABLECIDO. Sobre los 86 picks
#    graduables hay 12 fallos, y con 12 fallos no se establece nada: la mejor
#    separación global es de 0.52 sigma. El único corte con forma es en Over 3.5,
#    donde los 6 fallos se concentran: exigir que el abridor RIVAL no tenga CAB
#    Bajo deja 21/25 = 84.0% frente al 79.3% de los 29. Mata 2 fallos y cuesta 2
#    aciertos —ganancia neta cero en picks, solo en porcentaje— y el IAB, que ya
#    estaba, consigue una separación equivalente (IAB rival <= 45: +25.3 puntos
#    frente a +34.0). NO se ha cableado ningún filtro. Hacerlo sería ajustar un
#    umbral a seis partidos.
#
# 6. CRUCE CON LA VA (sigma A, varianza_abridores). Son ORTOGONALES —r = +0.103
#    por lado—, así que el cruce es legítimo: el CAB mide NIVEL y la VA mide
#    DISPERSIÓN del abridor, y cada uno aporta lo que el otro no.
#    LO QUE NO HACE LA VA, y era la hipótesis obvia: NO predice el error del CAB
#    (r = +0.104 contra |total real − CAB staff|). Como puerta de fiabilidad
#    punto a punto, no sirve.
#    LO QUE SÍ HACE: AFILA LAS COLAS. Partiendo por la mediana de VA (3.94), la
#    brecha entre CAB Alto y CAB Bajo en carreras concedidas es de 2.25 con VA
#    baja y de solo 1.02 con VA alta:
#        VA baja   Bajo 3.42 (n=19) · Medio 4.12 (n=58) · Alto 5.67 (n=12)
#        VA alta   Bajo 4.15 (n=20) · Medio 4.46 (n=57) · Alto 5.17 (n=18)
#    En las celdas de VA baja el CAB Bajo concede <=3 carreras el 53% de las
#    veces (base 41%) y el CAB Alto concede >=6 el 58% (base 31%); con VA alta
#    las dos lecturas se desdibujan por debajo de la base. La correlación de la
#    tasa con las carreras concedidas también se separa: +0.276 con VA baja
#    contra +0.204 con VA alta.
#    CONCLUSIÓN DEL CRUCE: la VA no dice cuánto se equivoca el CAB, dice CUÁNDO
#    su clasificación se sostiene. Es una puerta de CONFIANZA sobre el nivel, no
#    una corrección de la cifra. Las celdas tienen n = 12-20; es una forma, no un
#    hecho establecido.
#    La VA tampoco separa aciertos de fallos (0.41-0.47 sigma sobre 12 fallos),
#    igual que no lo hacía el CAB.
# ------------------------------------------------------------

# Ancla y amplitud de la escala de destino: las del EFE en IAB_METRICAS.
CAB_EFE_ANCLA, CAB_EFE_AMP = 3.80, 2.10
# Traducciones. (clave, etiqueta, ancla, amplitud, peso, bajo_mejor). Las anclas
# y amplitudes son literalmente las de IAB_METRICAS; los PESOS no.
#
# NIVEL DE TEMPORADA 52% · FORMA RECIENTE 33% · DOMINANCIA 15%.
CAB_METRICAS = (
    ("fip",   "FIP",        3.65,  1.96,  0.22,  True),
    ("efe",   "EFE",        3.80,  2.10,  0.15,  True),
    ("whip",  "WHIP",       1.30,  0.31,  0.10,  True),
    ("baa",   "BAA",        0.240, 0.051, 0.05,  True),
    ("efe9",  "EFE ult9",   4.03,  2.68,  0.15,  True),
    ("whip9", "WHIP ult9",  1.28,  0.40,  0.10,  True),
    ("hr9",   "HR/9 ult9",  1.06,  1.41,  0.08,  True),
    ("k9",    "K/9",        8.98,  2.62,  0.15,  False),
)
# POR QUÉ WHIP PESA MENOS AQUÍ QUE EN LA RÚBRICA DE PARTIDA (10+10 frente al 30%
# que le daba). El tráfico en bases predice carreras, pero es en gran parte el
# MISMO tráfico que ya cuentan BAA y FIP —un hit permitido entra en los tres— y
# darle el peso mayor es contar tres veces el mismo suceso. FIP pesa más porque
# es la única de las ocho construida ya en escala de carreras y limpia de
# defensa. K/9 sube al 15% —el mismo peso que en el IAB— porque el ponche es el
# out que no puede convertirse en carrera por un error ni por mala secuencia, y
# en una tasa de carreras eso vale más que en un índice de calidad.

# --- ENCOGIMIENTO POR MUESTRA ---
# La tasa cruda se mezcla con el ancla del conjunto con peso ip/(ip+CAB_IP_K).
# Con K = 55 entradas, un abridor de 55 IP pesa la mitad de lo que dice su propia
# línea y la otra mitad es "abridor mediano"; a 165 IP pesa el 75%. No es un
# capricho: es la regresión a la media que toda tasa sobre muestra corta necesita,
# y sustituye al encogimiento-hacia-50 del IAB, que aquí no aplica porque el CAB
# no vive en una escala 0-100 sino en la del marcador.
CAB_IP_K = 55.0
# La oscilación de EFE Alta no encoge la CIFRA —una curva inestable no acerca a
# nadie a la media, solo hace menos fiable la previsión—: ensancha la BANDA.
CAB_BANDA_BASE = 0.85     # ± carreras/9 de una previsión normal
CAB_BANDA_OSC  = {"Alta": 0.55, "Neutra": 0.20, "Baja": 0.0}
CAB_BANDA_LESION = 0.35

# --- AJUSTE POR OFENSIVA RIVAL ---
# El IOF del equipo que BATEA esta noche contra él. ±CAB_IOF_PESO por cada 10
# puntos de IOF sobre 50, topado. Un IOF de 70 (dos bandas por encima de mediano)
# sube la tasa un 12%; uno de 30 la baja otro tanto.
CAB_IOF_BASE, CAB_IOF_PESO, CAB_IOF_TOPE = 50.0, 0.06, 0.18

# --- CARRERAS SUCIAS ---
# El CAB sale en escala de EFE, que es de carreras LIMPIAS. El marcador cuenta
# las dos. El recargo histórico de MLB ronda el 8%.
CAB_SUCIAS = 1.08

# --- BANDAS DE LECTURA (sobre la tasa ajustada, no sobre las carreras) ---
# Se leen sobre la TASA y no sobre el total de la salida a propósito: un abridor
# al que le esperan 4.0 entradas concede pocas carreras por durar poco, y llamar
# a eso "riesgo bajo" sería exactamente el error que se quiere evitar.
CAB_BAJO, CAB_ALTO = 3.30, 4.60

# --- VALORES EXTREMOS ---
# Guardas duras, heredadas de la rúbrica de partida y con la misma función: un
# promedio ponderado favorable no puede tapar una línea rota. Una sola extrema
# prohíbe la lectura "Bajo"; dos o más fuerzan "Alto" pase lo que pase.
CAB_EXTREMOS = (
    ("whip", "WHIP",  1.60),
    ("baa",  "BAA",   0.300),
    ("efe",  "EFE",   5.50),
    ("fip",  "FIP",   5.00),
)


def _cab_metricas(p, reg):
    """Las ocho magnitudes que consume el CAB. Comparte fuente con _iab_metricas
    —de ahí salen— pero se queda solo con las de TASA: QS% e IP/salida no entran
    porque la profundidad se aplica después, multiplicando."""
    if not p:
        return {}
    v = _iab_metricas(p, reg)
    return {k: v.get(k) for k in
            ("fip", "efe", "whip", "baa", "efe9", "whip9", "hr9", "k9")}


def _cab_equivalentes(vals):
    """
    Traduce cada métrica presente a su EQUIVALENTE EN EFE y devuelve
    (tasa_cruda, detalle). El detalle es [(etiqueta, valor_crudo, efe_eq, peso
    efectivo), ...] con los pesos ya RENORMALIZADOS sobre las presentes: igual
    que en _ponderar, un dato ausente no puntúa, cede su peso.
    """
    det, suma, peso_tot = [], 0.0, 0.0
    for clave, etq, ancla, amp, peso, bajo_mejor in CAB_METRICAS:
        v = vals.get(clave)
        if v is None or not amp:
            continue
        d = (v - ancla) if bajo_mejor else (ancla - v)
        eq = CAB_EFE_ANCLA + (CAB_EFE_AMP / amp) * d
        # Recorte de cordura: la traducción es lineal y sin tope un K/9 de 14 o
        # un WHIP de 2.2 mandarían la equivalencia a territorio imposible.
        eq = max(0.80, min(9.50, eq))
        det.append((etq, v, round(eq, 2), peso))
        suma += eq * peso
        peso_tot += peso
    if not peso_tot:
        return None, []
    return (suma / peso_tot,
            [(e, v, eq, round(pe / peso_tot, 3)) for e, v, eq, pe in det])


def carreras_abridor(p, reg=None, osc=None, iof_rival=None):
    """
    CAB de un abridor: carreras previstas de su salida de hoy.

    p          la ficha del abridor tal como viene en fundamentales/lanzadores.
    reg, osc   registro de últimas salidas y oscilación de EFE. Si no se pasan
               se derivan aquí; se aceptan para no recalcularlos.
    iof_rival  IOF (valor, no el dict) de la ofensiva que le batea esta noche.
               El del OTRO equipo: al abridor visitante le toca iof_loc. Sin él
               el ajuste de emparejamiento se omite y "aj_iof" sale None.

    Devuelve None sin ficha, y None también si no hay ni una métrica legible:
    aquí, a diferencia del IAB, no existe "cifra neutra" que publicar — inventar
    4.30 carreras porque no se sabe nada sería mucho peor que un N/A.

      tasa       carreras limpias por 9 entradas, ya encogida y ajustada
      tasa_cruda la mezcla antes de encoger y de ajustar por rival
      er         carreras LIMPIAS previstas en la salida (tasa/9 * ip)
      total      las mismas con el recargo de sucias — la cifra de marcador
      ip         entradas previstas (_ip_prevista)
      nivel      Bajo / Medio / Alto, leído sobre la TASA
      banda      ± de la tasa; ensancha con oscilación y con parte de lesión
      rango      (er_min, er_max) de la salida, desde la banda
      extremos   [(etiqueta, valor, umbral), ...] de las guardas disparadas
      forzado    texto del motivo si una guarda cambió el nivel; None si no
      aj_iof     factor aplicado por ofensiva rival; None sin IOF
      peso_m     cuánto pesó la línea propia frente al ancla (0-1)
      detalle    las traducciones, para poder auditar de dónde sale la cifra
      n          métricas que participaron
    """
    if not p:
        return None
    if reg is None:
        reg = _registro9(p)
    if osc is None:
        osc = oscilacion_efe(p, reg)
    vals = _cab_metricas(p, reg)
    cruda, detalle = _cab_equivalentes(vals)
    if cruda is None:
        return None

    # --- encogimiento por muestra ---
    ip_temp = _ip(str(p.get("ip"))) if p.get("ip") else 0.0
    peso_m = ip_temp / (ip_temp + CAB_IP_K) if ip_temp > 0 else 0.0
    tasa = CAB_EFE_ANCLA + (cruda - CAB_EFE_ANCLA) * peso_m

    # --- ajuste por la ofensiva que le batea hoy ---
    if iof_rival is not None:
        aj = CAB_IOF_PESO * (iof_rival - CAB_IOF_BASE) / 10.0
        aj = max(-CAB_IOF_TOPE, min(CAB_IOF_TOPE, aj))
        tasa *= (1.0 + aj)
    else:
        aj = None

    ip_prev = _ip_prevista(p, reg)
    er = tasa / 9.0 * ip_prev

    # --- banda de incertidumbre ---
    banda = CAB_BANDA_BASE
    banda += CAB_BANDA_OSC.get((osc or {}).get("nivel"), 0.0)
    if p.get("estado"):
        banda += CAB_BANDA_LESION
    # Muestra corta: la banda se ensancha en proporción a lo que NO se sabe.
    banda += CAB_BANDA_BASE * (1.0 - peso_m)

    # --- nivel, y las guardas de valores extremos ---
    nivel = ("Bajo" if tasa <= CAB_BAJO
             else "Alto" if tasa > CAB_ALTO else "Medio")
    ext = [(etq, vals.get(cl), thr) for cl, etq, thr in CAB_EXTREMOS
           if vals.get(cl) is not None and vals[cl] > thr]
    forzado = None
    if len(ext) >= 2 and nivel != "Alto":
        forzado = "{} lineas extremas ({})".format(
            len(ext), ", ".join(e[0] for e in ext))
        nivel = "Alto"
    elif ext and nivel == "Bajo":
        forzado = "linea extrema: {} {}".format(ext[0][0], _fmt(ext[0][1]))
        nivel = "Medio"

    return {
        "tasa": round(tasa, 2), "tasa_cruda": round(cruda, 2),
        "er": round(er, 2), "total": round(er * CAB_SUCIAS, 2),
        "ip": ip_prev, "nivel": nivel, "banda": round(banda, 2),
        # El rango va en la escala de "total" —con sucias—, no en la de "er":
        # es el que se imprime junto a la cifra de la salida y las dos tienen que
        # poder leerse como el mismo objeto.
        "rango": (round(max(0.0, tasa - banda) / 9.0 * ip_prev * CAB_SUCIAS, 1),
                  round((tasa + banda) / 9.0 * ip_prev * CAB_SUCIAS, 1)),
        "extremos": ext, "forzado": forzado,
        "aj_iof": (round(aj, 3) if aj is not None else None),
        "iof_rival": iof_rival,
        "peso_m": round(peso_m, 2), "ip_temp": round(ip_temp, 1),
        "detalle": detalle, "n": len(detalle),
    }


def cab_partido(fund):
    """
    Los dos CAB de un partido, con cada abridor ya enfrentado al IOF de la
    ofensiva RIVAL, más el reparto de las entradas que deja al bullpen.

    Se llama desde evaluar() y no desde analizar_fundamentales porque necesita
    los dos IOF, que se calculan después (viven en los resultados, no en
    "fundamentales"). Escribe en fund: "cab_vis", "cab_loc" y "cab_staff_*".

    "cab_staff_<lado>" es la previsión de carreras que concede ESE equipo en las
    nueve entradas: las del abridor más las del bullpen cubriendo el resto, con
    el mismo reparto de _lado_cpen para las entradas de relevo. Es la cifra
    comparable con las carreras que anota el rival, y la que cierra el hueco que
    dejaban PIC —total del partido, sin lados fiables— y CPEN —bullpens solos—.
    """
    if fund is None:
        return
    iof_v = (fund.get("iof_vis") or {}).get("valor")
    iof_l = (fund.get("iof_loc") or {}).get("valor")
    # Cruzado a propósito: al abridor visitante le batea la alineación LOCAL.
    for lado, iof_rival in (("vis", iof_l), ("loc", iof_v)):
        p = (fund.get("_pit_" + lado) or None)
        cab = carreras_abridor(p, fund.get("reg_" + lado),
                               fund.get("osc_" + lado), iof_rival)
        fund["cab_" + lado] = cab
        pen = fund.get("pen_" + lado)
        if cab and pen and pen.get("era") is not None:
            rel = max(0.0, 9.0 - cab["ip"])
            lp = _lado_cpen(pen)
            era_rel = lp["carreras"] if lp else pen["era"]
            fund["cab_staff_" + lado] = round(
                (cab["er"] + era_rel * rel / 9.0) * CAB_SUCIAS, 2)
        else:
            fund["cab_staff_" + lado] = None


# ============================================================
# [3i] TPM — TENDENCIA DE PRIMERA MITAD (5 entradas)
# ------------------------------------------------------------
# QUÉ PUBLICA, Y QUÉ NO. Solo una palabra: Over, Under o Neutro para las cinco
# primeras entradas. NO publica una cifra de carreras ni un handicap, y la razón
# es dura: no hay línea de primera mitad en las fichas, así que no hay nada
# contra lo que fijar un número. Una cifra sin línea invita a leerla como
# pronóstico de marcador, y este mecanismo no está en condiciones de dar eso.
#
# POR QUÉ LA PRIMERA MITAD ES EL SITIO NATURAL DEL CAB. En las nueve entradas el
# CAB tiene que compartir el partido con dos bullpens, la banca y las entradas
# extra: por eso su sigma es 0.79 contra 4.55 del total real. En cinco entradas
# manda casi solo el abridor —el reparto medido en este conjunto es de 5.1 IP de
# abridor sobre las 5 que se juegan por lado—, que es exactamente lo que el CAB
# mide. El mecanismo no añade un canal nuevo: LLEVA EL CAB AL TRAMO DONDE SU
# MEDICIÓN ES MÁS LIMPIA.
#
# LAS TRES PIEZAS, y por qué no hay más.
#
#   1. CAB DE CADA ABRIDOR sobre las entradas que de verdad cubre en el tramo.
#      Si el abridor no llega a cinco, el hueco lo lanza su bullpen con el mismo
#      reparto top-3 de _lado_cpen. Es lo que arregla el caso opener, igual que
#      en la EFE efectiva.
#
#   2. SESGO DEL TOPE DEL ORDEN — la única pieza GENUINAMENTE de primera mitad.
#      En cinco entradas los cinco primeros del orden batean dos veces y los
#      cuatro últimos una; en nueve, todos baten lo mismo. El IOF —que ya está
#      dentro del CAB vía su ajuste por ofensiva rival— promedia los nueve y no
#      puede ver esa diferencia. Aquí se mide el OPS de los cinco primeros contra
#      el de la alineación entera, y lo que informa NO es la diferencia en bruto
#      —el tope batea mejor en el 95% de las alineaciones, es un sesgo
#      estructural— sino cuánto se APARTA esa alineación del sesgo típico. La
#      media del conjunto (+0.0432 de OPS, sigma 0.0399 sobre 220 alineaciones)
#      es el cero de esta pieza.
#      NO ES DOBLE CONTEO con el IOF: el IOF aporta el NIVEL de la ofensiva y
#      esto aporta cómo está REPARTIDA en el orden. Son cosas distintas.
#
#   3. LA VA COMO PUERTA, no como sumando. Medido sobre los 100 marcadores, la
#      VA no predice el error del CAB (r = +0.104) pero sí decide si su
#      clasificación se sostiene: con VA baja la brecha entre CAB Alto y CAB Bajo
#      en carreras concedidas es de 2.25, con VA alta se queda en 1.02. Por eso
#      un abridor volátil no cambia la dirección: EXIGE MÁS MARGEN para emitirla.
#
# LA REFERENCIA, que es el punto delicado. Sin línea de primera mitad hay que
# compararse contra algo, y ese algo es la propia línea del partido completo
# escalada por TPM_CUOTA. La cuota NO viene de la teoría ni de una tabla externa:
# es la MEDIANA del ratio (estimación de 5 entradas / línea del partido) medida
# sobre los 116 ejecutores de este directorio, 0.525. Elegirla así tiene una
# consecuencia buena y una advertencia:
#   · BUENA: el sesgo conocido del CAB —que va casi una carrera por debajo del
#     total real— SE CANCELA. Estimación y referencia salen del mismo cálculo
#     sesgado, y al restarlas el sesgo se va. Por eso no hay corrección de sesgo
#     en este bloque, y por eso no debe añadirse: probada, desbalanceaba el
#     reparto a 98 Over contra 17 Under.
#   · ADVERTENCIA: la lectura es RELATIVA, no absoluta. "Over" aquí significa
#     "esta primera mitad pinta más cargada que la de un partido típico con esta
#     misma línea", NO "va a pasar de X carreras". Es la única afirmación que los
#     datos disponibles sostienen.
#
# ESTADO: SIN VALIDAR, y esto es distinto de "provisional". El CAB pudo medirse
# contra 100 marcadores reales; este mecanismo NO PUEDE, porque las fichas traen
# el marcador FINAL y no el de las cinco primeras entradas. Todo lo que hay
# detrás de la dirección está validado (el CAB, su ordenación por tramos, la
# puerta de la VA); el TRAMO al que se aplica no lo está. Para validarlo hace
# falta una sola cosa: marcadores de primera mitad. Hasta entonces no vota en
# nada, no toca RUN y no entra en ningún caso — se imprime y ya.
#
# ------------------------------------------------------------
# LO ÚNICO COMPROBABLE HOY — PRUEBA DE COHERENCIA, NO DE ACIERTO.
# La primera mitad es algo más de la mitad del partido, así que si la TPM mide
# algo real tiene que inclinarse en la misma dirección que el total FINAL, que
# es el único marcador que traen las fichas. Sobre los 97 partidos graduables:
#
#     TPM Over    -> el partido completo fue Over 10/20 = 50%
#     TPM Neutro  ->                              28/51 = 55%
#     TPM Under   ->                               7/26 = 27%
#     base del conjunto                           45/97 = 46%
#     r(desvío TPM, total final - línea) = +0.218
#
# LA ASIMETRÍA ES EL RESULTADO, y conviene no maquillarla: la pata UNDER es
# coherente y fuerte —73% de Unders finales contra una base del 54%—, y la pata
# OVER no dice nada, 50% contra una base del 46%. Encaja con lo que el CAB es:
# una medición de PITCHEO. Suprimir carreras es una propiedad del abridor y se
# proyecta; que se disparen depende de la ofensiva rival, del bullpen y de una
# mala entrada, que es justo lo que el CAB no mide. Quien lea este renglón debe
# tratar el "Under" como la mitad informativa y el "Over" como una descripción
# del emparejamiento, no como una señal.
# INSISTO EN EL LÍMITE: esto es coherencia con el partido COMPLETO. No prueba
# nada sobre las cinco primeras entradas, que es el tramo que el renglón afirma.
#
# REPARTO SOBRE LOS 116 EJECUTORES: 22 Over · 28 Under · 66 Neutro, de los cuales
# 10 son señales degradadas por VA alta y 56 son ausencia de señal. El 57% de
# Neutros es alto a propósito: sin validación del tramo, el mecanismo calla más
# de lo que habla. TPM_MARGEN es el mando para aflojarlo cuando haya con qué
# medirlo.
# ------------------------------------------------------------

TPM_IP = 5.0              # entradas del tramo
TPM_CUOTA = 0.525         # mediana del ratio F5/linea en los 116 ejecutores
TPM_MARGEN = 0.20         # carreras de desvio para emitir direccion
TPM_MARGEN_VA = 0.40      # el exigido cuando la VA de los abridores es alta
TPM_VA_ALTA = 3.94        # mediana de la VA por lado en el conjunto
# Sesgo tipico del tope del orden y amplitud de la desviacion util.
TPM_ORDEN_BASE, TPM_ORDEN_AMP = 0.0432, 0.101
TPM_ORDEN_PESO, TPM_ORDEN_TOPE = 0.15, 0.10
TPM_TOPE_N = 5            # bateadores que forman el "tope del orden"


def _tpm_orden(ali):
    """
    Factor de reparto del orden al bate para el tramo de cinco entradas.

    Devuelve 1.0 —sin efecto— con alineación incompleta: por debajo de nueve
    bateadores la comparación tope-contra-media deja de ser lo que dice ser,
    porque el relleno no ocupa un puesto real del orden.
    """
    reales = [b for b in (ali or []) if _bat_valido(b)]
    if len(reales) < 9:
        return 1.0, None
    tope = sum(b[2] for b in reales[:TPM_TOPE_N]) / float(TPM_TOPE_N)
    todos = sum(b[2] for b in reales) / float(len(reales))
    desv = (tope - todos) - TPM_ORDEN_BASE
    aj = TPM_ORDEN_PESO * desv / TPM_ORDEN_AMP
    aj = max(-TPM_ORDEN_TOPE, min(TPM_ORDEN_TOPE, aj))
    return 1.0 + aj, round(tope - todos, 4)


def tendencia_primera_mitad(fund, linea):
    """
    TPM: dirección Over / Under / Neutro para las cinco primeras entradas.

    fund   el dict que devuelve analizar_fundamentales YA pasado por
           cab_partido() — necesita "cab_vis"/"cab_loc" y los dos bullpens.
    linea  el total del partido completo de la casa. Sin él no hay referencia y
           la función devuelve None: la lectura es relativa a esa línea y sin
           ella no significa nada.

    Devuelve None si falta cualquiera de las dos piezas. Nunca inventa una
    referencia por defecto — un "Over" contra una línea supuesta sería peor que
    no publicar nada.

      direccion  "Over" / "Under" / "Neutro"
      est        carreras estimadas del tramo, LAS DOS MITADES sumadas
      ref        la referencia (TPM_CUOTA x linea)
      dif        est - ref, que es lo único que decide
      margen     el margen exigido, ya elevado si la VA obligó
      va_alta    True si la VA de los abridores forzó el margen ancho
      degradado  True si la dirección existía con el margen normal y la VA la
                 devolvió a Neutro. Es lo que distingue "no hay señal" de "la
                 había y no es fiable", y merece verse.
      vis, loc   carreras del tramo por lado
      orden      desviación del tope del orden de cada alineación
    """
    if not fund or not linea:
        return None
    lados = {}
    for lado, sfx in (("visitante", "vis"), ("local", "loc")):
        cab = fund.get("cab_" + sfx)
        if not cab:
            return None
        pen = fund.get("pen_" + sfx)
        ip_ab = min(cab["ip"], TPM_IP)
        lp = _lado_cpen(pen) if pen else None
        era_rel = (lp["carreras"] if lp else
                   (pen["era"] if pen and pen.get("era") is not None
                    else cab["tasa"]))
        # La ofensiva que batea contra ESTE abridor es la del OTRO equipo, igual
        # que en el ajuste por IOF del propio CAB.
        rival = ("local" if lado == "visitante" else "visitante")
        f_ord, desv = _tpm_orden(fund.get("_ali_" + rival))
        base = (cab["tasa"] * ip_ab + era_rel * (TPM_IP - ip_ab)) / 9.0
        lados[sfx] = {"carreras": round(base * f_ord, 2), "ip_ab": ip_ab,
                      "factor_orden": round(f_ord, 3), "desv_orden": desv}

    est = lados["vis"]["carreras"] + lados["loc"]["carreras"]
    ref = TPM_CUOTA * linea
    dif = est - ref

    vas = [fund.get("va_" + s) for s in ("vis", "loc")]
    vas = [v for v in vas if v is not None]
    va_alta = bool(vas) and (sum(vas) / len(vas)) >= TPM_VA_ALTA
    margen = TPM_MARGEN_VA if va_alta else TPM_MARGEN

    direccion = ("Over" if dif > margen
                 else "Under" if dif < -margen else "Neutro")
    degradado = (direccion == "Neutro" and va_alta and abs(dif) > TPM_MARGEN)
    return {"direccion": direccion, "est": round(est, 2), "ref": round(ref, 2),
            "dif": round(dif, 2), "margen": margen, "va_alta": va_alta,
            "degradado": degradado, "vis": lados["vis"], "loc": lados["loc"]}


def analizar_fundamentales(fund):
    """
    Calcula el sesgo de TOTALES y de EQUIPO a partir de abridores y alineaciones.
    Devuelve None si no hay datos. Convención de signo en el encabezado de la sección.
    """
    if not fund:
        return None
    lz = fund.get("lanzadores", {})
    p_vis, p_loc = lz.get("visitante", {}), lz.get("local", {})
    ali_vis = fund.get("alineacion_visitante", [])
    ali_loc = fund.get("alineacion_local", [])

    # --- Alineacion: proyeccion por partido si la ficha la trae ---
    apr_vis = fund.get("alineacion_proj_visitante")
    apr_loc = fund.get("alineacion_proj_local")
    _usa_proy_of = bool(apr_vis and apr_loc) and _proy_activa()
    if _usa_proy_of:
        (hr_vis, ops_vis, br_vis, n_bat_vis,
         kbb_of_vis, rcorr_of_vis) = _agg_alineacion_proj(apr_vis)
        (hr_loc, ops_loc, br_loc, n_bat_loc,
         kbb_of_loc, rcorr_of_loc) = _agg_alineacion_proj(apr_loc)
    else:
        hr_vis, ops_vis, br_vis, n_bat_vis = _agg_alineacion(ali_vis)
        hr_loc, ops_loc, br_loc, n_bat_loc = _agg_alineacion(ali_loc)
        kbb_of_vis = rcorr_of_vis = kbb_of_loc = rcorr_of_loc = None

    # HR Y BR EN DOS ESCALAS A LA VEZ. En modo "anclas_proy" el agregador
    # devuelve HR y SB POR PARTIDO, que es la escala que el IOF necesita: sus
    # anclas son IOF_METRICAS_PROY (HR/juego 1.190, SB/juego 0.730). Pero TODO
    # lo demas que lee HR y BR —el score de totales, el score de equipo, los
    # guards DS, el rescate, el pivote, la bifurcacion WHIP— compara contra
    # umbrales de TEMPORADA (70/90/100 en HR, 40/50 en BR, 10/20 en las
    # diferencias). Con HR por partido en el rango 0.8-1.7 esas comparaciones no
    # eran estrictas ni laxas: eran CONSTANTES. "hr_prom >= 90" no podia ser
    # cierto nunca y "hr_prom <= 70" no podia ser falso nunca, asi que cada
    # ficha se llevaba un -1 gratis hacia Under sin que ningun dato lo apoyara,
    # y su espejo Over estaba muerto. Lo mismo con BR, y las diferencias de HR y
    # de BR (dif >= 10) no repartieron un solo punto en 43 fichas.
    #   NO se convierte en el agregador —ahi rompería el IOF, que es el unico
    # consumidor al que la escala por partido le sirve—. Se convierte AQUI, y
    # los consumidores de escala de temporada leen las variables _eq.
    if (PROY_HR_BR_A_TEMPORADA and _usa_proy_of
            and PROY_MODO == "anclas_proy"):
        hr_vis_eq = int(round(hr_vis * PROY_G_TEMP))
        hr_loc_eq = int(round(hr_loc * PROY_G_TEMP))
        br_vis_eq = int(round(br_vis * PROY_G_TEMP))
        br_loc_eq = int(round(br_loc * PROY_G_TEMP))
    else:
        hr_vis_eq, hr_loc_eq = hr_vis, hr_loc
        br_vis_eq, br_loc_eq = br_vis, br_loc

    # Platoon retirado: 'alineacion_*' cruda ya no entra en las fichas y era su
    # unica fuente. Los contadores se quedan en 0 para no romper las firmas que
    # los exportan.
    vent_vis = vent_loc = 0

    efe_vis, efe_loc = p_vis.get("efe", 0.0), p_loc.get("efe", 0.0)
    # Mismo criterio que en la alineación: si un abridor no tiene EFE (0.0),
    # promediar con ese cero hundiría la combinada a la mitad. Se usa solo el
    # que sí tiene dato.
    efe_prom = round(_media_validos([efe_vis, efe_loc]), 2)
    # Registro de últimas salidas de cada abridor. Se deriva UNA vez y lo consume
    # todo lo que necesite la curva reciente: dispersión, oscilación, entradas
    # previstas y los canales nuevos de WHIP y HR/9.
    reg_vis, reg_loc = _registro9(p_vis), _registro9(p_loc)
    # Umbrales de diferencia de EFE, elevados por la dispersión de ambas curvas.
    pen_pry_f = fund.get("bullpen_proj") or {}
    _usa_proy_pen = bool(pen_pry_f) and _proy_activa()
    disp_vis, disp_loc = _disp_efe(p_vis, reg_vis), _disp_efe(p_loc, reg_loc)
    fuera_rango_vis = _efe_fuera_rango(p_vis, reg_vis)
    fuera_rango_loc = _efe_fuera_rango(p_loc, reg_loc)
    disp_media = round(_media_validos([disp_vis, disp_loc]), 2)
    # Entradas previstas de cada abridor: IP/G de la ficha si existe, si no el
    # límite de pitcheos, si no el defecto. Se calculan UNA vez y las consume
    # todo lo demás (EFE efectiva, WHIP efectivo, cuota de relevo, confianza).
    # Rotacion proyectada. Cuando la ficha la trae, el reparto de entradas y la
    # EFE/WHIP que entran en la mezcla del staff salen de ella y no de la
    # cascada de estimaciones de _ip_prevista. El IAB del abridor NO se toca:
    # sus diez metricas (FIP, WHIP, BAA, ultimas9, QS%, K/9) no estan en la
    # proyeccion, y mezclar las dos fuentes en un mismo indice contaria la misma
    # senal dos veces. Ver [3c-bis].
    _rot_v = _agg_rotacion_proj(pen_pry_f.get("visitante")) if _usa_proy_pen else None
    _rot_l = _agg_rotacion_proj(pen_pry_f.get("local"))     if _usa_proy_pen else None
    ip_ab_vis = _rot_v["ip"] if _rot_v else _ip_prevista(p_vis, reg_vis)
    ip_ab_loc = _rot_l["ip"] if _rot_l else _ip_prevista(p_loc, reg_loc)
    # Oscilación de EFE por abridor (veredicto de su curva sobre su propia EFE).
    osc_vis, osc_loc = oscilacion_efe(p_vis, reg_vis), oscilacion_efe(p_loc, reg_loc)
    umb_efe_1 = round(UMB_EFE_1 + UMB_DISP_PESO * disp_media, 2)
    umb_efe_2 = round(UMB_EFE_2 + UMB_DISP_PESO * disp_media, 2)
    lim_vis, lim_loc = p_vis.get("limite_pitches", 0), p_loc.get("limite_pitches", 0)
    lim_min = min(lim_vis, lim_loc)
    # Oscilación del PARTIDO: los dos veredictos, ponderados por las entradas que
    # cubre cada abridor —la EFE de quien lanza 6 entradas pesa más en efe_ef que
    # la de quien lanza 2, y su oscilación también—. Baja +1 · Neutra 0 · Alta −1.
    _osc_v = {"Baja": 1.0, "Neutra": 0.0, "Alta": -1.0}
    # EL PESO SALE DE LAS ULTIMAS 9 SALIDAS, NO DE LA ROTACION PROYECTADA.
    # La oscilacion de cada abridor es el veredicto de SU CURVA de ultimas
    # salidas sobre su propia EFE, y la proyeccion no la toca: osc_vis y osc_loc
    # salen identicos con proyeccion y sin ella. Lo que si cambiaba era el PESO
    # con que se combinan, y con el el veredicto del partido.
    #   La proyeccion APLANA las entradas por abridor —regresa las dos a ~5.5—
    # mientras el registro real las reparte (4.81 vs 6.78 en K4). Como el umbral
    # es +-0.5, es decir "el abridor que oscila cubre la mitad de las entradas",
    # aplanar los pesos deja el score pegado al corte y el veredicto Alta/Neutra
    # se decide por centesimas:
    #       K4  registro  -6.78/11.59 = -0.585 -> Alta
    #       50  proyeccion -5.55/11.26 = -0.493 -> Neutra
    #       J4  registro  -5.67/11.04 = -0.514 -> Alta
    #       49  proyeccion -5.39/10.88 = -0.495 -> Neutra
    # Eso movia el interruptor de CPA_DIRECCION_MODO="regimen" (Alta -> manda el
    # CPA, resto -> manda el PIC) y VOLTEABA el pick de "Carreras" en fichas
    # donde IAB, PIC, CP, sigma y Direccion Totales eran identicos a los de
    # mlb.py. Una magnitud que se mide sobre las ultimas 9 salidas tiene que
    # ponderarse con las entradas de esas mismas salidas.
    #   ip_ab_vis/ip_ab_loc NO se tocan: el reparto abridor/bullpen del IEF si
    # debe usar la rotacion proyectada, que es de lo que trata la proyeccion.
    _ow_vis = _ip_prevista(p_vis, reg_vis)
    _ow_loc = _ip_prevista(p_loc, reg_loc)
    _ow = [(_osc_v[c["nivel"]], i)
           for c, i in ((osc_vis, _ow_vis), (osc_loc, _ow_loc)) if c]
    if _ow:
        _wt = sum(w for _, w in _ow)
        _score = sum(v * w for v, w in _ow) / _wt
        osc_partido = "Baja" if _score >= 0.5 else "Alta" if _score <= -0.5 else "Neutra"
    else:
        osc_partido = None
    ops_glob = round(_media_validos([ops_vis, ops_loc]), 3)

    # ---------- BULLPEN ----------
    pen_raw = fund.get("bullpen") or {}
    pen_pry = pen_pry_f
    pen_vis = _agg_bullpen(pen_raw.get("visitante"), p_vis.get("nombre"),
                           pen_pry.get("visitante"))
    pen_loc = _agg_bullpen(pen_raw.get("local"),     p_loc.get("nombre"),
                           pen_pry.get("local"))
    # EFE efectiva del staff (abridor + relevo, ponderado por entradas previstas)
    # Con rotacion proyectada entra SU EFE, no la de temporada del abridor
    # nominal: en una ficha de opener la EFE del que abre una entrada no
    # describe las seis que cubre la rotacion. efe_vis/efe_loc siguen intactas
    # para todo lo demas —son la EFE del abridor y hay triggers que la leen tal
    # cual—; lo que cambia es solo lo que entra en LA MEZCLA.
    efe_ef_vis = _efe_efectiva(_rot_v["era"] if _rot_v else efe_vis,
                               ip_ab_vis, pen_vis)
    efe_ef_loc = _efe_efectiva(_rot_l["era"] if _rot_l else efe_loc,
                               ip_ab_loc, pen_loc)
    _efe_efs = [e for e in (efe_ef_vis, efe_ef_loc) if e]
    efe_ef = round(_media_validos(_efe_efs), 2) if _efe_efs else None
    # Agregado de pen del partido, ponderado por las entradas de relevo de cada lado
    rel_vis = max(0.0, 9.0 - ip_ab_vis)
    rel_loc = max(0.0, 9.0 - ip_ab_loc)
    # Pen medio del partido: solo entran los lados que TIENEN bullpen, ponderados
    # por sus entradas de relevo. Con un solo lado se usa ese; sin ninguno, None.
    _lados = [(p, w) for p, w in ((pen_vis, rel_vis), (pen_loc, rel_loc)) if p and w > 0]
    if _lados:
        _w = sum(w for _, w in _lados)
        pen_era_prom  = round(sum(p["era"] * w for p, w in _lados) / _w, 2)
        pen_whip_prom = round(sum(p["whip"] * w for p, w in _lados) / _w, 2)
        rel_total = round(_w, 1)
    else:
        pen_era_prom = pen_whip_prom = rel_total = None

    # WHIP efectivo del staff (abridor + relevo). El WHIP del abridor es opcional:
    # sin él, _whip_efectivo devuelve el del bullpen y todo queda como antes. Con él,
    # el tráfico del partido deja de describir solo las 3-4 entradas de relevo e
    # incorpora las 5-7 que lanza el abridor, que son la mayoría del juego.
    whip_ab_vis, whip_ab_loc = p_vis.get("whip"), p_loc.get("whip")
    whip_ef_vis = _whip_efectivo(_rot_v["whip"] if _rot_v else whip_ab_vis,
                                 ip_ab_vis, pen_vis)
    whip_ef_loc = _whip_efectivo(_rot_l["whip"] if _rot_l else whip_ab_loc,
                                 ip_ab_loc, pen_loc)
    _whip_efs = [w for w in (whip_ef_vis, whip_ef_loc) if w]
    whip_ef = round(_media_validos(_whip_efs), 2) if _whip_efs else None
    # Si NINGÚN abridor trae WHIP, se conserva exactamente el valor anterior
    # (media de bullpens ponderada por entradas de relevo), para que los archivos
    # sin el campo nuevo den resultados idénticos y el cambio no sea silencioso.
    # ¿El valor es un WHIP EFECTIVO de verdad, o solo bullpen por falta del dato?
    # De ello depende con qué escala se juzga: un número de bullpen medido contra
    # los umbrales del efectivo es un error de categoría.
    whip_ef_completo = bool(whip_ab_vis or whip_ab_loc)
    # Lectura de WHIP por equipo y dirección del partido.
    whip_m_vis, whip_lec_vis = lectura_whip(whip_ab_vis, pen_vis["whip"] if pen_vis else None)
    whip_m_loc, whip_lec_loc = lectura_whip(whip_ab_loc, pen_loc["whip"] if pen_loc else None)
    dir_whip = direccion_whip(whip_lec_vis, whip_lec_loc)
    if not whip_ef_completo:
        whip_ef = pen_whip_prom

    # ---------- SESGO TOTALES (todos los factores se listan) ----------
    score_t, det_t = 0, []
    if efe_prom > UMB_EFE_OVER:
        score_t += 1; det_t.append("EFE combinada {:.2f} alta (+1) → Over".format(efe_prom))
    elif efe_prom < UMB_EFE_UNDER:
        score_t -= 1; det_t.append("EFE combinada {:.2f} baja (-1) → Under".format(efe_prom))
    else:
        det_t.append("EFE combinada {:.2f} media (+0)".format(efe_prom))
    # Abridor corto: el flag ya NO es ciego. Que el bullpen entre temprano solo es
    # Over si el bullpen que entra es malo; con un pen sólido (NYY 2.55) empujar a
    # Over por "bullpen temprano" es exactamente al revés.
    if lim_min < UMB_PITCHES_CORTO and pen_era_prom is not None:
        if pen_era_prom >= UMB_PEN_ERA_OVER:
            score_t += 1
            det_t.append("Abridor corto ({}P) + bullpen flojo (EFE {:.2f} en ~{:.1f} IP relevo) (+1) → Over".format(
                lim_min, pen_era_prom, rel_total))
        elif pen_era_prom <= UMB_PEN_ERA_UNDER:
            score_t -= 1
            det_t.append("Abridor corto ({}P) pero bullpen sólido (EFE {:.2f} en ~{:.1f} IP relevo) (-1) → Under".format(
                lim_min, pen_era_prom, rel_total))
        else:
            det_t.append("Abridor corto ({}P), bullpen medio (EFE {:.2f}) (+0)".format(lim_min, pen_era_prom))
    elif lim_min < UMB_PITCHES_CORTO:
        score_t += 1
        det_t.append("Abridor corto ({}P) → bullpen temprano, sin datos de pen (+1) → Over".format(lim_min))
    elif lim_vis >= UMB_PITCHES_PROFUNDO and lim_loc >= UMB_PITCHES_PROFUNDO:
        score_t -= 1; det_t.append("Ambos abridores profundos ({}P) (-1) → Under".format(lim_min))
    else:
        det_t.append("Límite abridores ({}P) (+0)".format(lim_min))
    # Tráfico del bullpen: WHIP alto = corredores en las entradas que más se rompen.
    _w_over, _w_under = ((UMB_WHIPEF_OVER, UMB_WHIPEF_UNDER) if whip_ef_completo
                         else (UMB_PEN_WHIP_OVER, UMB_PEN_WHIP_UNDER))
    _w_etq = "WHIP ef" if whip_ef_completo else "WHIP pen"
    if whip_ef is not None:
        if whip_ef >= _w_over:
            score_t += 1; det_t.append("Staff con tráfico ({} {:.2f}) (+1) → Over".format(_w_etq, whip_ef))
        elif whip_ef <= _w_under:
            score_t -= 1; det_t.append("Staff limpio ({} {:.2f}) (-1) → Under".format(_w_etq, whip_ef))
        else:
            det_t.append("Staff {} medio ({:.2f}) (+0)".format(_w_etq, whip_ef))
    hr_prom = round(_media_validos([hr_vis_eq if n_bat_vis else None,
                                    hr_loc_eq if n_bat_loc else None]), 1)
    # BR promedio: mismo criterio que HR — un lado sin alineación no promedia.
    br_prom = round(_media_validos([br_vis_eq if n_bat_vis else None,
                                    br_loc_eq if n_bat_loc else None]), 1)
    if hr_prom >= UMB_HR_PROM_OVER:
        score_t += 1; det_t.append("HR promedio {:.1f} alto (+1) → Over".format(hr_prom))
    elif hr_prom <= UMB_HR_PROM_UNDER:
        score_t -= 1; det_t.append("HR promedio {:.1f} bajo (-1) → Under".format(hr_prom))
    else:
        det_t.append("HR promedio {:.1f} medio (+0)".format(hr_prom))
    if ops_glob > UMB_OPS_OVER:
        score_t += 1; det_t.append("OPS medio global {:.3f} (+1) → Over".format(ops_glob))
    elif ops_glob < UMB_OPS_UNDER:
        score_t -= 1; det_t.append("OPS medio global {:.3f} (-1) → Under".format(ops_glob))
    else:
        det_t.append("OPS medio global {:.3f} (+0)".format(ops_glob))
    # PLATOON RETIRADO. Vivia aqui con dos ramas que sumaban hasta +2 a score_t.
    # Se va porque su unica fuente era 'alineacion_*' cruda —la mano del
    # bateador, que la proyeccion por partido no trae— y esas listas ya no
    # entran en los ejecutores. Ver la nota larga en _agg_alineacion_proj.
    lean_t = "Over" if score_t > 0 else "Under" if score_t < 0 else "Neutro"

    # ---------- SESGO EQUIPO (+ visitante / - local) — todos los factores ----------
    score_e, det_e = 0, []
    # EFE abridor: dif >= 1.5 → +2 ; dif > 0.5 → +1 (signo hacia el de menor EFE)
    if efe_vis and efe_loc:
        dif_efe = abs(efe_vis - efe_loc)
        pts = 2 if dif_efe >= umb_efe_2 else 1 if dif_efe > umb_efe_1 else 0
        if pts and efe_vis < efe_loc:
            score_e += pts; det_e.append("Abridor visitante mejor EFE (L {:.2f} vs V {:.2f}, +{}) → visitante".format(efe_loc, efe_vis, pts))
        elif pts and efe_loc < efe_vis:
            score_e -= pts; det_e.append("Abridor local mejor EFE (L {:.2f} vs V {:.2f}, +{}) → local".format(efe_loc, efe_vis, pts))
        else:
            det_e.append("EFE abridor pareja (L {:.2f} vs V {:.2f}, dif {:.2f} < {:.2f} exigido, +0)".format(
                efe_loc, efe_vis, dif_efe, umb_efe_1))
    else:
        det_e.append("EFE abridor sin dato (+0)")
    # HR: dif >= 20 → +2 ; dif >= 10 → +1
    dif_hr = abs(hr_vis_eq - hr_loc_eq)
    pts = 2 if dif_hr >= UMB_HR_2 else 1 if dif_hr >= UMB_HR_1 else 0
    if pts and hr_vis_eq > hr_loc_eq:
        score_e += pts; det_e.append("Más poder visitante (HR L {} vs V {}, +{}) → visitante".format(hr_loc_eq, hr_vis_eq, pts))
    elif pts and hr_loc_eq > hr_vis_eq:
        score_e -= pts; det_e.append("Más poder local (HR L {} vs V {}, +{}) → local".format(hr_loc_eq, hr_vis_eq, pts))
    else:
        det_e.append("Poder parejo (HR L {} vs V {}, +0)".format(hr_loc_eq, hr_vis_eq))
    # OPS equipo: dif >= .020 → +1
    if ops_vis - ops_loc >= UMB_OPS_DIF:
        score_e += 1; det_e.append("Mejor OPS visitante (L {:.3f} vs V {:.3f}, +1) → visitante".format(ops_loc, ops_vis))
    elif ops_loc - ops_vis >= UMB_OPS_DIF:
        score_e -= 1; det_e.append("Mejor OPS local (L {:.3f} vs V {:.3f}, +1) → local".format(ops_loc, ops_vis))
    else:
        det_e.append("OPS parejo (L {:.3f} vs V {:.3f}, +0)".format(ops_loc, ops_vis))
    # BR: dif >= 20 → +2 ; dif >= 10 → +1
    dif_br = abs(br_vis_eq - br_loc_eq)
    pts = 2 if dif_br >= UMB_BR_2 else 1 if dif_br >= UMB_BR_1 else 0
    if pts and br_vis_eq > br_loc_eq:
        score_e += pts; det_e.append("Más velocidad visitante (BR L {} vs V {}, +{}) → visitante".format(br_loc_eq, br_vis_eq, pts))
    elif pts and br_loc_eq > br_vis_eq:
        score_e -= pts; det_e.append("Más velocidad local (BR L {} vs V {}, +{}) → local".format(br_loc_eq, br_vis_eq, pts))
    else:
        det_e.append("Velocidad pareja (BR L {} vs V {}, +0)".format(br_loc_eq, br_vis_eq))
    # Bullpen: dif EFE >= 0.80 → +2 ; >= 0.35 → +1 (signo hacia el de menor EFE)
    if pen_vis and pen_loc:
        dif_pen = abs(pen_vis["era"] - pen_loc["era"])
        pts = 2 if dif_pen >= UMB_PEN_ERA_2 else 1 if dif_pen >= UMB_PEN_ERA_1 else 0
        if pts and pen_vis["era"] < pen_loc["era"]:
            score_e += pts; det_e.append("Mejor bullpen visitante (EFE L {:.2f} vs V {:.2f}, +{}) → visitante".format(
                pen_loc["era"], pen_vis["era"], pts))
        elif pts and pen_loc["era"] < pen_vis["era"]:
            score_e -= pts; det_e.append("Mejor bullpen local (EFE L {:.2f} vs V {:.2f}, +{}) → local".format(
                pen_loc["era"], pen_vis["era"], pts))
        else:
            det_e.append("Bullpen parejo (EFE L {:.2f} vs V {:.2f}, +0)".format(pen_loc["era"], pen_vis["era"]))
    else:
        det_e.append("Bullpen sin dato (+0)")
    # PLATOON RETIRADO tambien aqui (valia +/-1 a score_e). Ver arriba.
    # --- Metodología de DOS ETAPAS para el lean de equipo ---
    # Etapa 1 (GATE): un equipo debe tener >= 2 puntos en EFE a su favor. Si
    #   ningún equipo lo cumple -> Neutro (no pasa a etapa 2).
    # Etapa 2: HR, Velocidad y OPS ya están sumados en score_e con sus valoraciones.
    #
    # EL GATE ERA DOBLE —EFE >= 2 **Y** platoon >= 1— y al retirar el platoon se
    # queda solo con la EFE. Esto AFLOJA el gate: antes un equipo con ventaja de
    # EFE pero sin ventaja de platoon quedaba en Neutro y ahora pasa. Es la
    # consecuencia inevitable de quitar media condicion de un AND; la alternativa
    # —subir el corte de EFE para compensar— seria inventarse un umbral sin nada
    # medido detras, y eso es peor que aceptar el aflojamiento y dejarlo escrito.
    g_dif_efe = abs(efe_vis - efe_loc) if (efe_vis and efe_loc) else 0.0
    g_efe_pts = 2 if g_dif_efe >= umb_efe_2 else 1 if g_dif_efe > umb_efe_1 else 0
    efe_pts_vis = g_efe_pts if (efe_vis and efe_loc and efe_vis < efe_loc) else 0
    efe_pts_loc = g_efe_pts if (efe_vis and efe_loc and efe_loc < efe_vis) else 0
    if efe_pts_vis >= 2:
        lean_e = "visitante"
    elif efe_pts_loc >= 2:
        lean_e = "local"
    else:
        lean_e = "Neutro"

    return {
        "efe_prom": efe_prom, "efe_vis": efe_vis, "efe_loc": efe_loc, "lim_min": lim_min,
        "hr_vis": hr_vis, "hr_loc": hr_loc, "br_vis": br_vis, "br_loc": br_loc,
        # Equivalente-temporada. "hr_vis"/"br_vis" quedan en la escala que
        # pide el IOF; todo umbral de temporada lee estas.
        "hr_vis_eq": hr_vis_eq, "hr_loc_eq": hr_loc_eq,
        "br_vis_eq": br_vis_eq, "br_loc_eq": br_loc_eq,
        "br_prom": br_prom,
        "ops_vis": ops_vis, "ops_loc": ops_loc, "ops_glob": ops_glob,
        "vent_vis": vent_vis, "vent_loc": vent_loc, "hr_prom": hr_prom,
        "n_bat_vis": n_bat_vis, "n_bat_loc": n_bat_loc,
        # Capa de proyeccion. 'proy_of' dice si el IOF se construyo con el
        # desglose por bateador; kbb/rcorr salen de ahi y sustituyen a los del
        # bloque "proyeccion" agregado.
        "proy_of": _usa_proy_of,
        "kbb_of_vis": kbb_of_vis, "kbb_of_loc": kbb_of_loc,
        "rcorr_of_vis": rcorr_of_vis, "rcorr_of_loc": rcorr_of_loc,
        "pen_vis": pen_vis, "pen_loc": pen_loc,
        "pen_era_prom": pen_era_prom, "pen_whip_prom": pen_whip_prom,
        "whip_ef_vis": whip_ef_vis, "whip_ef_loc": whip_ef_loc, "whip_ef": whip_ef,
        "whip_m_vis": whip_m_vis, "whip_m_loc": whip_m_loc,
        "whip_lec_vis": whip_lec_vis, "whip_lec_loc": whip_lec_loc,
        "dir_whip": dir_whip,
        "whip_ef_completo": whip_ef_completo,
        "whip_umb": (UMB_WHIPEF_OVER, UMB_WHIPEF_UNDER) if whip_ef_completo
                    else (UMB_PEN_WHIP_OVER, UMB_PEN_WHIP_UNDER),
        "rel_total": rel_total,
        "efe_ef_vis": efe_ef_vis, "efe_ef_loc": efe_ef_loc, "efe_ef": efe_ef,
        "lim_vis": lim_vis, "lim_loc": lim_loc,
        "ip_ab_vis": ip_ab_vis, "ip_ab_loc": ip_ab_loc,
        "rot_vis": _rot_v, "rot_loc": _rot_l,
        "fip_vis": p_vis.get("fip"), "fip_loc": p_loc.get("fip"),
        "brecha_fip_vis": (round(efe_vis - p_vis["fip"], 2)
                           if p_vis.get("fip") and efe_vis else None),
        "brecha_fip_loc": (round(efe_loc - p_loc["fip"], 2)
                           if p_loc.get("fip") and efe_loc else None),
        "ip_temp_vis": p_vis.get("ip"), "ip_temp_loc": p_loc.get("ip"),
        "qs_pct_vis": (round(100.0 * p_vis["qs"] / p_vis["g"], 1)
                       if p_vis.get("qs") and p_vis.get("g") else None),
        "qs_pct_loc": (round(100.0 * p_loc["qs"] / p_loc["g"], 1)
                       if p_loc.get("qs") and p_loc.get("g") else None),
        "estado_vis": p_vis.get("estado", ""), "estado_loc": p_loc.get("estado", ""),
        # Las fichas crudas de los dos abridores. Las consume cab_partido(),
        # que corre en evaluar() porque necesita los IOF —calculados despues— y
        # no tendria de donde sacarlas si no. Prefijo "_" : es un insumo interno,
        # no una magnitud publicable como las demas claves de este dict.
        "_pit_vis": p_vis, "_pit_loc": p_loc,
        # Las alineaciones en ORDEN. El resto del modelo solo consume sus
        # agregados (_agg_alineacion), que promedian los nueve y pierden el orden;
        # la TPM necesita distinguir el tope del resto, asi que guarda la lista.
        "_ali_visitante": ali_vis, "_ali_local": ali_loc,
        # Registro de últimas salidas. Los cuatro derivados se publican pero NO
        # alimentan ningún trigger todavía: hr9 y whip9 son canales nuevos y
        # meterlos en la cadena de casos sin haberlos visto en una decena de
        # partidos movería veredictos a ciegas. efe9 se publica para poder
        # comparar la forma reciente contra la EFE de temporada, que es la que
        # sigue mandando en todos los cálculos.
        "reg_vis": reg_vis, "reg_loc": reg_loc,
        "efe9_vis": reg_vis["efe9"] if reg_vis else None,
        "efe9_loc": reg_loc["efe9"] if reg_loc else None,
        "whip9_vis": reg_vis["whip9"] if reg_vis else None,
        "whip9_loc": reg_loc["whip9"] if reg_loc else None,
        "hr9_vis": reg_vis["hr9"] if reg_vis else None,
        "hr9_loc": reg_loc["hr9"] if reg_loc else None,
        "hr9_prom": (round(_media_validos(
            [reg_vis["hr9"] if reg_vis else None,
             reg_loc["hr9"] if reg_loc else None]), 2)
            if (reg_vis or reg_loc) else None),
        "disp_vis": disp_vis, "disp_loc": disp_loc, "disp_media": disp_media,
        "fuera_rango_vis": fuera_rango_vis, "fuera_rango_loc": fuera_rango_loc,
        "osc_vis": osc_vis, "osc_loc": osc_loc, "osc_partido": osc_partido,
        # IAB. Se publica para seguimiento: NINGÚN trigger lo consume todavía.
        # Mismo criterio que se aplicó a efe9/hr9/whip9 cuando se añadieron —
        # meter un canal nuevo en la cadena de casos sin haberlo visto sobre una
        # decena de partidos movería veredictos a ciegas.
        "iab_vis": indice_abridor(p_vis, reg_vis, osc_vis),
        "iab_loc": indice_abridor(p_loc, reg_loc, osc_loc),
        "ipen_vis": indice_bullpen(pen_vis),
        "ipen_loc": indice_bullpen(pen_loc),
        "umb_efe_1": umb_efe_1, "umb_efe_2": umb_efe_2,
        "score_t": score_t, "lean_t": lean_t, "det_t": det_t,
        "score_e": score_e, "lean_e": lean_e, "det_e": det_e,
    }


def _pry_ofensiva(pry):
    """
    Las dos magnitudes OFENSIVAS que solo existen en el bloque "proyeccion":

      kbb   K/BB de la ofensiva. MÁS BAJO ES MEJOR: menos ponches por cada
            boleto = más corredores por vías que no dependen de conectar.
      rcorr Carreras por corredor puesto en base. Mide CONVERSIÓN: separa al
            equipo que anota porque crea tráfico del que anota porque lo
            aprovecha. Los corredores que crea una ofensiva son los que concede
            el staff rival, que en una proyección espejo es el mismo número.

    Devuelve las claves a None si no hay bloque. Lo consumen el IOF y
    analizar_proyeccion, para que la aritmética viva en un solo sitio.
    """
    vacio = {"kbb_vis": None, "kbb_loc": None,
             "rcorr_vis": None, "rcorr_loc": None,
             "cor_vis": None, "cor_loc": None}
    if not pry:
        return vacio
    # CADA LADO SE CALCULA CON LO QUE TENGA. Antes bastaba que faltara UN lado
    # para devolver los seis campos a None, y con eso el IOF de los DOS equipos
    # perdía sus dos métricas de proyección y encogía por "sin bloque". El kbb
    # sólo necesita los datos de su propio lado; el rcorr sí necesita los dos
    # (cruza carreras propias contra corredores del rival) y se queda en None
    # cuando falte el otro, que es lo correcto: ese sí es un dato ausente.
    v, l = pry.get("visitante") or {}, pry.get("local") or {}
    if not v and not l:
        return vacio

    def _cor(d):
        """Corredores concedidos por juego: H + BB crudos, o WHIP x IP."""
        h, bb, ip = d.get("h_ac"), d.get("bb_ac"), d.get("ip_staff")
        if h is not None and bb is not None and ip:
            return round(h + bb, 2)
        w = d.get("whip_staff")
        return round(w * ip, 2) if w and ip else None

    def _kbb(d):
        k, bb = d.get("k_of"), d.get("bb_of")
        return round(k / bb, 2) if k and bb else None

    cor_v, cor_l = _cor(v), _cor(l)
    r_v, r_l = v.get("r"), l.get("r")
    return {
        "kbb_vis": _kbb(v),
        "kbb_loc": _kbb(l),
        # ofensiva visitante contra los corredores que concede el staff LOCAL
        "rcorr_vis": round(r_v / cor_l, 3) if r_v and cor_l else None,
        "rcorr_loc": round(r_l / cor_v, 3) if r_l and cor_v else None,
        "cor_vis": cor_v,
        "cor_loc": cor_l,
    }


def _pry_linea_lado(run):
    """
    Extrae (lado, línea) de la cadena de RUN: 'Over 8.5 [K]' -> ('Over', 8.5).
    Devuelve (None, None) si no hay señal o no se puede leer el número.
    """
    txt = str(run or "")
    lado = "Over" if txt.startswith("Over") else "Under" if txt.startswith("Under") else None
    if not lado:
        return None, None
    m = re.search(r"(\d+(?:\.\d+)?)", txt)
    return (lado, float(m.group(1))) if m else (lado, None)


def analizar_proyeccion(pry, run, prom_conjunto, prom_conjunto_amp, dsv_prom,
                        fund=None):
    """
    Lee el bloque "proyeccion" de la ficha (proyección de un TERCERO para este
    partido, no dato observado) y devuelve su contraste contra el modelo.

    Cuatro salidas, con destinos distintos:

      1) CONTRASTE DE LÍNEA -> puntúa en FUERZA. La proyección confirma el lado
         del RUN si su total cae del lado correcto de la línea, lo contradice si
         cae del otro. Bandas por magnitud (PRY_BANDA_*).

      2) INDEPENDENCIA -> gobierna si la confirmación vale. Si la proyección casi
         repite el conjunto corto, no aporta información nueva y su acuerdo se
         anula (ver PRY_IND_MIN). El desacuerdo nunca se anula.

      3) CONTEXTO -> ratios de coherencia que se imprimen en [3]. No puntúan.
         Con dos equipos no hay correlación estadística que calcular; lo que hay
         son razones entre magnitudes proyectadas y su distancia a lo que el
         modelo mide por su cuenta.

      4) AUDITORÍA -> avisos de captura. Si el WHIP proyectado y el que calcula
         el modelo se separan más de PRY_WHIP_AVISO, lo más probable es una
         errata en `bullpen` o en el `whip` del abridor de la ficha.

    Devuelve None si no hay bloque de proyección: el modelo se comporta como si
    la sección no existiera.
    """
    if not pry:
        return None
    v, l = pry.get("visitante") or {}, pry.get("local") or {}
    if not v or not l:
        return None

    # La ficha trae las columnas CRUDAS de la tabla (IP, H, BB, R, ER): la
    # directriz de extracción es literal y no autoriza al extractor a calcular.
    # Los dos derivados se construyen aquí. Si un archivo antiguo ya trae
    # whip_staff / r_menos_er escritos a mano, se respetan.
    def _derivar(d):
        d = dict(d)
        if d.get("whip_staff") is None:
            h, bb, ip = d.get("h_ac"), d.get("bb_ac"), d.get("ip_staff")
            if h is not None and bb is not None and ip:
                d["whip_staff"] = round((h + bb) / ip, 3)
        if d.get("r_menos_er") is None:
            ra, er = d.get("r_ac"), d.get("er_ac")
            if ra is not None and er is not None:
                d["r_menos_er"] = round(ra - er, 2)
        return d

    v, l = _derivar(v), _derivar(l)

    r_v, r_l = v.get("r"), l.get("r")
    total = pry.get("total_proyectado")
    if total is None and r_v is not None and r_l is not None:
        total = round(r_v + r_l, 2)
    if total is None:
        return None

    # --- 1) contraste de línea ---
    lado, linea = _pry_linea_lado(run)
    brecha = veredicto = None
    banda = "N/A"
    puntos = 0.0
    if lado and linea is not None:
        # Brecha con el signo leído DESDE el lado predicho: positiva = a favor.
        brecha = round(total - linea, 2) if lado == "Over" else round(linea - total, 2)
        mag = abs(brecha)
        if mag < PRY_BANDA_LEVE:
            banda, veredicto = "Neutro", "NEUTRO"
        else:
            banda = "fuerte" if mag >= PRY_BANDA_FUERTE else "leve"
            veredicto = "CONFIRMA" if brecha > 0 else "CONTRADICE"

    # --- 2) independencia respecto del conjunto corto ---
    delta_conj = round(total - prom_conjunto, 2) if prom_conjunto else None
    redundante = delta_conj is not None and abs(delta_conj) < PRY_IND_MIN
    if veredicto == "CONFIRMA":
        puntos = (PRY_CONFIRMA_FUERTE if banda == "fuerte" else PRY_CONFIRMA_LEVE)
        if redundante:
            puntos = 0.0
    elif veredicto == "CONTRADICE":
        puntos = (PRY_CONTRADICE_FUERTE if banda == "fuerte" else PRY_CONTRADICE_LEVE)

    # Dónde cae el total proyectado dentro de la dispersión reciente del propio
    # partido. Esta sí es una medida real: el punto medio y la σ salen de los 10
    # resultados de cada equipo, no de la proyección.
    z_amp = (round((total - prom_conjunto_amp) / dsv_prom, 2)
             if dsv_prom and prom_conjunto_amp else None)

    # --- 3) contexto: razones de coherencia de la propia proyección ---
    # Las cuatro magnitudes ofensivas salen del helper compartido con el IOF.
    _of = _pry_ofensiva(pry)
    cor_v, cor_l = _of["cor_vis"], _of["cor_loc"]
    ef_v, ef_l = _of["rcorr_vis"], _of["rcorr_loc"]

    def _sucias(d):
        """Cuota de carreras no limpias sobre las permitidas."""
        rme, ra = d.get("r_menos_er"), d.get("r_ac")
        return round(100.0 * rme / ra, 1) if rme and ra else None

    whip_v, whip_l = v.get("whip_staff"), l.get("whip_staff")
    whip_pry = (round(_media_validos([whip_v, whip_l]), 3)
                if (whip_v or whip_l) else None)

    # --- 4) auditoría contra lo que el modelo calcula por su cuenta ---
    avisos = []
    d_whip = None
    if fund and whip_pry and fund.get("whip_ef"):
        d_whip = round(whip_pry - fund["whip_ef"], 3)
        if abs(d_whip) >= PRY_WHIP_AVISO:
            # Dos lecturas posibles, y desde aquí no se distinguen: o hay una
            # errata en `bullpen`/`whip` del abridor, o el desacuerdo es real
            # —el modelo pesa el staff DE HOY y la proyección un agregado más
            # amplio—. El aviso solo señala dónde mirar.
            avisos.append("WHIP proyectado {:.3f} vs modelo {:.2f} (Δ {:+.3f}): "
                          "comprobar captura de bullpen/abridor, o desacuerdo "
                          "real sobre el staff de hoy".format(
                              whip_pry, fund["whip_ef"], d_whip))

    return {
        "total": round(total, 2), "r_vis": r_v, "r_loc": r_l,
        "lado": lado, "linea": linea, "brecha": brecha,
        "banda": banda, "veredicto": veredicto, "puntos": puntos,
        "delta_conj": delta_conj, "redundante": redundante, "z_amp": z_amp,
        "whip_vis": whip_v, "whip_loc": whip_l, "whip_pry": whip_pry,
        "d_whip": d_whip,
        "cor_vis": cor_v, "cor_loc": cor_l,
        "ef_vis": ef_v, "ef_loc": ef_l,
        "kbb_vis": _of["kbb_vis"], "kbb_loc": _of["kbb_loc"],
        "sucias_vis": _sucias(v), "sucias_loc": _sucias(l),
        "avisos": avisos,
    }


def confianza_run(fund, run, idx_over=50, idx_under=50, casos_run=None,
                  degradado=False, pivotado=False, pry=None, pic=None,
                  linea_cp=None):
    """
    Confianza sobre el RUN predicho. Se compone de DOS medidas independientes:

    CALIDAD (0-100) — ¿son fiables los insumos? 100 menos penalizaciones:
      1) EFE fuera de su propia curva  -> dato imposible, castigo fijo.
      2) Oscilación de la curva        -> si la curva del abridor DESMIENTE su
                                          propia EFE, esa EFE vale menos. Escala
                                          por las entradas que cubre (un opener
                                          con la curva rota contamina menos que
                                          uno de 7 IP).
      3) Cuota de entradas de relevo   -> ocho brazos de los que no medimos
                                          volatilidad son menos predecibles.
      4) Datos de entrada ausentes     -> el modelo se penaliza por no saber.

    FUERZA (0-100) — ¿es fuerte la señal? Parte del índice homologado del lado
    predicho y lo corrige por casos concurrentes, veredicto de los fundamentales,
    transformaciones (degrade / pivote) y el ACUERDO CON EL PIC — la única
    lectura de carreras del informe que no comparte insumos con el RUN.

    CONFIANZA = la MENOR de las dos. Un dato impecable sobre una señal débil no
    es confiable, y una señal fuerte sobre datos rotos tampoco; el mínimo respeta
    las dos cosas, la media las escondería.

    SIN RUN. La confianza SIGUE calculándose: lo que califica es la lectura de
    totales que [7] publica, y esa existe con RUN o sin él —el renglón "Carreras"
    sale siempre—. Sin RUN el lado lo pone el PIC, y el término de acuerdo con el
    RUN vale CERO: un RUN que no existe no confirma ni desmiente nada, y
    castigar su ausencia sería castigar dos veces (el índice del lado ya recoge
    que no hubo casos suficientes). Las correcciones que hablan del RUN —degrade,
    pivote, veredicto de fundamentales, proyección— tampoco se aplican.

    NO altera la señal. Devuelve None si no hay nada que calificar.
    """
    if fund is None:
        return None
    hay_run = bool(run) and not run.startswith("Sin señal")
    lado_pic = None
    if pic and linea_cp and not pic["asimetrico"]:
        lado_pic = ("Over" if pic["total_iab"] > round(linea_cp * 2) / 2.0
                    else "Under")
    if not hay_run and lado_pic is None:
        return None
    pen = []

    for et, fr in (("L", fund["fuera_rango_loc"]), ("V", fund["fuera_rango_vis"])):
        if fr:
            pen.append(("EFE {} fuera de su rango".format(et), PEN_FUERA_RANGO))

    # La σ de la curva GLOBAL no sirve para esto: en abril se dispara por muestra
    # corta y exagera la volatilidad de todo el año. Se usa el veredicto de
    # OSCILACIÓN, que compara la EFE contra su banda reciente y sus dos puntos de
    # deriva. Se pondera por las entradas que cubre el abridor: una curva rota en
    # un opener de 2 IP contamina menos que en uno de 7.
    for et, osc, ip in (("L", fund["osc_loc"], fund["ip_ab_loc"]),
                        ("V", fund["osc_vis"], fund["ip_ab_vis"])):
        if osc is None:
            continue
        base = (PEN_OSC_ALTA if osc["nivel"] == "Alta"
                else PEN_OSC_NEUTRA if osc["nivel"] == "Neutra" else 0.0)
        if not base:
            continue
        p = base * (ip / 9.0)
        if p >= 0.5:
            pen.append(("oscilacion {} {} ({:.1f} IP)".format(et, osc["nivel"], ip),
                        round(p, 1)))

    # Muestra: una EFE sobre 30 entradas no es la misma estimación que sobre 140.
    for et, ipt in (("L", fund.get("ip_temp_loc")), ("V", fund.get("ip_temp_vis"))):
        if ipt and ipt < UMB_IP_MUESTRA:
            pen.append(("EFE {} sobre solo {:.1f} IP de temporada".format(et, ipt),
                        round(PEN_MUESTRA * (1.0 - ipt / UMB_IP_MUESTRA), 1)))
    # Parte de lesión: el abridor no es el de siempre y su profundidad es incierta.
    for et, est in (("L", fund.get("estado_loc")), ("V", fund.get("estado_vis"))):
        if est:
            pen.append(("abridor {} con parte: {}".format(et, est), PEN_LESION))

    if fund["rel_total"]:
        cuota = fund["rel_total"] / 18.0
        pen.append(("bullpen cubre {:.0f}% del partido ({:.1f} IP)".format(
            cuota * 100, fund["rel_total"]), round(PEN_RELEVO * cuota, 1)))

    huecos = []
    if fund["n_bat_loc"] < 9:
        huecos.append("alineación L ({} bat.)".format(fund["n_bat_loc"]))
    if fund["n_bat_vis"] < 9:
        huecos.append("alineación V ({} bat.)".format(fund["n_bat_vis"]))
    if not fund["disp_loc"]:
        huecos.append("rango EFE L")
    if not fund["disp_vis"]:
        huecos.append("rango EFE V")
    if fund["pen_loc"] is None or not fund["pen_loc"]["filtrado"]:
        huecos.append("bullpen L")
    if fund["pen_vis"] is None or not fund["pen_vis"]["filtrado"]:
        huecos.append("bullpen V")
    if huecos:
        pen.append(("sin dato: " + ", ".join(huecos), PEN_HUECO * len(huecos)))

    calidad = int(max(0, min(100, round(100 - sum(p for _, p in pen)))))
    pen.sort(key=lambda x: -x[1])

    # ---------------- FUERZA ----------------
    # El lado que se califica: el del RUN si lo hay; si no, el que publica el PIC.
    lado = (("Over" if run.startswith("Over") else "Under") if hay_run
            else lado_pic)
    idx = idx_over if lado == "Over" else idx_under
    det_f = [("Idx {} del lado {}".format(idx, lado), 0.0)]
    fuerza = float(idx)

    n_casos = len([1 for d, _ in (casos_run or []) if d == lado])
    if n_casos > 1:
        b = min(FZA_CASO_EXTRA * (n_casos - 1), FZA_CASO_TOPE)
        fuerza += b
        det_f.append(("{} casos concurrentes".format(n_casos), b))

    _vt = fund.get("veredicto_t") or ""
    if _vt.startswith("CONFIRMA"):
        fuerza += FZA_CONFIRMA
        det_f.append(("fundamentales confirman", FZA_CONFIRMA))
    elif _vt.startswith("CONTRADICE"):
        fuerza += FZA_CONTRADICE
        det_f.append(("fundamentales contradicen", FZA_CONTRADICE))

    if hay_run and (degradado or pivotado):
        fuerza += FZA_TRANSFORMADA
        det_f.append(("señal {}".format("degradada" if degradado else "pivotada"),
                      FZA_TRANSFORMADA))

    # Segundo veredicto sobre el mismo material (proyección externa). Solo toca
    # la FUERZA: no ensucia los insumos, debilita o refuerza la conclusión. La
    # confirmación redundante entra con 0 puntos pero se deja trazada, para que
    # en el detalle se vea que se miró y por qué no contó.
    if pry and pry.get("veredicto") in ("CONFIRMA", "CONTRADICE"):
        fuerza += pry["puntos"]
        _et = "proyección {} ({:+.2f} vs línea{})".format(
            pry["veredicto"].lower(), pry["brecha"],
            ", redundante" if pry["redundante"] and pry["veredicto"] == "CONFIRMA" else "")
        det_f.append((_et, pry["puntos"]))

    # ACUERDO RUN/MODELO ↔ CARRERAS. Tres estados, y el tercero no es un empate
    # disimulado sino un cero de verdad:
    #   coinciden       -> premio
    #   se contradicen  -> castigo
    #   RUN sin señal   -> 0. No hay segunda opinión que contrastar. Restar por
    #                      su ausencia castigaría dos veces, porque el índice del
    #                      lado ya refleja que no se juntaron casos suficientes.
    # En duelo asimétrico tampoco se evalúa: ahí la lectura del PIC no vale (ver
    # FZA_PIC_*).
    if pic and linea_cp:
        if pic["asimetrico"]:
            det_f.append(("acuerdo no evaluado (duelo asimetrico)", 0.0))
        elif not hay_run:
            det_f.append(("RUN sin señal: no suma ni resta", 0.0))
        else:
            _b = FZA_PIC_ACUERDO if lado_pic == lado else FZA_PIC_DESACUERDO
            det_f.append(("RUN {} la lectura de Carreras ({})".format(
                "confirma" if _b > 0 else "contradice", lado_pic), _b))
            fuerza += _b

    fuerza = int(max(0, min(100, round(fuerza))))
    valor = min(calidad, fuerza)
    nivel = "Alta" if valor >= CONF_ALTA else "Media" if valor >= CONF_MEDIA else "Baja"
    return {"valor": valor, "nivel": nivel, "detalle": pen,
            "calidad": calidad, "fuerza": fuerza, "det_fuerza": det_f}


def guard_totales(totales, run_dir, fund=None):
    """
    ¿El mercado de totales contradice el lado predicho por RUN?
    Devuelve (activo, var_over, var_under). Se activa solo si:
      · la cuota Over y la Under varían >= GUARD_VAR_TOTALES cada una,
      · en sentidos opuestos (una sube, la otra baja) — el dinero eligió lado,
      · ese lado es el CONTRARIO al que predice RUN,
      · Y el staff no es extremo EN EL SENTIDO DEL LADO QUE SE RETIRA:
          para cancelar un Over  -> EFE ef <= GUARD_MERC_EFE_O y WHIP ef <= GUARD_MERC_WHIP_O
          para cancelar un Under -> EFE ef >= GUARD_MERC_EFE_U y WHIP ef >= GUARD_MERC_WHIP_U
        Con un staff más extremo que eso, los fundamentales mandan sobre el
        movimiento de cuotas y el guard NO cancela.
    Una cuota que se acorta es dinero entrando; la que se alarga, dinero saliendo.
    Sin fundamentales, los dos triggers de staff no se pueden evaluar y el guard
    no se activa: cancelar sin poder comprobarlos sería decidir a ciegas.
    """
    vo = variacion_pct(totales.get("open_over", 0), totales.get("curr_over", 0))
    vu = variacion_pct(totales.get("open_under", 0), totales.get("curr_under", 0))
    if run_dir not in ("Over", "Under"):
        return False, vo, vu
    if fund is None:
        return False, vo, vu
    if run_dir == "Over":
        _staff_ok = (_le_opt(fund["efe_ef"], GUARD_MERC_EFE_O)
                     and _le_opt(fund["whip_ef"], GUARD_MERC_WHIP_O))
    else:
        _staff_ok = (_ge_opt(fund["efe_ef"], GUARD_MERC_EFE_U)
                     and _ge_opt(fund["whip_ef"], GUARD_MERC_WHIP_U))
    if not _staff_ok:
        return False, vo, vu
    g = GUARD_VAR_TOTALES
    hacia_under = (vo >= g and vu <= -g)
    hacia_over  = (vu >= g and vo <= -g)
    activo = ((run_dir == "Over" and hacia_under)
              or (run_dir == "Under" and hacia_over))
    return activo, vo, vu


def guard_ds(run, dsv_prom, dir_tot=None, dir_whip=None, curva_tot=None,
              u_ds=None, u_ds_alt=None,
             fund=None):
    """
    ¿La volatilidad del entorno desaconseja el lado predicho?

    En LAS DOS RAMAS se exigen además tres triggers de ENTORNO, en espejo según
    el lado que se retira. Sin fundamentales no se pueden comprobar y el guard
    no cancela nada.
      · para cancelar un Over  -> entorno BAJO: WHIP ef <= GUARD_DS_WHIP_O ·
        OPS prom <= GUARD_DS_OPS_O · HR prom <= GUARD_DS_HR_O
      · para cancelar un Under -> entorno ALTO: WHIP ef >= GUARD_DS_WHIP_U ·
        OPS prom >= GUARD_DS_OPS_U · HR prom >= GUARD_DS_HR_U
    La σ dice que el partido es errático, no hacia dónde. Estos tres lo acotan
    al escenario donde la volatilidad amenaza de verdad al lado predicho.

    Se activa cuando se cumplen TODAS:
      · σ media >= GUARD_DS_UMBRAL
      · RUN Over  con línea <= GUARD_DS_LINEA, o
        RUN Under con línea <= GUARD_DS_LINEA
    RAMA 3 (independiente de las otras dos y de su filtro de entorno; solo actúa
    contra el Under y solo con línea corta). Sus SEIS triggers obligatorios:
      · línea <= GUARD_DS3_CONJ · σ media >= GUARD_DS_UMBRAL
      · WHIP ef >= GUARD_DS3_WHIP · OPS prom >= GUARD_DS3_OPS
      · HR prom >= GUARD_DS3_HR  · BR prom >= GUARD_DS3_BR
    RAMA ALTERNA (independiente de la anterior, basta con que una se cumpla):
      · σ media >= GUARD_DS_UMBRAL_ALT (5.0), y en espejo:
          RUN Over  con línea <= GUARD_DS_LINEA  y  Curva totales Under
          RUN Under con línea <= GUARD_DS_LINEA  y  Curva totales Over
    Con esa volatilidad, la forma reciente de los dos equipos ya es entorno
    suficiente y no se exigen los tres marcadores de dirección.

      · entorno CONTRARIO al lado de RUN, en espejo:
          para cancelar un Under -> dir. Totales Over o Indefinida ·
                                    dir. WHIP Over o Neutro · curva Over o Neutro
          para cancelar un Over  -> dir. Totales Under o Indefinida ·
                                    dir. WHIP Under o Neutro · curva Under o Neutro
    La línea es la que emite RUN (CONJUNTO corto redondeado a .5).

    Los tres triggers de entorno acotan el guard al escenario donde la
    volatilidad de verdad amenaza: mercado, tráfico en bases y forma reciente que
    no empujan hacia el lado predicho. Con cualquiera de ellos a favor de RUN, la
    σ alta deja de ser el riesgo dominante y el guard no interviene.
    """
    _u_ds = GUARD_DS_UMBRAL if u_ds is None else u_ds
    _u_alt = GUARD_DS_UMBRAL_ALT if u_ds_alt is None else u_ds_alt
    if not run or dsv_prom < _u_ds:
        return False
    _linea = None
    _partes = run.split()
    if len(_partes) >= 2:
        try:
            _linea = float(_partes[1])
        except ValueError:
            _linea = None
    # RAMA 3 — solo contra el Under, y de LÍNEA BAJA. Se resuelve la PRIMERA y
    # por fuera del filtro de entorno de las otras dos: es autocontenida, sus
    # seis triggers son los únicos que la gobiernan. Desde que la principal y la
    # alterna piden línea <= GUARD_DS_LINEA, ya no cubre un hueco de LÍNEA sino
    # de ENTORNO: sigue siendo la única vía que cancela un Under sin pasar por
    # el filtro de dir. Totales / dir. WHIP / curva. El argumento es que un
    # entorno alto por los CUATRO canales —tráfico, bateo, potencia y corredores
    # en base— contra una línea que pide pocas carreras, con σ alta encima, es
    # justo donde un Under revienta.
    if (run.startswith("Under") and fund is not None and _linea is not None
            and _linea <= GUARD_DS3_CONJ
            and _ge_opt(fund["whip_ef"], GUARD_DS3_WHIP)
            and _ge_opt(fund["ops_glob"], GUARD_DS3_OPS)
            and _ge_opt(fund["hr_prom"], GUARD_DS3_HR)
            and _ge_opt(fund["br_prom"], GUARD_DS3_BR)):
        return True
    # Entorno por los tres canales, en espejo según el lado que se retira. Se
    # evalúa una vez y vale para la rama principal y la alterna.
    if run.startswith("Over"):
        _ent_ok = (fund is not None
                   and _le_opt(fund["whip_ef"], GUARD_DS_WHIP_O)
                   and _le_opt(fund["ops_glob"], GUARD_DS_OPS_O)
                   and _le_opt(fund["hr_prom"], GUARD_DS_HR_O))
    else:
        _ent_ok = (fund is not None
                   and _ge_opt(fund["whip_ef"], GUARD_DS_WHIP_U)
                   and _ge_opt(fund["ops_glob"], GUARD_DS_OPS_U)
                   and _ge_opt(fund["hr_prom"], GUARD_DS_HR_U))
    if not _ent_ok:
        return False
    partes_ = run.split()
    try:
        linea_ = float(partes_[1]) if len(partes_) >= 2 else None
    except ValueError:
        linea_ = None
    # Rama alterna, en espejo. Se resuelve antes que la principal porque no
    # comparte sus triggers de entorno.
    if dsv_prom >= _u_alt and linea_ is not None:
        if (run.startswith("Over") and linea_ <= GUARD_DS_LINEA
                and curva_tot == "Under"):
            return True
        if (run.startswith("Under") and linea_ <= GUARD_DS_LINEA
                and curva_tot == "Over"):
            return True
    if run.startswith("Over"):
        _ent = (dir_tot in ("Under", "Indefinida")
                and dir_whip in ("Under", "Neutro")
                and curva_tot in ("Under", "Neutro"))
    elif run.startswith("Under"):
        _ent = (dir_tot in ("Over", "Indefinida")
                and dir_whip in ("Over", "Neutro")
                and curva_tot in ("Over", "Neutro"))
    else:
        return False
    if not _ent:
        return False
    partes = run.split()
    if len(partes) < 2:
        return False
    try:
        linea = float(partes[1])
    except ValueError:
        return False
    if run.startswith("Over"):
        return linea <= GUARD_DS_LINEA
    if run.startswith("Under"):
        return linea <= GUARD_DS_LINEA
    return False


def curva_contra(resultados, mid, n=10):
    """
    Curva de totales de un equipo sobre sus últimos n partidos.

    El PUNTO MEDIO es COMÚN a los dos equipos (el CONJUNTO amplio del
    enfrentamiento), no la media de cada equipo. Es la condición para que los dos
    veredictos sean comparables entre sí: con la media propia el estadístico queda
    centrado por construcción, se pierde el nivel — que es lo único que decide un
    over/under — y lo que acaba midiendo es la asimetría de la cola.

    Cada partido se marca Over si su total supera el punto medio, Under si queda
    por debajo; los empates exactos no puntúan (push). El veredicto sale del
    reparto sobre los partidos decisivos.

    Devuelve dict: {n, mid, overs, unders, pct, veredicto}.
    """
    sub = [(a, b) for (a, b) in (resultados or [])[:n] if not (a == 0 and b == 0)]
    if not sub or not mid:
        return {"n": 0, "mid": mid or 0.0, "overs": 0, "unders": 0, "pct": 0.0,
                "veredicto": "Neutro"}
    tot = [a + b for (a, b) in sub]
    overs  = sum(1 for t in tot if t > mid)
    unders = sum(1 for t in tot if t < mid)
    # El reparto se mide sobre los partidos DECISIVOS (los que caen exactamente en
    # el punto medio son push y no informan de ningún lado).
    decisivos = overs + unders
    pct = overs / float(decisivos) if decisivos else 0.5
    if decisivos < GUARD_CONTRA_MIN_N:
        ver = "Neutro"
    elif pct >= GUARD_CONTRA_PCT_OVER:
        ver = "Over"
    elif pct <= GUARD_CONTRA_PCT_UNDER:
        ver = "Under"
    else:
        ver = "Neutro"
    return {"n": len(tot), "mid": mid, "overs": overs, "unders": unders,
            "pct": pct, "veredicto": ver}


def curva_totales_combinada(ver_vis, ver_loc):
    """
    Resultado único de las dos curvas de totales:
      Neutro + Neutro = Neutro
      Neutro + Over   = Over     ·  Over  + Neutro = Over
      Neutro + Under  = Under    ·  Under + Neutro = Under
      Over  + Over    = Over     ·  Under + Under  = Under
    Over + Under no está en la tabla: es la contradicción que ya detecta el Guard
    Contra, y se muestra como "Conflicto" para no inventarle un lado.
    """
    lados = {ver_vis, ver_loc}
    if "Over" in lados and "Under" in lados:
        return "Conflicto"
    if "Over" in lados:
        return "Over"
    if "Under" in lados:
        return "Under"
    return "Neutro"


def guard_contra(run, curva_vis, curva_loc, fund=None):
    """
    ¿Las curvas de los dos equipos se contradicen entre sí?
    Se activa cuando RUN tiene lado (Over/Under), un equipo apunta a Over mientras
    el otro apunta a Under, Y el staff no respalda de forma extrema el lado que se
    quiere retirar:
      · para cancelar un Over  -> EFE efectiva <= 5.0 y WHIP efectivo <= 1.30
      · para cancelar un Under -> EFE efectiva >= 3.5 y WHIP efectivo >= 1.15
    Un equipo Neutro no contradice a nadie. Sin fundamentales no se puede evaluar
    el filtro de staff, así que el guard no se activa.
    """
    if not run or not (run.startswith("Over") or run.startswith("Under")):
        return False
    v, l = curva_vis["veredicto"], curva_loc["veredicto"]
    contradicen = ((v == "Over" and l == "Under") or (v == "Under" and l == "Over"))
    if not contradicen:
        return False
    if fund is None:
        return False
    if run.startswith("Over"):
        return (_le_opt(fund["efe_ef"], GUARD_CONTRA_EFE_O)
                and _le_opt(fund["whip_ef"], GUARD_CONTRA_WHIP_O))
    return (_ge_opt(fund["efe_ef"], GUARD_CONTRA_EFE_U)
            and _ge_opt(fund["whip_ef"], GUARD_CONTRA_WHIP_U))


def contador_triggers(run_prox):
    """
    Triggers aprobados sobre triggers posibles, agregados por lado, a lo largo de
    TODOS los casos de RUN (A..H). Cada caso aporta sus triggers al lado que le
    corresponde: los de "F (Over)" cuentan a Over, los de "F (Under)" a Under.
    Un caso que existe en las dos direcciones aporta a las dos, por separado.

    Se deriva de run_prox — la misma lista que alimenta el print de proximidades —
    para que el contador no pueda desincronizarse de las condiciones reales.

    UNA SOLA DIVERGENCIA, deliberada: las puertas OR repetidas entre casos del
    mismo lado se cuentan UNA VEZ aquí, mientras la fila del caso las sigue
    imprimiendo. Son dos preguntas distintas —la fila dice qué EXIGE el caso, el
    índice mide cuánta EVIDENCIA hay— y un mismo dato del partido no es evidencia
    nueva por aparecer en dos casos. Las repeticiones van marcadas con MARCA_DUP
    en el print para que la diferencia se vea. Ver el bucle de `vistos`.

    HOMOLOGACIÓN. El recuento crudo no es comparable entre lados: Over reparte 33
    triggers y Under 29, repartidos además de forma desigual entre casos (D aporta
    10 al Over y 8 al Under; B aporta 2). La vara común es que CADA LADO TIENE
    6 CASOS (Over: A E F G D H · Under: B C F G D H).

    El índice combina DOS medidas de esos 6 casos, a partes iguales:
      · media → cuánta evidencia hay repartida. Es lo que justifica el caso I:
        muchos casos a medias sin que ninguno complete es información real.
      · max   → cuánto le falta al caso MÁS cercano. Es lo que de verdad decide,
        porque RUN emite cuando UN caso se completa, no cuando el promedio sube.
    Usar solo la media castiga a los casos largos: un caso de 8 triggers rara vez
    pasa de 0.25, mientras uno de 3 llega a 0.67 con dos aciertos. Al mezclarla con
    el máximo, el lado con un caso realmente cerca deja de quedar enterrado bajo el
    promedio de sus casos largos.

    Devuelve dict por lado: {ok, tot, pct, casos, media, max, idx}
      pct   → aprobados/posibles crudo (trazabilidad)
      media → media del cumplimiento de sus casos
      max   → cumplimiento del caso más cercano
      idx   → índice homologado, (media + max) / 2
    """
    agg = {"Over": {"ok": 0, "tot": 0, "fr": []},
           "Under": {"ok": 0, "tot": 0, "fr": []}}
    # Puertas OR ya contadas, por (lado, etiqueta). Un check de vías alternativas
    # —etiqueta con " o "— que aparece en varios casos del mismo lado describe UN
    # solo dato del partido: _bc_efe vive en B y en C, y contarlo dos veces mete
    # evidencia repetida en el índice y desplaza el diferencial sin nada nuevo
    # detrás. La primera aparición cuenta; en las siguientes se retira del
    # numerador y del denominador a la vez. Los checks OBLIGATORIOS repetidos no
    # se tocan: cada caso los exige de verdad.
    # La marca visual NO forma parte de la identidad del check: se retira antes
    # de comparar, o la fila marcada de C dejaría de reconocerse como la de B.
    vistos = set()
    for nombre, checks in (run_prox or []):
        # El caso I se DERIVA de este índice; contarlo dentro sería circular.
        if nombre.startswith("I "):
            continue
        lado = "Over" if nombre.endswith("(Over)") else "Under" if nombre.endswith("(Under)") else None
        if lado is None or not checks:
            continue
        filtrados = []
        for etq, c in checks:
            if " o " in etq:
                clave = etq.replace(MARCA_DUP, "")
                if (lado, clave) in vistos:
                    continue
                vistos.add((lado, clave))
            filtrados.append((etq, c))
        # Un caso que se queda sin checks propios no aporta nada al índice.
        if not filtrados:
            continue
        checks = filtrados
        n_ok = sum(1 for _, c in checks if c)
        agg[lado]["ok"]  += n_ok
        agg[lado]["tot"] += len(checks)
        agg[lado]["fr"].append(n_ok / float(len(checks)))
    out = {}
    for lado, a in agg.items():
        media = sum(a["fr"]) / len(a["fr"]) if a["fr"] else 0.0
        mx    = max(a["fr"]) if a["fr"] else 0.0
        out[lado] = {
            "ok": a["ok"], "tot": a["tot"],
            "pct": 100.0 * a["ok"] / a["tot"] if a["tot"] else 0.0,
            "casos": len(a["fr"]),
            "media": 100.0 * media,
            "max": 100.0 * mx,
            "idx": 100.0 * (media + mx) / 2.0,
        }
    return out


def contador_equipo(checks):
    """
    Triggers aprobados de los casos de EQUIPO (A y B), agregados por LADO.

    El eje aquí no es Over/Under sino VISITANTE/LOCAL: mide cuánta evidencia
    respalda a cada equipo. Misma homologación que el índice de RUN —los dos lados
    tienen los mismos 2 casos, y se promedia el cumplimiento POR CASO— para que un
    caso de 7 triggers no pese más que uno de 6.

    Devuelve dict por lado: {casos, media, max, idx}
    """
    agg = {"visitante": [], "local": []}
    for caso in ("A", "B"):
        for lado in ("visitante", "local"):
            ch = (checks.get(caso) or {}).get(lado) or []
            if ch:
                agg[lado].append(sum(1 for c in ch if c["ok"]) / float(len(ch)))
    out = {}
    for lado, fr in agg.items():
        media = sum(fr) / len(fr) if fr else 0.0
        mx = max(fr) if fr else 0.0
        out[lado] = {"casos": len(fr), "media": 100.0 * media, "max": 100.0 * mx,
                     "idx": 100.0 * (media + mx) / 2.0}
    return out


def idx_equipo(checks):
    """Índice de equipo normalizado a 100. Devuelve (visitante, local)."""
    c = contador_equipo(checks)
    suma = c["visitante"]["idx"] + c["local"]["idx"]
    iv = int(round(100.0 * c["visitante"]["idx"] / suma)) if suma > 0 else 50
    return iv, 100 - iv


def idx_homologado(run_prox):
    """
    Índice homologado normalizado a 100 entre los dos lados. Devuelve (over, under),
    enteros que SIEMPRE suman 100. Sin ningún trigger aprobado devuelve (50, 50):
    indeterminado, no empate de evidencia.
    """
    ct = contador_triggers(run_prox)
    suma = ct["Over"]["idx"] + ct["Under"]["idx"]
    io = int(round(100.0 * ct["Over"]["idx"] / suma)) if suma > 0 else 50
    return io, 100 - io


def guard_whip(run, fund):
    """
    ¿La lectura de WHIP contradice el lado predicho por RUN?
    Se activa en TRES supuestos, y cualquiera cancela lo predicho:
      1. LOS DOS equipos leen el lado contrario a RUN.
      2. RUN Over y ALGÚN equipo lee Under con media <= GUARD_WHIP_LIMPIO.
      3. RUN Under y ALGÚN equipo lee Over con media >= GUARD_WHIP_SUCIO.
    Los supuestos 2 y 3 son la vía de un solo equipo: no basta con contradecir,
    hace falta un staff extremo — muy limpio contra un Over, muy sucio contra un
    Under. Un equipo contradiciendo con valores corrientes no cancela nada.
    """
    if not run or not (run.startswith("Over") or run.startswith("Under")):
        return False
    if fund is None:
        return False
    lado = "Over" if run.startswith("Over") else "Under"
    contra = "Under" if lado == "Over" else "Over"
    lecturas = ((fund["whip_lec_vis"], fund["whip_m_vis"]),
                (fund["whip_lec_loc"], fund["whip_m_loc"]))
    # 1) los dos en contra
    if all(lec == contra for lec, _ in lecturas):
        return True
    # 2 y 3) uno en contra, pero con staff extremo
    for lec, media in lecturas:
        if lec != contra or media is None:
            continue
        if lado == "Over" and media <= GUARD_WHIP_LIMPIO:
            return True
        if lado == "Under" and media >= GUARD_WHIP_SUCIO:
            return True
    return False


def bifurcacion_whip(run, fund, tilt_vis, tilt_loc):
    """
    Salida de equipo derivada del supuesto 2 del Guard Whip.

    Exige que el equipo sea el que disparó ese supuesto —lee Under contra un RUN
    Over, con WHIP medio <= GUARD_WHIP_LIMPIO— y que además llegue entero:
      TILT >= 2 · EFE efectiva <= 3.50 · OPS >= 0.70 · HR >= 75
    Devuelve (lado, checks) con lado None si no se cumple. NO altera el RUN: el
    guard sigue dejándolo en "Sin señal (Guard Whip)".
    """
    if fund is None or not run or not run.startswith("Over"):
        return None, None
    for lado, lec, media, tilt, efe_ef, ops, hr in (
            ("local", fund["whip_lec_loc"], fund["whip_m_loc"], tilt_loc,
             fund["efe_ef_loc"], fund["ops_loc"], fund["hr_loc_eq"]),
            ("visitante", fund["whip_lec_vis"], fund["whip_m_vis"], tilt_vis,
             fund["efe_ef_vis"], fund["ops_vis"], fund["hr_vis_eq"])):
        if lec != "Under" or media is None or media > BIF_WHIP_WHIP:
            continue
        checks = [
            _le("WHIP medio <= {:.2f}".format(BIF_WHIP_WHIP), media, BIF_WHIP_WHIP),
            _ge("Tilt >= {:.1f}".format(BIF_WHIP_TILT), tilt, BIF_WHIP_TILT),
            _le("EFE efectiva <= {:.2f}".format(BIF_WHIP_EFE),
                efe_ef if efe_ef is not None else 99.0, BIF_WHIP_EFE),
            _ge("OPS >= {:.2f}".format(BIF_WHIP_OPS), ops, BIF_WHIP_OPS),
            _ge("HR >= {}".format(BIF_WHIP_HR), hr, BIF_WHIP_HR),
        ]
        if all(c["ok"] for c in checks):
            return lado, checks
    return None, None


def guard_dswd(run, dsv_prom, pen_whip, dir_tot, dir_tot_var, u_dswd=None):
    """
    Cancela CUALQUIER Over cuando coinciden las tres condiciones:
      · σ media >= GUARD_DSWD_DS      (entorno de carreras errático)
      · WHIP de bullpen <= GUARD_DSWD_WHIP  (relevo que no concede tráfico)
      · el mercado de totales NO respalda el Over: dirección Under o Indefinida,
        o dirección Over pero con un movimiento <= GUARD_DSWD_VAR %.
    Solo actúa sobre el lado Over; un Under no se ve afectado.
    """
    if not run or not run.startswith("Over"):
        return False
    if pen_whip is None or dsv_prom is None:
        return False
    if dsv_prom < (GUARD_DSWD_DS if u_dswd is None else u_dswd) or pen_whip > GUARD_DSWD_WHIP:
        return False
    mercado_flojo = (dir_tot in ("Under", "Indefinida")
                     or (dir_tot == "Over" and dir_tot_var <= GUARD_DSWD_VAR))
    return mercado_flojo


def veredicto_totales(lean_t, run_dir):
    """Compara el sesgo fundamental de totales contra la señal RUN (Over/Under/Sin señal)."""
    if run_dir == "Sin señal":
        return "RUN sin señal; fundamentales → {}".format(lean_t)
    if lean_t == "Neutro":
        return "NEUTRO (RUN {}, fundamentales sin sesgo)".format(run_dir)
    return "CONFIRMA {}".format(run_dir) if lean_t == run_dir else "CONTRADICE (RUN {}, fundamentales {})".format(run_dir, lean_t)


def veredicto_equipo(lean_e, predicho):
    """Compara el sesgo fundamental de equipo con el equipo predicho por el modelo."""
    if predicho is None:
        return "modelo sin caso; fundamentales → {}".format(lean_e)
    if lean_e == "Neutro":
        return "NEUTRO (modelo {}, fundamentales sin sesgo)".format(predicho)
    return "CONFIRMA {}".format(predicho) if lean_e == predicho else "CONTRADICE (modelo {}, fundamentales {})".format(predicho, lean_e)


# ============================================================
# [3d] SMART CASH y VALOR DE MERCADO (VM)  — lógica portada de central.py
# ============================================================
def prob_implicita(cuota):
    """Probabilidad implícita (%) de una cuota decimal. Cuotas < 1.0 -> 0."""
    c = cuota if cuota else 0.0
    return (1.0 / c) * 100.0 if c >= 1.0 else 0.0


def smart_cash(all_cash, cuota_current):
    """Smart Cash = All Cash - Probabilidad implícita de la cuota current."""
    return round(all_cash - prob_implicita(cuota_current), 2)


# Pesos de VM (suman 1.0). f_fund es el "héroe": mayor peso.
W_COMP1, W_TILT, W_FUND = 0.30, 0.20, 0.50

# Filtro general: ventaja mínima de VM del equipo predicho sobre su rival.
UMB_VM_VENTAJA = 20.0
# Salida de equipo: exista el nivel que exista (ML, HA +1.5, HA +2.5, HA -1.5),
# la apuesta emitida es un total corto del propio equipo. La LÍNEA la fija su CF
# (carreras a favor por partido, ventana corta de 5): un equipo que promedia 5.5
# o más sostiene una línea un punto más alta.
UMB_CF_SALIDA = 5.5
SALIDA_EQUIPO_BAJA = "Over 3.5"   # CF < UMB_CF_SALIDA
SALIDA_EQUIPO_ALTA = "Over 4.5"   # CF >= UMB_CF_SALIDA


def salida_equipo_por_cf(cf):
    """Línea de la salida de equipo según su CF por partido."""
    return SALIDA_EQUIPO_ALTA if cf >= UMB_CF_SALIDA else SALIDA_EQUIPO_BAJA


def nivel_por_vm(vm):
    """Nivel asignado a un equipo NO predicho (o sin caso) según su VM:
       VM < 60 -> None (sin señal) ; 60-79 -> HA +1.5 ; >= 80 -> ML."""
    if vm is None or vm < 60:
        return None
    return "HA +1.5" if vm < 80 else "ML"


def valor_mercado(ac_equipo, ac_rival, tilt_equipo, f_fund=1.0):
    """
    VM (0-100) = promedio ponderado de tres componentes normalizados a 0-100,
    con f_fund (fundamentos) como el de MAYOR peso:
      comp1     = share all-cash * f_tilt * f_fund  (f_tilt = 1.25 si TILT>=0 ; 0.75 si <0)
      tilt_norm = 50 + TILT*3  (acotado 0-100)      -> forma del equipo
      fund_norm = f_fund mapeado: 0.75->0 ; 1.0->50 ; 1.25->100
      VM = W_COMP1*comp1 + W_TILT*tilt_norm + W_FUND*fund_norm
    El smart cash ya NO interviene en VM.
    """
    ac_tot = ac_equipo + ac_rival
    ac_n = (ac_equipo / ac_tot * 100.0) if ac_tot > 0 else 50.0
    f_tilt = 1.25 if tilt_equipo >= 0.0 else 0.75
    comp1 = max(0.0, min(100.0, ac_n * f_tilt * f_fund))
    tilt_norm = max(0.0, min(100.0, 50.0 + tilt_equipo * 3.0))
    fund_norm = max(0.0, min(100.0, (f_fund - 0.75) / 0.5 * 100.0))
    vm = W_COMP1 * comp1 + W_TILT * tilt_norm + W_FUND * fund_norm
    return round(max(0.0, min(100.0, vm)), 1)


# ============================================================
# [4] EVALUACIÓN DE CASOS
# ============================================================
def evaluar(mercado, totales, nombre_vis=None, nombre_loc=None):
    normaliza_cuotas(mercado)
    var_vis = variacion_pct(mercado["visitante_open"], mercado["visitante_current"])
    var_loc = variacion_pct(mercado["local_open"],     mercado["local_current"])
    dir_tot = direccion_totales(totales)
    # Fuerza del movimiento de totales (la misma cifra que sale en el print).
    _vt_o = variacion_pct(totales.get("open_over", 0), totales.get("curr_over", 0))
    _vt_u = variacion_pct(totales.get("open_under", 0), totales.get("curr_under", 0))
    dir_tot_var = round((abs(_vt_o) + abs(_vt_u)) / 2.0, 2)

    res_vis = mercado.get("resultados_visitante")
    res_loc = mercado.get("resultados_local")

    # TILT y carreras: VENTANA DE 5 PARTIDOS (últimos 5 de resultados_*)
    tilt_vis = calcular_tilt(mercado.get("racha_visitante"), suma_cf_cc(res_vis, 5), n=5)
    tilt_loc = calcular_tilt(mercado.get("racha_local"),     suma_cf_cc(res_loc, 5), n=5)

    prom_vis = promedios_carreras(res_vis, n=5)
    prom_loc = promedios_carreras(res_loc, n=5)
    # Conjunto: total de carreras esperado del partido (media de ambos entornos).
    # Dos dimensiones:
    #   CORTO  (5P)  — el de siempre; es el que alimenta líneas, casos y RUN.
    #   AMPLIO (10P) — misma cuenta sobre los 10 partidos. Solo informativo por
    #     ahora. Existe porque el corto y σ no comparten ventana: σ se calcula
    #     sobre 10, así que un equipo puede tener sus partidos explosivos fuera
    #     del corto y dentro de σ (Yankees: 14 y 15 en las posiciones 7 y 8).
    #     La brecha entre corto y amplio delata justo esos casos.
    prom_vis_amp = promedios_carreras(res_vis, n=10)
    prom_loc_amp = promedios_carreras(res_loc, n=10)
    prom_conjunto = round(_media_validos([prom_vis[2], prom_loc[2]]), 2)
    prom_conjunto_amp = round(_media_validos([prom_vis_amp[2], prom_loc_amp[2]]), 2)

    # Varianza / desviación: VENTANA DE 10 PARTIDOS (toda la lista de resultados)
    var_car_vis, dsv_car_vis = varianza_carreras(res_vis)
    var_car_loc, dsv_car_loc = varianza_carreras(res_loc)

    all_cash_vis = mercado["visitante_all_cash"]
    ratio_vis    = mercado["visitante_ratio"]
    all_cash_loc = mercado["local_all_cash"]
    ratio_loc    = mercado["local_ratio"]
    local_curr   = mercado["local_current"]
    vis_curr     = mercado["visitante_current"]

    # ---------- CASOS A y B — se evalúan para AMBOS lados (requisitos espejo) ----------
    # En cada lado, "equipo" es el que se evalúa y "rival" el contrario:
    #   A: all cash / cash ratio / var cuota / TILT son del EQUIPO;
    #      la cuota current > 1.60 es la del RIVAL (el equipo no puede ser
    #      un favorito pesado enfrente).
    #   B: all cash / cash ratio / var cuota != 0 / TILT son del EQUIPO;
    #      var cuota >= -6% y cuota current > 1.60 son del RIVAL.
    def _checks_lado(lado):
        if lado == "visitante":
            eq, ri = "visitante", "local"
            all_cash, ratio, var_eq = all_cash_vis, ratio_vis, var_vis
            var_ri, curr_ri = var_loc, local_curr
        else:
            eq, ri = "local", "visitante"
            all_cash, ratio, var_eq = all_cash_loc, ratio_loc, var_loc
            var_ri, curr_ri = var_vis, vis_curr

        # Var cuota O cash ratio fuerte. La cuota que no se ha alargado es una vía;
        # un ratio muy alto es la otra — dinero entrando con tanta fuerza que la
        # deriva de la cuota deja de ser el dato relevante. Basta con una.
        def _chk_var_o_ratio():
            ok = (var_eq <= 2.25) or (ratio >= 1.40)
            return {
                "nombre": "Var cuota {} <= 2.25% o cash ratio {} >= 1.40".format(eq, eq),
                "ok": ok,
                "gap": 0.0 if ok else min(var_eq - 2.25, (1.40 - ratio) * 10.0),
                "falta": "" if ok else
                         "Var cuota {} <= 2.25% o cash ratio {} >= 1.40 ({:+.2f}%, {:.2f})".format(
                             eq, eq, var_eq, ratio),
            }
        ca = [
            _ge("{} all cash >= 55".format(eq.capitalize()),  all_cash, 55),
            _ge("Cash ratio {} >= 1.20".format(eq),           ratio, 1.20),
            _chk_var_o_ratio(),
            _ge("Var cuota {} >= -5.00%".format(eq),          var_eq, -5.00, "%"),
            _gt("Cuota {} current > 1.60".format(ri),         curr_ri, 1.60),
            _ne("Var cuota {} != 0.00%".format(eq),           var_eq, 0.00, "%"),
        ]
        cb = [
            _rng("{} all cash 43–47".format(eq.capitalize()), all_cash, 43, 47),
            _rng("Cash ratio {} 0.75–0.90".format(eq),        ratio, 0.75, 0.90),
            _ge("Var cuota {} >= -6.00%".format(ri),          var_ri, -6.00, "%"),
            _gt("Cuota {} current > 1.60".format(ri),         curr_ri, 1.60),
            _ne("Var cuota {} != 0.00%".format(eq),           var_eq, 0.00, "%"),
        ]
        return ca, cb

    checks_a_vis, checks_b_vis = _checks_lado("visitante")
    checks_a_loc, checks_b_loc = _checks_lado("local")
    caso_a_vis = all(c["ok"] for c in checks_a_vis)
    caso_b_vis = all(c["ok"] for c in checks_b_vis)
    caso_a_loc = all(c["ok"] for c in checks_a_loc)
    caso_b_loc = all(c["ok"] for c in checks_b_loc)
    caso_a = caso_a_vis or caso_a_loc
    caso_b = caso_b_vis or caso_b_loc

    # (Caso C eliminado: ya no interviene ni en equipo ni en totales.)

    # Equipo predicho según el caso disparado.
    # A y B no pueden dispararse a la vez sobre el mismo lado ni el mismo caso
    # sobre ambos lados (los all cash suman ~100): el único cruce posible es
    # A de un lado con B del otro, y ahí manda A por ser el disparo fuerte
    # (dominio de cash: >= 55% y ratio >= 1.20).
    # (Caso C ya NO predice equipo; sigue existiendo solo para totales.)
    if caso_a_vis:
        predicho = "visitante"
    elif caso_a_loc:
        predicho = "local"
    elif caso_b_vis:
        predicho = "visitante"
    elif caso_b_loc:
        predicho = "local"
    else:
        predicho = None

    # Capa de confirmación fundamental (si hay alineaciones + abridores)
    fund = analizar_fundamentales(mercado.get("fundamentales"))
    # IOF. Se calcula aquí y no dentro de analizar_fundamentales porque necesita
    # las carreras a favor, que viven en los resultados y no en "fundamentales".
    # Se guarda en fund para que render lo lea junto al IAB. Igual que el IAB:
    # se publica para seguimiento, NINGÚN trigger lo consume todavía.
    if fund is not None:
        _ofp = _pry_ofensiva(mercado.get("proyeccion"))
        # Con desglose por bateador, K/BB y R-por-corredor salen de la propia
        # alineacion y NO del bloque "proyeccion" agregado. Es la misma senal
        # medida un nivel mas abajo: usar los dos seria contarla dos veces.
        _py = bool(fund.get("proy_of"))
        _kbb_v = fund.get("kbb_of_vis") if _py else _ofp["kbb_vis"]
        _kbb_l = fund.get("kbb_of_loc") if _py else _ofp["kbb_loc"]
        _rc_v  = fund.get("rcorr_of_vis") if _py else _ofp["rcorr_vis"]
        _rc_l  = fund.get("rcorr_of_loc") if _py else _ofp["rcorr_loc"]
        fund["iof_vis"] = indice_ofensiva(
            fund["ops_vis"], fund["hr_vis"], fund["br_vis"],
            _kbb_v, _rc_v, fund["n_bat_vis"], _py)
        fund["iof_loc"] = indice_ofensiva(
            fund["ops_loc"], fund["hr_loc"], fund["br_loc"],
            _kbb_l, _rc_l, fund["n_bat_loc"], _py)
        # CAB. Va justo detras de los IOF porque enfrenta a cada abridor con la
        # ofensiva RIVAL y necesita los dos ya calculados. Igual que el IAB, el
        # IPEN y el IOF cuando entraron: se publica, no lo consume ningun trigger.
        cab_partido(fund)
        # VA por lado — la puerta de confianza de la TPM. Se calcula aqui porque
        # es donde ya se lee el bloque de lanzadores; varianza_abridores() se
        # invoca de nuevo mas abajo para el renglon de [6] y devuelve lo mismo.
        _vsa_f = varianza_abridores((mercado.get("fundamentales") or {}).get("lanzadores"))
        fund["va_vis"], fund["va_loc"] = _vsa_f["dsv_vis"], _vsa_f["dsv_loc"]
        # TPM. Ultima de la cadena: necesita el CAB, los bullpen, las alineaciones
        # y la VA, es decir todo lo anterior. Publica direccion y nada mas.
        fund["tpm"] = tendencia_primera_mitad(fund, totales.get("linea"))
    if fund is not None:
        fund["veredicto_e"] = veredicto_equipo(fund["lean_e"], predicho)

    # Smart Cash y Valor de Mercado (VM) por equipo.
    # Factor fundamental f_fund (análogo al IIR de central): premia al equipo que
    # los fundamentales favorecen (1.25) y castiga al rival (0.75); 1.0 si neutro/ausente.
    sc_vis = smart_cash(mercado["visitante_all_cash"], mercado["visitante_current"])
    sc_loc = smart_cash(mercado["local_all_cash"],     mercado["local_current"])
    lean_e = fund["lean_e"] if fund is not None else None
    if lean_e == "visitante":
        ff_vis, ff_loc = 1.25, 0.75
    elif lean_e == "local":
        ff_vis, ff_loc = 0.75, 1.25
    else:
        ff_vis, ff_loc = 1.0, 1.0
    vm_vis = valor_mercado(mercado["visitante_all_cash"], mercado["local_all_cash"],
                           tilt_vis, ff_vis)
    vm_loc = valor_mercado(mercado["local_all_cash"], mercado["visitante_all_cash"],
                           tilt_loc, ff_loc)

    # Nivel de salida del equipo según la confirmación fundamental:
    #   CONFIRMA equipo   -> sube de nivel (ML)
    #   NEUTRO            -> mantiene el nivel base (HA +1.5)
    #   CONTRADICE        -> baja de nivel (HA +2.5)
    #   Sin capa fundamental -> nivel base (HA +1.5)
    nivel_salida = "HA +1.5"
    if fund is not None and predicho is not None:
        if fund["lean_e"] == predicho:
            nivel_salida = "ML"
        elif fund["lean_e"] != "Neutro":
            nivel_salida = "HA +2.5"

    # Factor VM del equipo predicho — se aplica DESPUÉS del ajuste por sesgo:
    #   VM < 70        -> conserva el nivel
    #   70 <= VM < 85  -> sube un nivel (tope ML)
    #   VM >= 85       -> sube un nivel (tope HA -1.5)
    # El VM YA NO CANCELA. La salida de equipo dejó de implicar el triunfo o el
    # hándicap del equipo: es un total corto (SALIDA_EQUIPO), y para un número de
    # carreras el Valor de Mercado del equipo no es motivo para anular la señal.
    # Se conserva como MODULADOR del nivel y se sigue mostrando en conclusiones.
    vm_pred = vm_vis if predicho == "visitante" else vm_loc if predicho == "local" else None
    if vm_pred is not None:
        if vm_pred < 70:
            pass
        elif vm_pred < 85:
            nivel_salida = {"HA +2.5": "HA +1.5", "HA +1.5": "ML",
                            "ML": "ML", "HA -1.5": "HA -1.5"}[nivel_salida]
        else:
            nivel_salida = {"HA +2.5": "HA +1.5", "HA +1.5": "ML",
                            "ML": "HA -1.5", "HA -1.5": "HA -1.5"}[nivel_salida]

    # El FILTRO GENERAL de ventaja de VM (el predicho debía aventajar al rival por
    # >= UMB_VM_VENTAJA puntos, o se cancelaba) queda retirado por el mismo motivo:
    # medía quién es mejor equipo, y la salida ya no apuesta a un equipo.
    # (UMB_TILT_DIF_A/_B y UMB_VM_VENTAJA quedan sin uso tras retirar el trigger
    # de TILT de A/B y la línea de Rival por VM; se conservan como referencia.)

    # Nivel por VM para cada equipo (regla del equipo NO predicho):
    #   VM < 60 -> sin señal ; 60-79 -> HA +1.5 ; >= 80 -> ML
    nivel_vm_vis = nivel_por_vm(vm_vis)
    nivel_vm_loc = nivel_por_vm(vm_loc)
    # Rival = equipo no predicho cuando SÍ hay caso
    vm_no_pred = vm_loc if predicho == "visitante" else vm_vis if predicho == "local" else None
    nivel_no_pred = nivel_vm_loc if predicho == "visitante" else nivel_vm_vis if predicho == "local" else None

    # (RIVAL POR VM retirado: la línea de Rival ya no existe. El VM sigue vivo
    # como modulador del nivel de la salida de equipo y como dato de [2].)

    # Salida unificada de equipo y rival. Estructura canónica que consumen tanto
    # el render como cualquier función que necesite "el equipo predicho" o "el no
    # predicho": lado + texto de apuesta + nivel interno + VM.
    # La línea de cada salida sale del CF del propio equipo que la emite (ventana
    # corta de 5, la misma que usa el caso D para cf_pred_d).
    def _cf_lado(lado):
        return prom_vis[0] if lado == "visitante" else prom_loc[0]

    salida_equipo = None
    if (caso_a or caso_b) and predicho is not None:
        salida_equipo = {"lado": predicho,
                         "texto": salida_equipo_por_cf(_cf_lado(predicho)),
                         "nivel": nivel_salida, "vm": vm_pred,
                         "cf": _cf_lado(predicho),
                         # Caso de origen. Existe para que esta salida entre en
                         # la acumulación de etiquetas del render igual que las
                         # de C-I: emite los mismos textos ("Over 3.5" / "Over
                         # 4.5") y puede coincidir con ellas sobre el mismo lado.
                         "caso": "A" if (caso_a_vis if predicho == "visitante"
                                         else caso_a_loc) else "B"}

    # ---------- EJE FAVORITO / UNDERDOG ----------
    # A diferencia de A y B —que son espejo local/visitante— los casos C y D de
    # equipo no miran el rol de campo: miran el rol de MERCADO.
    #   favorito  = lado con la cuota CURRENT (línea de dinero) MENOR
    #   underdog  = lado con la cuota CURRENT MAYOR
    # El eje se decide SOLO con la línea de dinero: es la que dice a quién ve el
    # mercado como favorito del partido. El spread tiene su cuota casi clavada en
    # 1.96 a los dos lados —el hándicap la nivela a propósito— y decidir el rol
    # con ella convertía diferencias de dos milésimas en el eje del caso.
    # Empate de cuotas: no hay eje que leer, así que C y D quedan desactivados.
    ml_curr_vis = mercado.get("visitante_current")
    ml_curr_loc = mercado.get("local_current")

    def _var_pct(op, cu):
        return 0.0 if not op or not cu else (cu - op) / op * 100.0

    if ml_curr_vis is None or ml_curr_loc is None:
        lado_fav = lado_dog = None
    elif ml_curr_vis < ml_curr_loc:
        lado_fav, lado_dog = "visitante", "local"
    elif ml_curr_loc < ml_curr_vis:
        lado_fav, lado_dog = "local", "visitante"
    else:
        lado_fav = lado_dog = None

    checks_c_eq = checks_d_eq = None
    caso_c_eq = caso_d_eq = False
    var_ml_fav = var_ml_dog = None
    sp_cash_fav   = mercado.get("{}_spread_cash".format(lado_fav))
    sp_cash_dog   = mercado.get("{}_spread_cash".format(lado_dog))
    sp_public_fav = mercado.get("{}_spread_public".format(lado_fav))
    sp_public_dog = mercado.get("{}_spread_public".format(lado_dog))
    # Los triggers siguen siendo del SPREAD: identificado el rol por la línea de
    # dinero, cash, público y variación de cuota salen de la imagen de spread.
    sp_curr_fav = mercado.get("{}_spread_current".format(lado_fav))
    sp_curr_dog = mercado.get("{}_spread_current".format(lado_dog))
    if lado_fav is not None and None not in (sp_cash_fav, sp_cash_dog,
                                             sp_public_fav, sp_public_dog,
                                             sp_curr_fav, sp_curr_dog):
        # La variación que miran C y D es la de la cuota ML de su equipo, NUNCA
        # la del spread: la del hándicap se mueve por el precio del propio
        # hándicap y no dice hacia dónde va el partido.
        var_ml_fav = var_vis if lado_fav == "visitante" else var_loc
        var_ml_dog = var_vis if lado_dog == "visitante" else var_loc
        # C — el favorito acapara el dinero del spread sin acompañamiento del
        # público y su cuota se acorta: dinero fuerte contra el sentimiento.
        checks_c_eq = [
            _ge("Spread cash favorito >= 50",        sp_cash_fav, 50),
            _le("Spread public favorito <= 35",      sp_public_fav, 35),
            _le("Var cuota favorito <= -0.75%", var_ml_fav, -0.75, "%"),
        ]
        # D — el dinero se va al underdog mientras el público NO lo acompaña y su
        # cuota spread se alarga: valor del lado largo. Igual que en C, el público
        # que se mide es el del propio equipo que emite la salida.
        checks_d_eq = [
            _ge("Spread cash underdog >= 45",        sp_cash_dog, 45),
            _le("Spread public underdog <= 35",      sp_public_dog, 35),
            _ge("Var cuota underdog >= +0.50%", var_ml_dog, 0.50, "%"),
            # Techo: una cuota que se alarga más de un 5% no es dinero entrando
            # al otro lado, es el mercado corrigiendo al underdog. El caso quiere
            # una deriva contenida, no un desplome.
            _le("Var cuota underdog <= 4.00%", var_ml_dog, 4.00, "%"),
        ]
        caso_c_eq = all(c["ok"] for c in checks_c_eq)
        caso_d_eq = all(c["ok"] for c in checks_d_eq)

    # Curvas de totales de cada equipo contra el punto medio COMÚN (conjunto
    # amplio, 10P). Se calculan ANTES del bloque RUN porque el caso K las
    # consume; los guards las siguen usando después, sin recalcularlas.
    curva_vis = curva_contra(res_vis, prom_conjunto_amp, n=10)
    curva_loc = curva_contra(res_loc, prom_conjunto_amp, n=10)
    curva_tot = curva_totales_combinada(curva_vis["veredicto"], curva_loc["veredicto"])

    # ---------- CASO E — deserción fanática con dinero detrás ----------
    # Se apuesta al equipo ABANDONADO por el público, no al receptor: si el
    # público se va y el dinero se queda, el que sabe es el dinero. Las dos ramas
    # son ahora espejo: cada una exige que el cash de ML esté con el RIVAL del
    # equipo que emite —el dinero de ML tampoco lo acompaña, y aun así su propio
    # mercado de spread y su cuota lo sostienen—. Cambian además el margen de
    # spread exigido y el tramo de cuota en que cada rol puede emitir.
    nombre_vis = nombre_vis or mercado.get("equipo_visitante")
    nombre_loc = nombre_loc or mercado.get("equipo_local")
    desercion = desercion_publico(mercado, nombre_vis, nombre_loc, tilt_vis, tilt_loc)
    checks_e_eq = None
    caso_e_eq = False
    lado_e = None
    if desercion is not None and lado_fav is not None and desercion["abandonado"]:
        _aba = desercion["abandonado"]
        _cash = {"visitante": all_cash_vis, "local": all_cash_loc}
        _var = {"visitante": var_vis, "local": var_loc}
        _sp_cash = {ld: mercado.get("{}_spread_cash".format(ld)) for ld in ("visitante", "local")}
        _sp_pub = {ld: mercado.get("{}_spread_public".format(ld)) for ld in ("visitante", "local")}
        _pub = {ld: mercado.get("{}_all_public".format(ld)) for ld in ("visitante", "local")}
        _cuota = {"visitante": mercado.get("visitante_current"),
                  "local": mercado.get("local_current")}
        if None not in (_sp_cash[_aba], _sp_pub[_aba], _pub["visitante"], _pub["local"]):
            _gap = _sp_cash[_aba] - _sp_pub[_aba]
            _es_dog = (_aba == lado_dog)
            _rol = "underdog" if _es_dog else "favorito"
            _gap_umb = UMB_E_SPREAD_GAP if _es_dog else UMB_E_SPREAD_GAP_FAV
            checks_e_eq = [
                _ge("Desercion {} >= {:.0f}%".format(_rol, UMB_E_DESERCION),
                    desercion["desercion"], UMB_E_DESERCION, "%"),
                # Cash de ML: solo lo mira la rama FAVORITO, y le exige que el
                # dinero esté con el rival —el favorito emite pese a no tenerlo—.
                # La rama underdog no lo mira: un underdog abandonado por el
                # público se sostiene con su cash de spread y con su cuota, y
                # exigirle además el dinero de ML dejaba fuera el perfil que el
                # caso persigue.
                ({"nombre": "", "ok": True, "gap": 0.0, "falta": ""}
                 if _es_dog else
                 _lt("Cash ML favorito < cash ML underdog", _cash[lado_fav], _cash[lado_dog])),
                _ge("Cash spread {} - public spread >= {:.0f}".format(_rol, _gap_umb),
                    _gap, _gap_umb),
                # La cuota del underdog no puede estar desplomándose (el mercado no
                # lo está corrigiendo); la del favorito sí tiene que acortarse.
                (_gt("Var cuota underdog > {:.2f}%".format(UMB_E_VAR), _var[_aba], UMB_E_VAR, "%")
                 if _es_dog else
                 _le("Var cuota favorito < {:.2f}%".format(UMB_E_VAR), _var[_aba], UMB_E_VAR, "%")),
                # Techo solo en la rama underdog: por encima de esto la cuota no
                # se está sosteniendo, el mercado lo está corrigiendo.
                (_le("Var cuota underdog <= {:.2f}%".format(UMB_E_VAR_DOG_TOPE),
                     _var[_aba], UMB_E_VAR_DOG_TOPE, "%")
                 if _es_dog else
                 {"nombre": "", "ok": True, "gap": 0.0, "falta": ""}),
                # Tramo de cuota: cada rol solo emite desde un precio propio.
                (_ge("Cuota underdog >= {:.2f}".format(UMB_E_CUOTA_DOG),
                     _cuota[lado_dog], UMB_E_CUOTA_DOG)
                 if _es_dog else
                 _le("Cuota favorito <= {:.2f}".format(UMB_E_CUOTA_FAV),
                     _cuota[lado_fav], UMB_E_CUOTA_FAV)),
                # ALL public: en las DOS ramas, el equipo que emite es el que
                # tiene menos público. Coherente con el caso: es el abandonado,
                # así que la deserción tiene que verse también en el ALL public.
                (_lt("ALL public underdog < ALL public favorito",
                     _pub[lado_dog], _pub[lado_fav])
                 if _es_dog else
                 _lt("ALL public favorito < ALL public underdog",
                     _pub[lado_fav], _pub[lado_dog])),
            ]
            checks_e_eq = [c for c in checks_e_eq if c["nombre"]]
            caso_e_eq = all(c["ok"] for c in checks_e_eq)
            if caso_e_eq:
                lado_e = _aba

    # ---------- CASO F — el favorito lo recibe todo ----------
    checks_f_eq = None
    caso_f_eq = False
    if desercion is not None and lado_fav is not None and desercion["receptor"] == lado_fav:
        _mlpub_fav = mercado.get("{}_all_public".format(lado_fav))
        _sppub_fav = mercado.get("{}_spread_public".format(lado_fav))
        _spc_fav = mercado.get("{}_spread_cash".format(lado_fav))
        _spc_dog = mercado.get("{}_spread_cash".format(lado_dog))
        _cash = {"visitante": all_cash_vis, "local": all_cash_loc}
        _var = {"visitante": var_vis, "local": var_loc}
        if None not in (_mlpub_fav, _sppub_fav, _spc_fav, _spc_dog):
            checks_f_eq = [
                _ge("Desercion recibida por favorito >= {:.0f}%".format(UMB_F_DESERCION),
                    desercion["desercion"], UMB_F_DESERCION, "%"),
                _ge("ML public favorito >= {:.0f}".format(UMB_F_PUBLIC), _mlpub_fav, UMB_F_PUBLIC),
                _ge("Spread public favorito >= {:.0f}%".format(UMB_F_SPR_PUBLIC),
                    _sppub_fav, UMB_F_SPR_PUBLIC),
                _gt("Cash ML favorito > cash ML underdog", _cash[lado_fav], _cash[lado_dog]),
                _ge("Cash spread favorito >= {:.0f}".format(UMB_F_SPR_CASH),
                    _spc_fav, UMB_F_SPR_CASH),
                _le("Var cuota ML favorito < {:.2f}%".format(UMB_F_VAR),
                    _var[lado_fav], UMB_F_VAR, "%"),
            ]
            caso_f_eq = all(c["ok"] for c in checks_f_eq)

    # ---------- CASO G — desequilibrio puro de fundamentales ----------
    checks_g_eq = None
    caso_g_eq = False
    lado_g = None
    if fund is not None:
        def _checks_g(lado):
            ri = "local" if lado == "visitante" else "visitante"
            _t = {"visitante": tilt_vis, "local": tilt_loc}
            _efe = {"visitante": fund["efe_ef_vis"], "local": fund["efe_ef_loc"]}
            _whip = {"visitante": fund["whip_ef_vis"], "local": fund["whip_ef_loc"]}
            _ops = {"visitante": fund["ops_vis"], "local": fund["ops_loc"]}
            _hr = {"visitante": fund["hr_vis_eq"], "local": fund["hr_loc_eq"]}
            _AUS_ALTO, _AUS_BAJO = 99.0, 0.0   # dato ausente = no cumple

            def _chk_osc(ld):
                """La curva del abridor no puede desmentir su propia EFE: sin ese
                ancla, el trigger de EFE efectiva del equipo no vale nada."""
                _o = fund["osc_vis"] if ld == "visitante" else fund["osc_loc"]
                niv = _o["nivel"] if _o else None
                ok = niv in ("Baja", "Neutra")
                return {"nombre": "Oscilacion EFE equipo Baja o Neutra",
                        "ok": ok, "gap": 0.0 if ok else 1.0,
                        "falta": "" if ok else "es {}".format(niv or "N/A")}

            return [
                _ge("Tilt equipo >= {:.1f}".format(UMB_G_TILT), _t[lado], UMB_G_TILT),
                _le("EFE efectiva equipo <= {:.2f}".format(UMB_G_EFE),
                    _efe[lado] if _efe[lado] is not None else _AUS_ALTO, UMB_G_EFE),
                _ge("OPS equipo >= {:.2f}".format(UMB_G_OPS), _ops[lado], UMB_G_OPS),
                _ge("HR equipo >= {}".format(UMB_G_HR), _hr[lado], UMB_G_HR),
                _chk_osc(lado),
                _ge("EFE efectiva rival >= {:.2f}".format(UMB_G_EFE_RIVAL),
                    _efe[ri] if _efe[ri] is not None else _AUS_BAJO, UMB_G_EFE_RIVAL),
                _ge("WHIP efectivo rival >= {:.2f}".format(UMB_G_WHIP_RIVAL),
                    _whip[ri] if _whip[ri] is not None else _AUS_BAJO, UMB_G_WHIP_RIVAL),
                _le("OPS rival <= {:.2f}".format(UMB_G_OPS_RIVAL), _ops[ri], UMB_G_OPS_RIVAL),
                _lt("Tilt rival < 0.00", _t[ri], 0.0),
            ]
        _g = {ld: _checks_g(ld) for ld in ("local", "visitante")}
        for ld in ("local", "visitante"):
            if all(c["ok"] for c in _g[ld]):
                caso_g_eq, lado_g, checks_g_eq = True, ld, _g[ld]
                break
        if not caso_g_eq:
            # Para proximidades: el lado que menos triggers falla.
            lado_g = min(("local", "visitante"),
                         key=lambda ld: sum(1 for c in _g[ld] if not c["ok"]))
            checks_g_eq = _g[lado_g]

    # ============================================================
    # BLOQUE RUN — TODOS los casos, de la A a la K
    # ============================================================
    # RUN es un bloque autocontenido: aquí se derivan sus propios insumos y aquí
    # se deciden sus nueve casos. Nada de esto se calcula fuera ni lo consume
    # otro bloque.
    #   A / B / C / D  — derivan de mercado, VM y dirección de totales.
    #   E / F / G / H / I — independientes, sobre fundamentales y entorno.
    # Usa la línea .5 más cercana a CONJUNTO (sin sumar/restar σ).
    # Todo umbral de EFE de RUN se evalúa sobre la EFE EFECTIVA (staff completo
    # ponderado por entradas previstas), que ya integra el bullpen. Los chequeos
    # por equipo (efe_v / efe_l) usan la efectiva de ESE equipo. Umbrales Over
    # recalibrados a la escala de la efectiva; Under sin cambio (ver RUN_EFE_*).
    #   OVER  (caso [A] y E) requiere:
    #       EFE ef >= 4.20  OR  (ambos equipos con EFE ef >= 3.90)
    #       [A] exige además HR prom >= 90 (poder real detrás del flujo de dinero)
    #   UNDER (casos [B], [C] y [D]-under) requiere: EFE ef <= 3.50
    #   E (independiente): over_efe y OPS medio global >= 0.75 y Dinámica Pro-hit -> Over
    #   F (independiente):
    #     Over  -> EFE ef >= 3.90 y HR prom >= 100 y dir Over/Indefinida
    #     Under -> EFE ef <= 3.50 y (HR prom <= 70 o OPS global <= 0.71) y dir Under
    #   H (independiente) — dos lados especulares sobre mercado + entorno:
    #     Under -> TILT ambos >= 3.50 y VM ambos >= 50 y CONJUNTO <= 8.5 y
    #              Cara a cara Anti-Hit y EFE efectiva prom < 4.0 y HR prom < 90
    #     Over  -> TILT ambos <= -3.50 y VM ambos < 50 y CONJUNTO > 8.5 y
    #              Cara a cara Pro-hit/Neutro y EFE efectiva prom > 4.5 y HR prom > 90
    # ---------- insumos propios de RUN ----------
    # Desviación estándar promedio de carreras: mide lo errático del entorno.
    dsv_prom = round((dsv_car_loc + dsv_car_vis) / 2.0, 2)
    # SIGMA EN USO — ver el bloque SIGMA_FUENTE. La de abridores sustituye a la
    # de equipos en TODOS los consumidores; la de equipos queda calculada porque
    # se sigue publicando en [6] y [7] como contraste, y porque es el respaldo
    # cuando la ficha no trae marcadores en ultimas9.
    _vsa = varianza_abridores((mercado.get("fundamentales") or {}).get("lanzadores"))
    _sa_prom, _sa_vis, _sa_loc = _vsa["dsv_prom"], _vsa["dsv_vis"], _vsa["dsv_loc"]
    _usa_a = (SIGMA_FUENTE == "A" and _sa_prom is not None)
    sigma_uso = _sa_prom if _usa_a else dsv_prom
    sigma_vis = _sa_vis if _usa_a else dsv_car_vis
    sigma_loc = _sa_loc if _usa_a else dsv_car_loc
    sigma_src = "A" if _usa_a else "P"
    # Umbrales del consumidor, en el juego que corresponda a la sigma en uso.
    U = ({"alin": SA_ALIN_FILTRO, "gds": SA_GUARD_DS, "gds_alt": SA_GUARD_DS_ALT,
          "gdswd": SA_GUARD_DSWD, "run_k": SA_RUN_K, "run_ko": SA_RUN_KO,
          "cpa_dir": SA_CPA_DIR_MIN, "cpa_under": SA_CPA_UNDER_MAX} if _usa_a else
         {"alin": ALIN_FILTRO_SD, "gds": GUARD_DS_UMBRAL, "gds_alt": GUARD_DS_UMBRAL_ALT,
          "gdswd": GUARD_DSWD_DS, "run_k": RUN_K_DSV, "run_ko": RUN_KO_DSV,
          "cpa_dir": CPA_DIR_SIGMA_MIN, "cpa_under": CPA_UNDER_SIGMA_MAX})
    # Líneas de banda (Mínimo / Máximo): CONJUNTO CORTO ∓ el promedio de las σ.
    linea_over  = linea_totales(prom_conjunto, sigma_loc, sigma_vis, -1)  # resta σ
    linea_under = linea_totales(prom_conjunto, sigma_loc, sigma_vis, +1)  # suma σ

    # ---------- casos A / B / C / D ----------
    over_trig, under_trig = senal_totales(mercado, totales, var_vis)

    # C: dirección de totales Under o Indefinida · dirección WHIP Under ·
    #    curva de totales Under. Los filtros de VM y de equipo predicho salen:
    #    describían al MERCADO DE EQUIPO, no al entorno de carreras, y bloqueaban
    #    el caso justo en los partidos donde un lado tiene valor de mercado alto.
    caso_c_tot = (dir_tot in ("Under", "Indefinida")
                  and (fund["dir_whip"] == "Under" if fund else False)
                  and curva_tot == "Under")

    # Origen de cada lado:
    #   [A] Over  por trigger de mercado over
    #   [B] Under por trigger de mercado under
    #   [C] Under por caso C
    over_src  = "A" if over_trig else None
    under_src = "B" if under_trig else "C" if caso_c_tot else None

    # ---------- casos E / F / G / H / I y cadena de decisión ----------
    run = "Sin señal"
    casos_run = []
    run_prox = None
    doble_tilt = False
    cc_sum = cc_gap = None
    linea_conj = None
    idx_over, idx_under = 50, 50
    if fund is not None:
        # Fuente de EFE para TODOS los casos de RUN: la EFE EFECTIVA (staff completo
        # ponderado por entradas), no la del abridor. Los umbrales no cambian.
        # `or None`: si no hay efectiva Y la del abridor es 0.00 (dato ausente), el
        # valor es DESCONOCIDO, no cero. Todo lo que compare contra estos usa
        # _ge_opt/_le_opt, que resuelven la ausencia como "no cumple".
        efe_prom = fund["efe_ef"] if fund["efe_ef"] is not None else (fund["efe_prom"] or None)
        efe_v = fund["efe_ef_vis"] if fund["efe_ef_vis"] is not None else (fund["efe_vis"] or None)
        efe_l = fund["efe_ef_loc"] if fund["efe_ef_loc"] is not None else (fund["efe_loc"] or None)
        hr_prom = fund["hr_prom"]
        # Sin tolerancia cruzada con el bullpen: la efectiva YA lo lleva dentro,
        # cruzarla otra vez contra pen_era_prom contaba el mismo dato dos veces.
        # Rama "algún equipo >= 5" eliminada: inalcanzable sobre efectiva.
        over_efe  = (_ge_opt(efe_prom, RUN_EFE_OVER_ALTO)
                     or (_ge_opt(efe_v, RUN_EFE_OVER_MEDIO)
                         and _ge_opt(efe_l, RUN_EFE_OVER_MEDIO)))
        under_efe = _le_opt(efe_prom, RUN_EFE_UNDER)
        # Vía de EFE propia del caso A, con la alternativa por WHIP efectiva.
        _a_efe = (_ge_opt(efe_prom, RUN_A_EFE_ALTO)
                  or (_ge_opt(efe_v, RUN_A_EFE_EQ) and _ge_opt(efe_l, RUN_A_EFE_EQ))
                  or _ge_opt(fund["whip_ef"], RUN_A_WHIP))
        _a_pod = (hr_prom >= 90 or fund["ops_glob"] >= 0.75)
        # B y C: EFE baja O WHIP efectiva baja.
        _qs_alto = (_ge_opt(fund.get("qs_pct_vis"), UMB_QS_SUPRIME)
                    or _ge_opt(fund.get("qs_pct_loc"), UMB_QS_SUPRIME))
        _bc_efe = (under_efe or _le_opt(fund["whip_ef"], RUN_BC_WHIP) or _qs_alto)
        caso_e = (over_efe and fund["ops_glob"] >= 0.75 and fund["lean_t"] == "Over"
                  and hr_prom >= 80)
        _ops_g = fund["ops_glob"]
        caso_f_over  = (_ge_opt(efe_prom, RUN_EFE_OVER_MEDIO)
                        and hr_prom >= RUN_F_HR_OVER
                        and dir_tot in ("Over", "Indefinida")
                        and _ge_opt(fund["whip_ef"], RUN_F_WHIP_OVER)
                        and fund["br_prom"] >= RUN_F_BR_OVER
                        and fund["dir_whip"] == "Over")
        caso_f_under = (_le_opt(efe_prom, RUN_EFE_UNDER) and (hr_prom <= 70 or _ops_g <= 0.71)
                        and dir_tot == "Under")
        # OPS del FAVORITO (menor cuota ML current). Vía alternativa al OPS global:
        # un global mediocre puede esconder a un equipo que sí batea, y si ese
        # equipo es al que el mercado ve ganando, el entorno alto se sostiene.
        _ops_fav = (fund["ops_vis"] if lado_fav == "visitante"
                    else fund["ops_loc"] if lado_fav == "local" else None)
        _g_ops = (_ops_g >= 0.75) or (_ops_fav is not None and _ops_fav >= 0.75)
        caso_g_over  = (_ge_opt(efe_prom, RUN_EFE_OVER_BAJO)
                        and (_ge_opt(efe_v, RUN_EFE_OVER_MEDIO)
                             or _ge_opt(efe_l, RUN_EFE_OVER_MEDIO))
                        and (hr_prom >= 100 or _ops_g >= 0.80) and _g_ops)
        caso_g_under = (_le_opt(efe_prom, RUN_EFE_UNDER)
                        and (_le_opt(efe_v, RUN_EFE_UNDER_EQ)
                             or _le_opt(efe_l, RUN_EFE_UNDER_EQ))
                        and hr_prom <= 70 and _ops_g <= 0.70)
        # D (Over): entorno de anotación alto por TODAS las vías a la vez —
        # ofensiva (HR, OPS, CF del equipo predicho), pitcheo (EFE efectiva, WHIP
        # del bullpen), histórico (conjunto corto) y señal de equipo. El filtro de
        # TILT es un XOR: EXACTAMENTE UNO de los dos por encima de 3.50. Un equipo
        # en forma contra otro que no lo está es desequilibrio; los dos en forma
        # (lado Under de I) es supresión de carreras, y ninguno en forma no
        # sostiene un entorno alto.
        # El equipo predicho sale de la línea Equipo si hay caso A/B no cancelado.
        _ab_activo = caso_a or caso_b
        eq_pred_d = predicho if (_ab_activo and predicho) else None
        cf_pred_d = (prom_vis[0] if eq_pred_d == "visitante"
                     else prom_loc[0] if eq_pred_d == "local" else 0.0)
        # EFE efectiva del equipo NO predicho: el que se espera que reciba el
        # castigo. Si su staff también es flojo, las carreras entran por los dos
        # lados y el Over deja de depender de un solo bateo.
        efe_ef_no_pred = (fund["efe_ef_loc"] if eq_pred_d == "visitante"
                          else fund["efe_ef_vis"] if eq_pred_d == "local" else None)
        _whip = fund["whip_ef"]
        _wD_over, _wD_under = fund["whip_umb"]
        _efe_ef = fund["efe_ef"]
        tilt_xor = (tilt_vis > 3.50) != (tilt_loc > 3.50)
        caso_d_over = (tilt_xor
                       and prom_conjunto >= UMB_D_CONJ_OVER
                       and hr_prom >= UMB_D_HR_OVER
                       and _whip is not None and _whip >= _wD_over
                       and _efe_ef is not None and _efe_ef >= UMB_D_EFE_OVER
                       and efe_ef_no_pred is not None and efe_ef_no_pred >= UMB_D_EFENP_OVER
                       and _ops_g >= UMB_D_OPS_OVER
                       and curva_tot == "Over"
                       and eq_pred_d is not None
                       and cf_pred_d >= UMB_D_CF_OVER)
        # H: doble confirmación de mercado (TILT y VM de LOS DOS lados) sobre un
        # entorno de carreras bajo. No mira dir_tot: el filtro es que ningún lado
        # esté en caída y que el staff completo aguante.
        caso_h_under = (tilt_vis >= 3.50 and tilt_loc >= 3.50
                        and vm_vis >= 50 and vm_loc >= 50
                        and prom_conjunto <= 8.5
                        and fund["lean_t"] == "Under"
                        and _efe_ef is not None and _efe_ef < 4.0
                        and hr_prom < 90)
        caso_h_over  = (tilt_vis <= -3.50 and tilt_loc <= -3.50
                        and vm_vis < 50 and vm_loc < 50
                        and prom_conjunto > 8.5
                        and fund["lean_t"] in ("Over", "Neutro")
                        and _efe_ef is not None and _efe_ef > 4.5
                        and hr_prom > 90)
        linea_conj = int(prom_conjunto) + 0.5
        # Caso D (Under) — espejo exacto de D (Over): entorno de anotación BAJO por
        # todas las vías a la vez. El TILT invierte el XOR por doble_tilt: los dos
        # equipos en forma es supresión de carreras, no desequilibrio.
        cc_sum = round(prom_loc[1] + prom_vis[1], 2)
        cc_gap = round(linea_conj - cc_sum, 2)
        doble_tilt  = (tilt_vis >= UMB_TILT_DOBLE and tilt_loc >= UMB_TILT_DOBLE)
        # El lado Under NO usa equipo predicho: un entorno de supresión de carreras
        # no se apoya en el bateo de nadie, así que no hay a quién señalar. Por eso
        # cae el trigger de "equipo predicho", y el de EFE del NO predicho —que solo
        # existía por contraste con él— pasa a exigirse a LOS DOS staffs.
        _efe_ef_ambos = (fund["efe_ef_vis"] is not None and fund["efe_ef_loc"] is not None
                         and fund["efe_ef_vis"] <= UMB_D_EFENP_UNDER
                         and fund["efe_ef_loc"] <= UMB_D_EFENP_UNDER)
        caso_d_under = (doble_tilt
                        and prom_conjunto <= UMB_D_CONJ_UNDER
                        and hr_prom <= UMB_D_HR_UNDER
                        and _whip is not None and _whip <= _wD_under
                        and _efe_ef is not None and _efe_ef <= UMB_D_EFE_UNDER
                        and _efe_ef_ambos
                        and _ops_g <= UMB_D_OPS_UNDER
                        and curva_tot == "Under")
        # Proximidades de RUN (A..H). Se construyen ANTES de la cadena de casos
        # porque el caso I se alimenta del índice que sale de ellas. No dependen
        # del resultado de la cadena: leen los mismos booleanos que ella.
        _ops, _lean = fund["ops_glob"], fund["lean_t"]
        run_prox = [
            ("A (Over)", [("Totales Over [A] activo", over_src == "A"),
                          ("EFE ef >= {:.2f} o ambos >= {:.2f} o WHIP ef >= {:.2f}".format(
                              RUN_A_EFE_ALTO, RUN_A_EFE_EQ, RUN_A_WHIP), _a_efe),
                          ("HR prom >= 90 o OPS global >= 0.75", _a_pod)]),
            ("B (Under)", [("Totales Under [B] activo", under_src == "B"),
                           ("EFE ef <= 3.50 o WHIP ef <= {:.2f} o QS% >= {:.0f}".format(
                RUN_BC_WHIP, UMB_QS_SUPRIME), _bc_efe)]),
            ("C (Under)", [("Totales Under [C] activo", under_src == "C"),
                           ("EFE ef <= 3.50 o WHIP ef <= {:.2f} o QS% >= {:.0f}{}".format(
                               RUN_BC_WHIP, UMB_QS_SUPRIME, MARCA_DUP), _bc_efe),
                           ("HR prom <= 85 o OPS global <= 0.70",
                            hr_prom <= 85 or _ops <= 0.70)]),
            ("E (Over)", [("EFE ef Over", over_efe),
                          ("OPS global >= 0.75", _ops >= 0.75),
                          ("Dinámica Pro-hit", _lean == "Over"),
                          ("HR prom >= 80", hr_prom >= 80)]),
            ("F (Over)", [("EFE ef >= {:.2f}".format(RUN_EFE_OVER_MEDIO),
                           _ge_opt(efe_prom, RUN_EFE_OVER_MEDIO)),
                          ("HR prom >= {}".format(RUN_F_HR_OVER), hr_prom >= RUN_F_HR_OVER),
                          ("Dir Over/Indefinida", dir_tot in ("Over", "Indefinida")),
                          ("WHIP ef >= {:.2f}".format(RUN_F_WHIP_OVER),
                           _ge_opt(fund["whip_ef"], RUN_F_WHIP_OVER)),
                          ("BR prom >= {}".format(RUN_F_BR_OVER),
                           fund["br_prom"] >= RUN_F_BR_OVER),
                          ("Direccion WHIP Over ({})".format(fund["dir_whip"]),
                           fund["dir_whip"] == "Over")]),
            ("F (Under)", [("EFE ef <= 3.50", _le_opt(efe_prom, RUN_EFE_UNDER)),
                           ("HR prom <= 70 o OPS global <= 0.71",
                            hr_prom <= 70 or _ops <= 0.71),
                           ("Dir Under", dir_tot == "Under")]),
            ("G (Over)", [("EFE ef >= 3.60", _ge_opt(efe_prom, RUN_EFE_OVER_BAJO)),
                          ("Algún equipo EFE ef >= 3.90",
                           _ge_opt(efe_v, RUN_EFE_OVER_MEDIO) or _ge_opt(efe_l, RUN_EFE_OVER_MEDIO)),
                          ("HR prom >= 100 o OPS >= 0.80", hr_prom >= 100 or _ops >= 0.80),
                          ("OPS global >= 0.75 o OPS favorito >= 0.75", _g_ops)]),
            ("G (Under)", [("EFE ef <= 3.50", _le_opt(efe_prom, RUN_EFE_UNDER)),
                           ("Algún equipo EFE ef <= 3.00",
                            _le_opt(efe_v, RUN_EFE_UNDER_EQ) or _le_opt(efe_l, RUN_EFE_UNDER_EQ)),
                           ("HR prom <= 70", hr_prom <= 70),
                           ("OPS global <= 0.70", _ops <= 0.70)]),
            ("D (Over)", [("Solo un equipo con Tilt > 3.50", tilt_xor),
                          ("Conjunto corto >= {:.2f}".format(UMB_D_CONJ_OVER),
                           prom_conjunto >= UMB_D_CONJ_OVER),
                          ("HR prom >= {}".format(UMB_D_HR_OVER), hr_prom >= UMB_D_HR_OVER),
                          ("WHIP {} >= {:.2f}".format("efectivo" if fund["whip_ef_completo"] else "bullpen", _wD_over),
                           _whip is not None and _whip >= _wD_over),
                          ("EFE efectiva prom >= {:.2f}".format(UMB_D_EFE_OVER),
                           _efe_ef is not None and _efe_ef >= UMB_D_EFE_OVER),
                          ("EFE efectiva equipo no predicho >= {:.2f}".format(UMB_D_EFENP_OVER),
                           efe_ef_no_pred is not None and efe_ef_no_pred >= UMB_D_EFENP_OVER),
                          ("OPS global >= {:.2f}".format(UMB_D_OPS_OVER), _ops >= UMB_D_OPS_OVER),
                          ("Curva totales Over ({})".format(curva_tot), curva_tot == "Over"),
                          ("Equipo predicho en Equipo o Rival", eq_pred_d is not None),
                          ("CF equipo predicho >= {}".format(UMB_D_CF_OVER),
                           cf_pred_d >= UMB_D_CF_OVER)]),
            ("D (Under)", [("Tilt ambos >= {:.2f}".format(UMB_TILT_DOBLE), doble_tilt),
                           ("Conjunto corto <= {:.2f}".format(UMB_D_CONJ_UNDER),
                            prom_conjunto <= UMB_D_CONJ_UNDER),
                           ("HR prom <= {}".format(UMB_D_HR_UNDER), hr_prom <= UMB_D_HR_UNDER),
                           ("WHIP {} <= {:.2f}".format("efectivo" if fund["whip_ef_completo"] else "bullpen", _wD_under),
                            _whip is not None and _whip <= _wD_under),
                           ("EFE efectiva prom <= {:.2f}".format(UMB_D_EFE_UNDER),
                            _efe_ef is not None and _efe_ef <= UMB_D_EFE_UNDER),
                           ("EFE efectiva de ambos equipos <= {:.2f}".format(UMB_D_EFENP_UNDER),
                            _efe_ef_ambos),
                           ("OPS global <= {:.2f}".format(UMB_D_OPS_UNDER), _ops <= UMB_D_OPS_UNDER),
                           ("Curva totales Under ({})".format(curva_tot),
                            curva_tot == "Under")]),
            ("H (Over)", [("Tilt ambos <= -3.50", tilt_vis <= -3.50 and tilt_loc <= -3.50),
                          ("VM ambos < 50", vm_vis < 50 and vm_loc < 50),
                          ("Conjunto > 8.5", prom_conjunto > 8.5),
                          ("Cara a cara Pro-hit/Neutro", _lean in ("Over", "Neutro")),
                          ("EFE efectiva prom > 4.5",
                           fund["efe_ef"] is not None and fund["efe_ef"] > 4.5),
                          ("HR prom > 90", hr_prom > 90)]),
            ("H (Under)", [("Tilt ambos >= 3.50", tilt_vis >= 3.50 and tilt_loc >= 3.50),
                           ("VM ambos >= 50", vm_vis >= 50 and vm_loc >= 50),
                           ("Conjunto <= 8.5", prom_conjunto <= 8.5),
                           ("Cara a cara Anti-Hit", _lean == "Under"),
                           ("EFE efectiva prom < 4.0",
                            fund["efe_ef"] is not None and fund["efe_ef"] < 4.0),
                           ("HR prom < 90", hr_prom < 90)]),
        ]
        # J — convergencia de pitcheo. Exige que los DOS equipos lean el mismo
        # lado en WHIP —o uno en ese lado y el otro Neutro—, más EFE efectiva y HR.
        # EFE EFECTIVA estricta (fund["efe_ef"]), como D y H: sin ella el trigger
        # falla, en vez de caer a la EFE del abridor como hace efe_prom.
        _j_efe_o  = _ge_opt(_efe_ef, RUN_J_EFE_OVER)
        _j_efe_u  = _le_opt(_efe_ef, RUN_J_EFE_UNDER)
        # Al menos un equipo del lado y el otro del mismo lado o Neutro — es decir,
        # ninguno en contra. Coincide con Dirección Whip, que ya lo resuelve.
        _j_whip_o = fund["dir_whip"] == "Over"
        _j_whip_u = fund["dir_whip"] == "Under"
        _j_hr_o   = hr_prom >= RUN_J_HR_OVER
        # El lado Under cambia HR por la DIRECCIÓN DE TOTALES: el dinero moviéndose
        # al Under con fuerza. HR salía sobrando con un corte de 100, que aprobaba
        # casi cualquier alineación.
        _j_dirt_u = (dir_tot == "Under" and dir_tot_var >= RUN_J_DIRTOT_VAR)
        _j_ops_o  = _ops_g >= RUN_J_OPS_OVER
        _j_ops_u  = _ops_g <= RUN_J_OPS_UNDER
        caso_j_over  = _j_efe_o and _j_whip_o and _j_hr_o and _j_ops_o
        caso_j_under = _j_efe_u and _j_whip_u and _j_dirt_u and _j_ops_u
        run_prox.append(("J (Over)", [
            ("EFE efectiva prom >= {:.2f}".format(RUN_J_EFE_OVER), _j_efe_o),
            ("Dirección Whip = Over (ninguno Under)", _j_whip_o),
            ("HR prom >= {}".format(RUN_J_HR_OVER), _j_hr_o),
            ("OPS global >= {:.2f}".format(RUN_J_OPS_OVER), _j_ops_o)]))
        run_prox.append(("J (Under)", [
            ("EFE efectiva prom <= {:.2f}".format(RUN_J_EFE_UNDER), _j_efe_u),
            ("Dirección Whip = Under (ninguno Over)", _j_whip_u),
            ("Dirección Totales Under >= {:.0f}% ({} {:.2f}%)".format(
                RUN_J_DIRTOT_VAR, dir_tot, dir_tot_var), _j_dirt_u),
            ("OPS global <= {:.2f}".format(RUN_J_OPS_UNDER), _j_ops_u)]))
        # Índice homologado sobre A..H y J. El caso I NO entra: se deriva de este
        # índice, así que incluirlo sería circular.
        idx_over, idx_under = idx_homologado(run_prox)
        # Cadena de casos. Se recogen TODOS los que disparan, en el mismo orden de
        # prioridad de siempre: el primero fija el lado y los demás del mismo lado
        # se acumulan como etiquetas — "Over 9.5 [A] [F]" es un Over sostenido por
        # dos casos independientes, y esa concurrencia es información. Los casos
        # del lado contrario no se imprimen: el lado ya lo decidió la prioridad.
        casos_run = []
        if over_src == "A" and _a_efe and _a_pod:
            casos_run.append(("Over", "A"))
        if under_src == "B" and _bc_efe:
            casos_run.append(("Under", "B"))
        if under_src == "C" and _bc_efe and (hr_prom <= 85 or _ops_g <= 0.70):
            casos_run.append(("Under", "C"))
        if caso_e:
            casos_run.append(("Over", "E"))
        if caso_f_over:
            casos_run.append(("Over", "F"))
        if caso_f_under:
            casos_run.append(("Under", "F"))
        if caso_g_over:
            casos_run.append(("Over", "G"))
        if caso_g_under:
            casos_run.append(("Under", "G"))
        if caso_h_over:
            casos_run.append(("Over", "H"))
        if caso_h_under:
            casos_run.append(("Under", "H"))
        if caso_d_over:
            casos_run.append(("Over", "D"))
        if caso_j_over:
            casos_run.append(("Over", "J"))
        if caso_j_under:
            casos_run.append(("Under", "J"))
        # ---------- Caso K (Under) — convergencia total del entorno ----------
        # Ocho triggers, todos obligatorios. Ninguno es un dato de mercado de
        # equipo: K describe el PARTIDO, no a un lado.
        _k_efe   = _le_opt(_efe_ef, RUN_K_EFE)
        _k_osc   = fund["osc_partido"] in ("Neutra", "Baja")
        _k_whip  = _le_opt(fund["whip_ef"], RUN_K_WHIP)
        _k_dsv   = sigma_uso <= U['run_k']
        _k_conj  = prom_conjunto <= RUN_K_CONJ
        _k_dtot  = dir_tot in ("Indefinida", "Under")
        _k_dwhip = fund["dir_whip"] == "Under"
        _k_curva = curva_tot == "Under"
        caso_k_under = (_k_efe and _k_osc and _k_whip and _k_dsv and _k_conj
                        and _k_dtot and _k_dwhip and _k_curva)
        if caso_k_under:
            casos_run.append(("Under", "K"))
        run_prox.append(("K (Under)", [
            ("EFE efectiva <= {:.2f}".format(RUN_K_EFE), _k_efe),
            ("Oscilacion EFE Neutra o Baja ({})".format(fund["osc_partido"] or "N/A"), _k_osc),
            ("WHIP efectiva <= {:.2f}".format(RUN_K_WHIP), _k_whip),
            ("Desv. estandar ({}) <= {:.2f}".format(sigma_src, U['run_k']), _k_dsv),
            ("Carreras prom (5P) <= {:.1f}".format(RUN_K_CONJ), _k_conj),
            ("Direccion Totales Indefinida u Under ({})".format(dir_tot), _k_dtot),
            ("Direccion WHIP Under ({})".format(fund["dir_whip"]), _k_dwhip),
            ("Curva totales Under ({})".format(curva_tot), _k_curva)]))
        # ---------- Caso K (Over) — espejo del anterior ----------
        _ko_efe   = _ge_opt(_efe_ef, RUN_KO_EFE)
        _ko_osc   = fund["osc_partido"] in ("Alta", "Neutra")
        _ko_whip  = _ge_opt(fund["whip_ef"], RUN_KO_WHIP)
        _ko_hr    = hr_prom >= RUN_KO_HR
        _ko_dsv   = sigma_uso <= U['run_ko']
        _ko_conj  = prom_conjunto >= RUN_KO_CONJ
        _ko_dtot  = (dir_tot == "Over" and dir_tot_var >= RUN_KO_DIRVAR)
        _ko_dwhip = fund["dir_whip"] == "Over"
        _ko_curva = curva_tot in ("Over", "Neutro")
        caso_k_over = (_ko_efe and _ko_osc and _ko_whip and _ko_hr and _ko_dsv
                       and _ko_conj and _ko_dtot and _ko_dwhip and _ko_curva)
        if caso_k_over:
            casos_run.append(("Over", "K"))
        run_prox.append(("K (Over)", [
            ("EFE efectiva >= {:.2f}".format(RUN_KO_EFE), _ko_efe),
            ("Oscilacion EFE Alta o Neutra ({})".format(fund["osc_partido"] or "N/A"), _ko_osc),
            ("WHIP efectiva >= {:.2f}".format(RUN_KO_WHIP), _ko_whip),
            ("HR prom >= {}".format(RUN_KO_HR), _ko_hr),
            ("Desv. estandar ({}) <= {:.2f}".format(sigma_src, U['run_ko']), _ko_dsv),
            ("Carreras prom (5P) >= {:.1f}".format(RUN_KO_CONJ), _ko_conj),
            ("Direccion Totales Over >= {:.0f}% ({} {:.2f}%)".format(
                RUN_KO_DIRVAR, dir_tot, dir_tot_var), _ko_dtot),
            ("Direccion WHIP Over ({})".format(fund["dir_whip"]), _ko_dwhip),
            ("Curva totales Over o Neutro ({})".format(curva_tot), _ko_curva)]))
        # ---------- Caso L (Under) — convergencia con staff más ancho ----------
        _l_efe   = _le_opt(_efe_ef, RUN_L_EFE)
        _l_whip  = _le_opt(fund["whip_ef"], RUN_L_WHIP)
        _l_ops   = _ops_g <= RUN_L_OPS
        _l_hr    = hr_prom <= RUN_L_HR
        _l_dtot  = (dir_tot == "Under" and dir_tot_var > RUN_L_DIRVAR)
        _l_dwhip = fund["dir_whip"] in ("Under", "Neutro")
        _l_br    = fund["br_prom"] <= RUN_L_BR
        _l_curva = curva_tot == "Under"
        caso_l_under = (_l_efe and _l_whip and _l_ops and _l_hr and _l_br
                        and _l_dtot and _l_dwhip and _l_curva)
        if caso_l_under:
            casos_run.append(("Under", "L"))
        run_prox.append(("L (Under)", [
            ("EFE efectiva <= {:.2f}".format(RUN_L_EFE), _l_efe),
            ("WHIP efectiva <= {:.2f}".format(RUN_L_WHIP), _l_whip),
            ("OPS prom <= {:.2f}".format(RUN_L_OPS), _l_ops),
            ("HR prom <= {}".format(RUN_L_HR), _l_hr),
            ("BR prom <= {}".format(RUN_L_BR), _l_br),
            ("Direccion Totales Under > {:.0f}% ({} {:.2f}%)".format(
                RUN_L_DIRVAR, dir_tot, dir_tot_var), _l_dtot),
            ("Direccion WHIP Under o Neutro ({})".format(fund["dir_whip"]), _l_dwhip),
            ("Curva totales Under ({})".format(curva_tot), _l_curva)]))
        # I — peso agregado de la evidencia, anclado a fundamentales. Exige LAS TRES:
        # que el índice homologado de un lado supere al otro por RUN_IDX_DIF puntos,
        # y que EFE efectiva y HR promedio acompañen a ese mismo lado. Sin el ancla,
        # I solo reempaquetaría lo que ya dicen A..H. Va el ÚLTIMO de la cadena a
        # propósito: es derivado, no debe arrebatarle el lado a un caso directo.
        _i_dif_over  = (idx_over - idx_under) >= RUN_IDX_DIF
        _i_dif_under = (idx_under - idx_over) >= RUN_IDX_DIF
        _i_efe_over  = _ge_opt(efe_prom, RUN_I_EFE_OVER)
        _i_efe_under = _le_opt(efe_prom, RUN_I_EFE_UNDER)
        _i_hr_over   = hr_prom >= RUN_I_HR_OVER
        _i_hr_under  = hr_prom <= RUN_I_HR_UNDER
        caso_i_over  = _i_dif_over and _i_efe_over and _i_hr_over
        caso_i_under = _i_dif_under and _i_efe_under and _i_hr_under
        if caso_i_over:
            casos_run.append(("Over", "I"))
        if caso_i_under:
            casos_run.append(("Under", "I"))
        run_prox.append(("I (Over)", [
            ("Idx Over − Idx Under >= {} ({} − {} = {:+d})".format(
                RUN_IDX_DIF, idx_over, idx_under, idx_over - idx_under), _i_dif_over),
            ("EFE efectiva >= {:.2f}".format(RUN_I_EFE_OVER), _i_efe_over),
            ("HR prom >= {}".format(RUN_I_HR_OVER), _i_hr_over)]))
        run_prox.append(("I (Under)", [
            ("Idx Under − Idx Over >= {} ({} − {} = {:+d})".format(
                RUN_IDX_DIF, idx_under, idx_over, idx_under - idx_over), _i_dif_under),
            ("EFE efectiva <= {:.2f}".format(RUN_I_EFE_UNDER), _i_efe_under),
            ("HR prom <= {}".format(RUN_I_HR_UNDER), _i_hr_under)]))
        if casos_run:
            _lado = casos_run[0][0]
            _cs_lado = [e for d, e in casos_run if d == _lado]
            _etiquetas = "".join(" [{}]".format(e) for e in _cs_lado)
            run = "{} {:.1f}{}".format(_lado, linea_conj, _etiquetas)
        # Capa D (Under), después de la cadena. El antiguo veto de Over ya no vive
        # aquí: se movió al bloque de degrades/upgrades como pivote Piv. Tilt.
        if run == "Sin señal" and caso_d_under:
            run = "Under {:.1f} [D]".format(linea_conj)

    # Mínimo y Máximo: SIEMPRE llevan valor, para cualquier caso. Metodología
    # intacta — CONJUNTO CORTO ∓ el promedio de las desviaciones estándar:
    #   Mínimo = corto − σ media   (linea_over)
    #   Máximo = corto + σ media   (linea_under)
    # Lo único que cambia es la etiqueta: antes marcaba el caso de TOTALES y solo
    # aparecía si ese caso estaba activo; ahora marca el caso de RUN.
    # GUARDS — se aplican a CUALQUIER caso, después de toda la cadena. Los tres se
    # evalúan contra el RUN ORIGINAL, no en cascada: si se evaluaran sobre el run
    # ya reescrito, el primero en saltar dejaría a los demás sin lado que leer y
    # solo se vería uno. Cada guard tiene identidad por su naturaleza y se
    # acumulan: "Sin señal (Guard Mercado/DS/Contra)".
    #   Mercado → el dinero de totales se mueve contra el lado predicho
    #   DS      → volatilidad del entorno contra el lado predicho
    #   Contra  → las curvas de los dos equipos apuntan a lados opuestos
    _run_base = run
    _dir_run = ("Over" if _run_base.startswith("Over")
                else "Under" if _run_base.startswith("Under") else None)

    guard_activo, guard_var_over, guard_var_under = guard_totales(totales, _dir_run, fund)
    guard_ds_activo = guard_ds(_run_base, sigma_uso, dir_tot,
                               fund["dir_whip"] if fund else None, curva_tot,
                               U["gds"], U["gds_alt"],
                               fund)

    guard_contra_activo = guard_contra(_run_base, curva_vis, curva_loc, fund)
    guard_whip_activo = guard_whip(_run_base, fund)
    guard_dswd_activo = guard_dswd(_run_base, sigma_uso,
                                   fund["pen_whip_prom"] if fund else None,
                                   dir_tot, dir_tot_var, U["gdswd"])

    guards_activos = [n for n, act in (("Mercado", guard_activo),
                                       ("DS", guard_ds_activo),
                                       ("Contra", guard_contra_activo),
                                       ("Whip", guard_whip_activo),
                                       ("DSWD", guard_dswd_activo)) if act]
    if guards_activos:
        run = "Sin señal (Guard {})".format("/".join(guards_activos))

    # ============================================================
    # BLOQUE DEGRADES / UPGRADES / PIVOTES
    # ============================================================
    # PIVOTE "Piv. Mercado" — bifurcación del Guard Mercado. Si el guard tumbó un
    # Over y la EFE de los abridores aguanta, la señal no se queda en "Sin señal":
    # se voltea a Under sobre el conjunto corto. Si la EFE no aguanta, el guard
    # conserva su salida original de cancelación.
    pivote_mercado = False
    if (guard_activo and _run_base.startswith("Over") and fund is not None
            and linea_conj is not None
            and _le_opt(fund["efe_vis"], PIV_MERC_EFE)
            and _le_opt(fund["efe_loc"], PIV_MERC_EFE)):
        pivote_mercado = True
        run = "Under {:.1f} ↻Piv. Mercado".format(linea_conj)

    # PIVOTE "Piv. Tilt" — voltea un Over aprobado a Under. Dos triggers de base:
    #   · TILT de AMBOS equipos >= 3.50 (los dos en forma = supresión de carreras)
    #   · línea − (CC local + CC visitante) >= 1.5 (la línea pide más carreras de
    #     las que las dos defensas vienen permitiendo en sus últimos 5)
    # Sobre un Over etiquetado [D] esos dos bastan —es el caso al que pertenecía
    # históricamente—. Sobre cualquier otro caso se exige además que el staff
    # sostenga el lado nuevo: EFE efectiva <= 3.80 y WHIP efectiva <= 1.25. Sin
    # ese filtro, un Over de entorno alto se voltearía solo por la forma reciente.
    # Va ANTES del degrade: primero se decide el lado, luego la línea.
    pivote_tilt = False
    piv_checks = None
    if fund is not None and run.startswith("Over") and cc_gap is not None:
        _piv_tilt = doble_tilt
        _piv_gap  = cc_gap >= UMB_CC_GAP_VETO
        _piv_esD  = "[D]" in run
        _piv_efe  = _le_opt(fund["efe_ef"], PIV_TILT_EFE)
        _piv_whip = _le_opt(fund["whip_ef"], PIV_TILT_WHIP)
        _piv_staff = _piv_esD or (_piv_efe and _piv_whip)
        piv_checks = [
            ("Tilt ambos >= {:.2f}".format(UMB_TILT_DOBLE), _piv_tilt),
            ("Linea - CC suma >= {:.1f} ({:.1f} - {:.2f} = {:+.2f})".format(
                UMB_CC_GAP_VETO, linea_conj, cc_sum, cc_gap), _piv_gap),
            ("Caso [D], o EFE ef <= {:.2f} y WHIP ef <= {:.2f}".format(
                PIV_TILT_EFE, PIV_TILT_WHIP), _piv_staff),
        ]
        pivote_tilt = all(ok for _, ok in piv_checks)
        if pivote_tilt:
            _tk = run.split(" ", 2)
            run = "Under {}{} ↻Piv. Tilt".format(
                _tk[1], (" " + _tk[2]) if len(_tk) > 2 else "")

    # DEGRADE DEL OVER — ocho triggers, todos obligatorios, sobre un Over que ya
    # pasó los guards. Ninguno mira el mercado de equipo: describen el entorno de
    # anotación del partido. Si TODOS apuntan a poca carrera, la señal se conserva
    # y la línea baja DG_OVER_PUNTOS puntos.
    degrade_over = False
    dg_checks = None
    if fund is not None and run.startswith("Over"):
        _dg_efe   = _le_opt(fund["efe_ef"], DG_OVER_EFE)
        _dg_osc   = fund["osc_partido"] in ("Neutra", "Baja")
        _dg_whip  = _le_opt(fund["whip_ef"], DG_OVER_WHIP)
        _dg_ops   = fund["ops_glob"] <= DG_OVER_OPS
        _dg_hr    = fund["hr_prom"] <= DG_OVER_HR
        _dg_conj  = prom_conjunto <= DG_OVER_CONJ
        _dg_dtot  = dir_tot in ("Indefinida", "Under")
        _dg_curva = curva_tot in ("Neutro", "Under")
        dg_checks = [
            ("EFE efectiva <= {:.2f}".format(DG_OVER_EFE), _dg_efe),
            ("Oscilacion EFE Neutra o Baja ({})".format(fund["osc_partido"] or "N/A"), _dg_osc),
            ("WHIP efectiva <= {:.2f}".format(DG_OVER_WHIP), _dg_whip),
            ("OPS prom <= {:.3f}".format(DG_OVER_OPS), _dg_ops),
            ("HR prom <= {}".format(DG_OVER_HR), _dg_hr),
            ("Carreras prom (5P) <= {:.2f}".format(DG_OVER_CONJ), _dg_conj),
            ("Direccion Totales Indefinida u Under ({})".format(dir_tot), _dg_dtot),
            ("Curva totales Neutro o Under ({})".format(curva_tot), _dg_curva),
        ]
        degrade_over = all(ok for _, ok in dg_checks)
        if degrade_over:
            # La línea aprobada es el segundo token de la señal; el resto de la
            # cadena (etiquetas de caso) se conserva tal cual.
            _tk = run.split(" ", 2)
            _linea_dg = float(_tk[1]) - DG_OVER_PUNTOS
            run = "Over {:.1f}{}{}".format(
                _linea_dg, (" " + _tk[2]) if len(_tk) > 2 else "",
                " ↓{:.0f}".format(DG_OVER_PUNTOS))

    # RESCATE UNDER — último recurso. Se evalúa después de guards, pivotes y
    # degrade, y solo entra si nada de eso dejó señal.
    rescate_under = False
    resc_checks = None
    if (fund is not None and not guards_activos and run.startswith("Sin señal")
            and linea_conj is not None):
        _r_efe   = _le_opt(fund["efe_ef"], RESC_EFE)
        _r_br    = fund["br_prom"] <= RESC_BR
        _r_dtot  = dir_tot in ("Under", "Indefinida")
        _r_curva = curva_tot in ("Under", "Neutro")
        _pen_v = fund["pen_vis"]["era"] if fund["pen_vis"] else None
        _pen_l = fund["pen_loc"]["era"] if fund["pen_loc"] else None
        _r_efe_eq = (_le_opt(fund["efe_ef_vis"], RESC_EFE_EQ)
                     or _le_opt(fund["efe_ef_loc"], RESC_EFE_EQ)
                     or _le_opt(_pen_v, RESC_EFE_EQ)
                     or _le_opt(_pen_l, RESC_EFE_EQ)
                     or _ge_opt(fund.get("qs_pct_vis"), UMB_QS_SUPRIME)
                     or _ge_opt(fund.get("qs_pct_loc"), UMB_QS_SUPRIME))
        _r_hr_eq = (fund["hr_vis_eq"] <= RESC_HR_EQ or fund["hr_loc_eq"] <= RESC_HR_EQ)
        _r_ops = fund["ops_glob"] <= RESC_OPS
        resc_checks = [
            ("EFE efectiva <= {:.2f}".format(RESC_EFE), _r_efe),
            ("Algun equipo EFE ef o bullpen <= {:.2f} o QS% >= {:.0f}".format(
                RESC_EFE_EQ, UMB_QS_SUPRIME), _r_efe_eq),
            ("Algun equipo HR <= {}".format(RESC_HR_EQ), _r_hr_eq),
            ("OPS prom <= {:.2f}".format(RESC_OPS), _r_ops),
            ("BR prom <= {}".format(RESC_BR), _r_br),
            ("Direccion Totales Under o Indefinida ({})".format(dir_tot), _r_dtot),
            ("Curva totales Under o Neutro ({})".format(curva_tot), _r_curva),
        ]
        rescate_under = all(ok for _, ok in resc_checks)
        if rescate_under:
            run = "Under {:.1f} [R]".format(linea_conj)

    # RESPALDO DE RUN para las salidas de equipo. La salida de un equipo es un Over
    # corto, así que no se sostiene sola: exige que RUN respalde un Over. Se mide
    # sobre el RUN FINAL, ya pasado por los guards — si un guard tumbó el Over,
    # tampoco hay Over de equipo que emitir. (Para exigir solo que el CASO haya
    # disparado, ignorando los guards, bastaría con mirar casos_run en vez de run.)
    _idx_eq_vis, _idx_eq_loc = idx_equipo(
        {"A": {"visitante": checks_a_vis, "local": checks_a_loc},
         "B": {"visitante": checks_b_vis, "local": checks_b_loc}})
    run_respalda_over = run.startswith("Over")
    if not run_respalda_over:
        salida_equipo = None

    # SALIDAS DE EQUIPO C y D — viven fuera del respaldo de RUN: no son un Over
    # corto que necesite que RUN empuje el Over, son una lectura del spread. Lo
    # que RUN decide es el NIVEL de la salida de C y de D:
    #   C -> Over 3.5 si el RUN final es Over ·  si no -> ML
    #   D -> Over 3.5 si el RUN final es Over ·  si no -> HA +1.5
    #   E -> Over 3.5 si el RUN final es Over ·  si no -> ML
    # Un total corto de equipo solo se sostiene si el partido apunta a carreras;
    # sin Over de RUN, cada caso vuelve a su salida propia.
    # Se acumulan con A/B en la línea del lado (el mismo " | " que ya usa el
    # render), y pueden coincidir C y D sobre lados distintos.
    # El Over que habilita el total corto de C y D es el RUN FINAL, el que
    # sobrevivió a guards, pivotes y degrade. Un Over que un guard tumbó no
    # sostiene nada: si el partido no apunta a carreras, la salida de equipo
    # vuelve a su nivel propio.
    _run_over_activo = run.startswith("Over")
    _texto_cd = "Over 3.5" if _run_over_activo else "ML"

    # ---------- CASO H — underdog sostenido por fundamentales ----------
    # Se evalúa AQUÍ y no con C/D/E porque necesita el RUN FINAL, el que
    # sobrevivió a guards y pivotes. Un Over que un guard tumbó no bloquea este
    # caso: si el partido dejó de apuntar a carreras, el hueco vuelve a abrirse.
    checks_h_eq = None
    caso_h_eq = False
    if lado_fav is not None and desercion is not None:
        _pub_ml_dog  = mercado.get("{}_all_public".format(lado_dog))
        _pub_spr_dog = mercado.get("{}_spread_public".format(lado_dog))
        _cash_spr_dog = mercado.get("{}_spread_cash".format(lado_dog))
        _cuota_fav = mercado.get("{}_current".format(lado_fav))
        # Deserción: solo cuenta si el abandonado es el FAVORITO. Si el público
        # se está yendo del underdog, este caso no existe.
        _des_fav = (desercion["desercion"]
                    if desercion.get("abandonado") == lado_fav else 0.0)
        # Variación de la cuota ML del underdog. NO se reusa var_ml_dog: esa solo
        # existe si el ejecutor trae "spread_current", que C y D necesitan y este
        # caso no. Reusarla dejaba a H sin evaluar en las fichas sin ese campo.
        _var_dog = var_vis if lado_dog == "visitante" else var_loc
        if None not in (_pub_ml_dog, _pub_spr_dog, _cash_spr_dog,
                        _cuota_fav, _var_dog):
            _sfx = "vis" if lado_dog == "visitante" else "loc"

            def _chk_idx(etq, clave, umbral):
                """Índice del underdog en banda MEDIO o ALTO. Ausente = no
                cumple, misma convención que el caso G con la EFE."""
                _i = (fund or {}).get("{}_{}".format(clave, _sfx))
                if _i is None:
                    return {"nombre": "{} underdog >= {:.0f} (Medio/Alto)".format(etq, umbral),
                            "ok": False, "gap": 0.0, "falta": "sin dato"}
                return _ge("{} underdog >= {:.0f} (Medio/Alto)".format(etq, umbral),
                           _i["valor"], umbral)

            checks_h_eq = [
                _le("Cuota favorito <= {:.2f}".format(UMB_H_CUOTA_FAV),
                    _cuota_fav, UMB_H_CUOTA_FAV),
                _ge("Desercion favorito >= {:.0f}%".format(UMB_H_DESERCION),
                    _des_fav, UMB_H_DESERCION, "%"),
                _eqtxt("RUN sin señal o Under", "Over" if _run_over_activo else "no-Over",
                       "no-Over"),
                _ge("ML public underdog >= {:.0f}".format(UMB_H_PUB_ML_DOG),
                    _pub_ml_dog, UMB_H_PUB_ML_DOG),
                _ge("Spread public underdog >= {:.0f}%".format(UMB_H_PUB_SPR_DOG),
                    _pub_spr_dog, UMB_H_PUB_SPR_DOG),
                # Techo sin suelo, tal como se especificó: la cuota del underdog
                # no puede estar alargándose con fuerza. Una cuota que se acorta
                # (variación negativa) SÍ pasa el filtro — es el mercado yendo
                # hacia él, coherente con un underdog acompañado.
                _le("Var cuota underdog <= {:.2f}%".format(UMB_H_VAR_DOG),
                    _var_dog, UMB_H_VAR_DOG, "%"),
                _ge("Spread cash underdog >= {:.0f}".format(UMB_H_CASH_SPR_DOG),
                    _cash_spr_dog, UMB_H_CASH_SPR_DOG),
                _chk_idx("IAB", "iab", IAB_MEDIO),
                _chk_idx("IPEN", "ipen", IPEN_MEDIO),
                _chk_idx("IOF", "iof", IOF_MEDIO),
            ]
            caso_h_eq = all(c["ok"] for c in checks_h_eq)

    # ---------- CASO I — equipo completo en un mercado quieto ----------
    # Espejo puro: se evalúa igual para los dos lados, sin mirar el rol de
    # mercado. También necesita el RUN final, por eso vive junto al caso H.
    checks_i_eq = None
    lados_i = []
    caso_i_eq = False
    if desercion is not None:
        # "Sin deserción apreciable" no es un umbral nuevo: es exactamente la
        # línea de ruido que ya usa desercion_publico (|residuo| < UMB_DESERCION),
        # que deja receptor y abandonado en None. Reusarla evita que el caso
        # tenga su propia definición de lo que es un mercado quieto.
        _quieto = desercion.get("abandonado") is None

        def _checks_i(lado):
            _sfx = "vis" if lado == "visitante" else "loc"
            _var = var_vis if lado == "visitante" else var_loc
            _cash_ml = mercado.get("{}_all_cash".format(lado))
            _cash_spr = mercado.get("{}_spread_cash".format(lado))
            _AUS = 0.0   # dato ausente = no cumple

            def _chk_idx(etq, clave, umbral):
                _i = (fund or {}).get("{}_{}".format(clave, _sfx))
                _nom = "{} equipo >= {:.0f} ({})".format(etq, umbral, UMB_I_INDICES)
                if _i is None:
                    return {"nombre": _nom, "ok": False, "gap": 0.0,
                            "falta": "sin dato"}
                return _ge(_nom, _i["valor"], umbral)

            return [
                {"nombre": "Sin desercion apreciable", "ok": _quieto,
                 "gap": 0.0 if _quieto else 1.0,
                 "falta": "" if _quieto else "hay desercion ({:.1f}%)".format(
                     desercion["desercion"])},
                _chk_idx("IAB", "iab", IAB_ALTO),
                _chk_idx("IPEN", "ipen", IPEN_ALTO),
                _chk_idx("IOF", "iof", IOF_ALTO),
                _le("Var cuota equipo <= {:.2f}%".format(UMB_I_VAR),
                    _var if _var is not None else 99.0, UMB_I_VAR, "%"),
                _ge("ML cash equipo >= {:.0f}".format(UMB_I_CASH_ML),
                    _cash_ml if _cash_ml is not None else _AUS, UMB_I_CASH_ML),
                _ge("Spread cash equipo >= {:.0f}".format(UMB_I_CASH_SPR),
                    _cash_spr if _cash_spr is not None else _AUS, UMB_I_CASH_SPR),
                _eqtxt("RUN Over o sin señal",
                       "Under" if run.startswith("Under") else "no-Under", "no-Under"),
            ]

        _i = {ld: _checks_i(ld) for ld in ("local", "visitante")}
        lados_i = [ld for ld in ("local", "visitante")
                   if all(c["ok"] for c in _i[ld])]
        caso_i_eq = bool(lados_i)
        # Para proximidades: si no dispara, se publica el lado que menos falla.
        checks_i_eq = _i[lados_i[0]] if lados_i else _i[min(
            ("local", "visitante"),
            key=lambda ld: sum(1 for c in _i[ld] if not c["ok"]))]
        lado_i_prox = lados_i[0] if lados_i else min(
            ("local", "visitante"),
            key=lambda ld: sum(1 for c in _i[ld] if not c["ok"]))
    else:
        lado_i_prox = None

    # ---------- CASOS J y K — sondas por simetría del duelo ----------
    # Necesitan el PIC (de ahí sale la brecha), así que se calcula aquí y se
    # reutiliza en el return: no se computa dos veces.
    _pic_eval = predictor_iab(fund, prom_conjunto) if fund is not None else None
    checks_j_eq = checks_k_eq = None
    caso_j_eq = caso_k_eq = False
    lado_j = None
    if _pic_eval is not None:
        _br = _pic_eval["brecha_iab"]
        # J — duelo asimétrico. El lado lo dan IPEN e IOF, no el IAB.
        _dp = ("visitante" if fund["ipen_vis"]["valor"] > fund["ipen_loc"]["valor"]
               else "local") if (fund["ipen_vis"] and fund["ipen_loc"]) else None
        _do = ("visitante" if fund["iof_vis"]["valor"] > fund["iof_loc"]["valor"]
               else "local") if (fund["iof_vis"] and fund["iof_loc"]) else None
        _acuerdo = _dp is not None and _dp == _do
        # Discrepancia entre las dos lecturas del volumen. Ver UMB_J_DISC.
        _disc_j = abs(_pic_eval["total_iab"] - prom_conjunto)
        checks_j_eq = [
            _gt("Brecha IAB > {:.0f}".format(PIC_ASIM), _br, PIC_ASIM),
            _lt("|PIC - CP| < {:.1f}".format(UMB_J_DISC), _disc_j, UMB_J_DISC),
            {"nombre": "IPEN e IOF apuntan al mismo lado", "ok": _acuerdo,
             "gap": 0.0 if _acuerdo else 1.0,
             "falta": "" if _acuerdo else "IPEN->{} IOF->{}".format(_dp, _do)},
        ]
        caso_j_eq = all(c["ok"] for c in checks_j_eq)
        if caso_j_eq:
            lado_j = _dp
        # K — duelo parejo. El underdog aguanta el hándicap.
        if lado_dog is not None:
            # Variación de la cuota del underdog: positiva = se alargó = dinero
            # saliendo de él. Es el trigger contrarian principal.
            _var_dog_k = var_vis if lado_dog == "visitante" else var_loc
            # Rescate: IPEN e IOF, los DOS, a favor del underdog. Se mide con el
            # signo puesto del lado del dog para no depender de quién sea local.
            _sg = 1.0 if lado_dog == "visitante" else -1.0
            _dip_k = ((fund["ipen_vis"]["valor"] - fund["ipen_loc"]["valor"]) * _sg
                      if (fund["ipen_vis"] and fund["ipen_loc"]) else None)
            _dio_k = ((fund["iof_vis"]["valor"] - fund["iof_loc"]["valor"]) * _sg
                      if (fund["iof_vis"] and fund["iof_loc"]) else None)
            _fund_pro_dog = (_dip_k is not None and _dio_k is not None
                             and _dip_k > 0 and _dio_k > 0)
            _mercado_ok = _var_dog_k is not None and _var_dog_k > UMB_K_VAR_DOG
            _k_via = _mercado_ok or _fund_pro_dog
            checks_k_eq = [
                _le("Brecha IAB <= {:.0f}".format(PIC_ASIM), _br, PIC_ASIM),
                {"nombre": "Cuota underdog al alza (o IPEN+IOF a su favor)",
                 "ok": _k_via, "gap": 0.0 if _k_via else 1.0,
                 "falta": "" if _k_via else "var {} · IPEN {} IOF {}".format(
                     _fmt(_var_dog_k) if _var_dog_k is not None else "N/A",
                     _fmt(_dip_k) if _dip_k is not None else "N/A",
                     _fmt(_dio_k) if _dio_k is not None else "N/A")},
            ]
            caso_k_eq = all(c["ok"] for c in checks_k_eq)

    salida_cd = []
    if caso_c_eq:
        salida_cd.append({"lado": lado_fav, "caso": "C", "texto": _texto_cd,
                          "rol": "favorito",
                          "vm": vm_vis if lado_fav == "visitante" else vm_loc})
    if caso_d_eq:
        salida_cd.append({"lado": lado_dog, "caso": "D",
                          "texto": "Over 3.5" if _run_over_activo else "HA +1.5",
                          "rol": "underdog",
                          "vm": vm_vis if lado_dog == "visitante" else vm_loc})
    if caso_f_eq:
        # EL CASO F EMITE GANADOR, NO HÁNDICAP. Emitía "HA +4.5", un hándicap tan
        # ancho que sólo pierde en una paliza — y por eso mismo no se distinguía
        # de la nada: sobre la única salida del conjunto (V) se cobra igual que
        # cualquier cosa. Emitiendo "ML" la salida dice lo que el caso cree de
        # verdad, que es que ese equipo gana, y se puede puntuar contra el
        # marcador como el resto del canal. LO QUE CUESTA, dicho por delante: la
        # única F del conjunto (V, Cubs favoritos a 1.56) perdió 4-8, así que el
        # canal pasa de 1/1 a 0/1. La salida anterior acertaba porque casi no se
        # podía fallar, no porque el caso hubiera visto nada.
        salida_cd.append({"lado": lado_fav, "caso": "F", "texto": "ML",
                          "rol": "favorito",
                          "vm": vm_vis if lado_fav == "visitante" else vm_loc})
    # Bifurcación del Guard Whip: el RUN se queda en "Sin señal (Guard Whip)" y
    # el equipo que lo tumbó emite su propia salida.
    lado_bif, checks_bif = (bifurcacion_whip(_run_base, fund, tilt_vis, tilt_loc)
                            if guard_whip_activo else (None, None))
    if lado_bif:
        salida_cd.append({"lado": lado_bif, "caso": "W", "texto": BIF_WHIP_SALIDA,
                          "rol": "whip limpio",
                          "vm": vm_vis if lado_bif == "visitante" else vm_loc})
    if caso_g_eq:
        salida_cd.append({"lado": lado_g, "caso": "G", "texto": UMB_G_SALIDA,
                          "rol": "fundamentales",
                          "vm": vm_vis if lado_g == "visitante" else vm_loc})
    if caso_j_eq:
        salida_cd.append({"lado": lado_j, "caso": "J", "texto": UMB_J_SALIDA,
                          "rol": "duelo asimetrico", "sonda": True,
                          "vm": vm_vis if lado_j == "visitante" else vm_loc})
    if caso_k_eq:
        # Ver K_SOLO_LOCAL: el dog VISITANTE no se publica —va 4/8 a HA y 3/8 a
        # ML—, y el LOCAL sale a HA +1.5 en vez de a ML. El visitante se sigue
        # emitiendo con texto ML para que aparezca en "Casos sin publicar" y se
        # pueda seguir midiendo.
        _k_local = lado_dog == "local"
        salida_cd.append({"lado": lado_dog, "caso": "K",
                          "texto": (K_SALIDA_LOCAL if _k_local
                                    else UMB_K_SALIDA),
                          "rol": "underdog",
                          "sonda": True if not (K_SOLO_LOCAL and not _k_local)
                                   else True,
                          "solo_medir": bool(K_SOLO_LOCAL and not _k_local),
                          "vm": vm_vis if lado_dog == "visitante" else vm_loc})
    for _ld in lados_i:
        salida_cd.append({"lado": _ld, "caso": "I", "texto": UMB_I_SALIDA,
                          "rol": "favorito" if _ld == lado_fav else "underdog",
                          "vm": vm_vis if _ld == "visitante" else vm_loc})
    if caso_h_eq:
        salida_cd.append({"lado": lado_dog, "caso": "H", "texto": UMB_H_SALIDA,
                          "rol": "underdog",
                          "vm": vm_vis if lado_dog == "visitante" else vm_loc})
    if caso_e_eq:
        salida_cd.append({"lado": lado_e, "caso": "E", "texto": _texto_cd,
                          "rol": "underdog" if lado_e == lado_dog else "favorito",
                          "vm": vm_vis if lado_e == "visitante" else vm_loc})

    # ---------- INCLINACIÓN de cada salida publicada ----------
    # Se calcula aquí, con todo ya decidido, y no altera nada: es una lectura
    # SOBRE el informe, no un insumo de él.
    _incl = {}
    if _pic_eval is not None and fund is not None:
        _hcp = round(prom_conjunto * 2) / 2.0
        _lc = "Over" if _pic_eval["total_iab"] > _hcp else "Under"
        _hc = (min(_hcp, round(_pic_eval["total"] * 2) / 2.0) if _lc == "Over"
               else max(_hcp, round(_pic_eval["total"] * 2) / 2.0))

        def _ou(v):
            return v if v in ("Over", "Under") else None
        # CARRERAS — cuatro familias:
        #   PIC          las dos previsiones del predictor contra el hándicap
        #   FUNDAMENTOS  sesgo de totales y dirección del WHIP
        #   MERCADO      hacia dónde se mueven las cuotas de totales
        #   ENTORNO      Idx de RUN, el RUN mismo y la curva de totales
        _fams_c = [
            _fam(["Over" if _pic_eval["total_iab"] > _hc else "Under",
                  "Over" if _pic_eval["total"] > _hc else "Under"], _lc),
            _fam([_ou(fund["lean_t"]), _ou(fund["dir_whip"])], _lc),
            _fam([_ou(dir_tot)], _lc),
            _fam(["Over" if idx_over > 50 else "Under" if idx_over < 50 else None,
                  "Over" if run.startswith("Over")
                  else "Under" if run.startswith("Under") else None,
                  _ou(curva_tot)], _lc),
        ]
        # CONFIANZA DE CARRERAS — |PIC - CP|. Ver el bloque de UMB_CONF_ALTA.
        # Ya NO se penaliza el duelo asimétrico: sobre 31 partidos las 12
        # emisiones con pivote fueron 10-2 (83.3%), exactamente el promedio del
        # sistema, así que degradarlas a Baja no lo respaldaba ningún dato. La
        # asimetría se sigue viendo en la marca 🔵 del propio renglón.
        _disc_c = abs(_pic_eval["total_iab"] - prom_conjunto)
        _incl["carreras"] = {
            "nivel": ("Alta" if _disc_c < UMB_CONF_ALTA else
                      "Media" if _disc_c < UMB_J_DISC else "Baja"),
            "detalle": "disc {:.2f}".format(_disc_c),
            "a": 0, "c": 0, "pct": None, "tope": None, "motivo": None}

        def _cmp(lado, a_, b_):
            """Compara una magnitud del lado contra la del rival."""
            ri = "local" if lado == "visitante" else "visitante"
            return lado if a_ > b_ else ri if b_ > a_ else None

        def _incl_equipo(lado):
            sf = "vis" if lado == "visitante" else "loc"
            rf = "loc" if lado == "visitante" else "vis"
            _t = {"visitante": tilt_vis, "local": tilt_loc}
            _v = {"visitante": vm_vis, "local": vm_loc}
            _s = {"visitante": sc_vis, "local": sc_loc}
            _i = {"visitante": _idx_eq_vis, "local": _idx_eq_loc}
            ri = "local" if lado == "visitante" else "visitante"
            # ÍNDICES · FORMA · MERCADO · CASOS
            return [
                _fam([_cmp(lado, fund["iab_" + sf]["valor"], fund["iab_" + rf]["valor"]),
                      _cmp(lado, fund["ipen_" + sf]["valor"], fund["ipen_" + rf]["valor"]),
                      _cmp(lado, fund["iof_" + sf]["valor"], fund["iof_" + rf]["valor"])], lado),
                _fam([_cmp(lado, _t[lado], _t[ri])], lado),
                _fam([_cmp(lado, _v[lado], _v[ri]), _cmp(lado, _s[lado], _s[ri])], lado),
                _fam([_cmp(lado, _i[lado], _i[ri]),
                      fund["lean_e"] if fund["lean_e"] in ("visitante", "local") else None],
                     lado),
            ]

        def _incl_total(lado, n):
            sf = "vis" if lado == "visitante" else "loc"
            rf = "loc" if lado == "visitante" else "vis"
            pr = prom_vis if lado == "visitante" else prom_loc
            pa = prom_vis_amp if lado == "visitante" else prom_loc_amp
            S, N = "si", "no"
            # PREVISIÓN · FORMA OFENSIVA · DEBILIDAD DEL RIVAL · OFENSIVA PROPIA
            return [
                _fam([S if _pic_eval[sf] > n else N], S),
                _fam([S if pr[0] > n else N, S if pa[0] > n else N], S),
                _fam([S if fund["iab_" + rf]["valor"] < 50 else N,
                      S if fund["ipen_" + rf]["valor"] < 50 else N], S),
                _fam([S if fund["iof_" + sf]["valor"] >= 50 else N], S),
            ]

        for _c in ([salida_equipo] if salida_equipo else []) + salida_cd:
            _clave = "total" if _c["texto"].startswith(("Over", "Under")) else "resultado"
            if _clave in _incl:
                continue          # la primera salida de cada tipo manda
            if _clave == "resultado":
                # CONFIANZA DE RESULTADO — discrepancia + barrido de índices con
                # el signo del caso. Ver el bloque de UMB_CONF_ALTA.
                _ld = _c["lado"]
                _sg = 1.0 if _ld == "visitante" else -1.0
                _nidx = sum(
                    1 for _k3 in ("iab", "ipen", "iof")
                    if (fund["{}_vis".format(_k3)] and fund["{}_loc".format(_k3)]
                        and (fund["{}_vis".format(_k3)]["valor"]
                             - fund["{}_loc".format(_k3)]["valor"]) * _sg > 0))
                # K va al revés que todos: confirma cuando los índices están EN
                # CONTRA del underdog que señala.
                _conf_idx = (_nidx <= 1) if _c["caso"] == "K" else (_nidx == 3)
                _incl[_clave] = {
                    "nivel": ("Baja" if _disc_c >= UMB_J_DISC else
                              "Alta" if _conf_idx else "Media"),
                    "detalle": "{}/3 idx · disc {:.2f}".format(_nidx, _disc_c),
                    "a": _nidx, "c": 3 - _nidx, "pct": None, "tope": None,
                    "motivo": None}
            else:
                try:
                    _n = float(_c["texto"].split()[-1])
                except ValueError:
                    continue
                _incl[_clave] = inclinacion(_incl_total(_c["lado"], _n), "si")
            _incl[_clave]["salida"] = "{} [{}]".format(_c["texto"], _c["caso"])

    # Veredicto de totales: fundamentales (lean_t) vs RUN. Va ANTES de la
    # confianza, que lo consume como uno de los términos de la fuerza.
    if fund is not None:
        run_dir = ("Over" if run.startswith("Over")
                   else "Under" if run.startswith("Under") else "Sin señal")
        fund["veredicto_t"] = veredicto_totales(fund["lean_t"], run_dir)

    # Proyección externa: se analiza con el RUN ya cerrado (necesita la línea
    # final, después de guards, degrades y pivotes) y solo alimenta la confianza.
    pry = analizar_proyeccion(mercado.get("proyeccion"), run, prom_conjunto,
                              prom_conjunto_amp, sigma_uso, fund)

    confianza = confianza_run(fund, run, idx_over, idx_under, casos_run,
                              degrade_over, pivote_tilt or pivote_mercado, pry,
                              _pic_eval, prom_conjunto)
    # Sin etiqueta de caso: ya sale en la línea RUN, justo debajo.
    senal_over  = "{:.1f}".format(linea_over)
    senal_under = "{:.1f}".format(linea_under)



    return {
        "predicho": predicho,
        "fund": fund,
        "nivel_salida": nivel_salida,
        "salida_equipo": salida_equipo,
        "vm_pred": vm_pred,
        "vm_no_pred": vm_no_pred,
        "nivel_no_pred": nivel_no_pred,
        "nivel_vm_vis": nivel_vm_vis,
        "nivel_vm_loc": nivel_vm_loc,
        "var_vis": var_vis,
        "var_loc": var_loc,
        "dir_tot": dir_tot,
        "dir_tot_var": dir_tot_var,
        "tilt_vis": tilt_vis,
        "tilt_loc": tilt_loc,
        "vm_vis": vm_vis,
        "vm_loc": vm_loc,
        "sc_vis": sc_vis,
        "sc_loc": sc_loc,
        "prom_vis": prom_vis,
        "prom_loc": prom_loc,
        "prom_conjunto": prom_conjunto,
        "prom_conjunto_amp": prom_conjunto_amp,
        "prom_vis_amp": prom_vis_amp,
        "prom_loc_amp": prom_loc_amp,
        "var_car_vis": var_car_vis,
        "dsv_car_vis": dsv_car_vis,
        "var_car_loc": var_car_loc,
        "dsv_car_loc": dsv_car_loc,
        "dsv_prom": dsv_prom,
        "sigma_uso": sigma_uso,
        "sigma_vis": sigma_vis,
        "sigma_loc": sigma_loc,
        "sigma_src": sigma_src,
        "sigma_umb": U,
        "vsa": _vsa,
        "senal_over": senal_over,
        "senal_under": senal_under,
        "run": run,
        "run_prox": run_prox,
        "confianza": confianza,
        "pry": pry,
        "guard_activo": guard_activo,
        "guard_ds_activo": guard_ds_activo,
        "guard_contra_activo": guard_contra_activo,
        "guard_whip_activo": guard_whip_activo,
        "guard_dswd_activo": guard_dswd_activo,
        "guards_activos": guards_activos,
        "run_base": _run_base,
        "degrade_over": degrade_over,
        "pivote_tilt": pivote_tilt,
        "pivote_mercado": pivote_mercado,
        "rescate_under": rescate_under, "resc_checks": resc_checks,
        "piv_checks": piv_checks,
        "dg_checks": dg_checks,
        "casos_run": casos_run,
        "idx_over": idx_over,
        "idx_under": idx_under,
        "curva_vis": curva_vis,
        "curva_loc": curva_loc,
        "guard_var_over": guard_var_over,
        "guard_var_under": guard_var_under,
        "checks": {
            "A": {"visitante": checks_a_vis, "local": checks_a_loc},
            "B": {"visitante": checks_b_vis, "local": checks_b_loc},
        },
        "idx_eq_vis": _idx_eq_vis,
        "idx_eq_loc": _idx_eq_loc,
        "caso_a": caso_a,
        "caso_b": caso_b,
        "caso_a_vis": caso_a_vis,
        "caso_a_loc": caso_a_loc,
        "caso_b_vis": caso_b_vis,
        "caso_b_loc": caso_b_loc,
        "lado_fav": lado_fav,
        "lado_dog": lado_dog,
        "var_ml_fav": var_ml_fav,
        "var_ml_dog": var_ml_dog,
        "checks_c_eq": checks_c_eq,
        "checks_d_eq": checks_d_eq,
        "caso_c_eq": caso_c_eq,
        "checks_e_eq": checks_e_eq, "caso_e_eq": caso_e_eq, "lado_e": lado_e,
        "checks_f_eq": checks_f_eq, "caso_f_eq": caso_f_eq,
        "checks_g_eq": checks_g_eq, "caso_g_eq": caso_g_eq, "lado_g": lado_g,
        "checks_h_eq": checks_h_eq, "caso_h_eq": caso_h_eq,
        # PIC. Se calcula aquí, al final, para dejar constancia de que NO lo
        # consume nada de lo de arriba: es un observador, no un insumo.
        "pic": _pic_eval,
        "checks_j_eq": checks_j_eq, "caso_j_eq": caso_j_eq, "lado_j": lado_j,
        "checks_k_eq": checks_k_eq, "caso_k_eq": caso_k_eq,
        "checks_i_eq": checks_i_eq, "caso_i_eq": caso_i_eq,
        "lados_i": lados_i, "lado_i": lado_i_prox,
        "lado_bif_whip": lado_bif, "checks_bif_whip": checks_bif,
        "desercion": desercion,
        "caso_d_eq": caso_d_eq,
        "salida_cd": salida_cd,
        "inclinacion": _incl,
    }


# ============================================================
# [5] SISTEMA DE PROXIMIDADES
# ============================================================
def proximidades(r):
    """
    Para cada caso y cada lado (requisitos espejo) arma un resumen de qué faltó:
      { caso, lado, cumplido, n_faltan, faltantes:[checks que fallan] }
    Ordena por n_faltan asc (más cerca primero).
    """
    resumen = []
    for caso in ("A", "B"):
        for lado in ("local", "visitante"):   # local siempre primero
            checks = r["checks"][caso][lado]
            faltantes = [c for c in checks if not c["ok"]]
            cumplido = len(faltantes) == 0
            resumen.append({
                "caso": caso,
                "lado": lado,
                "cumplido": cumplido,
                "n_faltan": len(faltantes),
                "faltantes": faltantes,
            })
    resumen.sort(key=lambda x: (x["n_faltan"], sum(f["gap"] for f in x["faltantes"])))
    return resumen


# ============================================================
# [6] RENDER
# ============================================================
def _inclinacion_txt(r):
    """
    Texto del renglón "Inclinacion": un nivel por salida publicada. Sustituye a
    confianza/calidad/fuerza — aquellos tres medían cosas distintas, se anulaban
    entre sí por el mínimo y ninguno respondía a lo que se pregunta al leer una
    salida. Formato "Alta 3-1" = tres familias a favor, una en contra.

    Devuelve "" si ninguna salida tiene nivel; el llamante decide qué imprimir.
    Se extrajo de render() al mover el renglón a [4]: el texto es el mismo, pero
    la rejilla de [4] y la de [7] no, y el armado no debe depender de ninguna.
    """
    inc = (r.get("inclinacion") or {})
    partes = []
    for clave, etq in (("carreras", "Carreras"), ("resultado", "Resultado"),
                       ("total", "Total")):
        d = inc.get(clave)
        if not d or d["nivel"] == "N/D":
            continue
        if d.get("detalle"):
            partes.append("{} {} ({})".format(etq, d["nivel"], d["detalle"]))
        else:
            partes.append("{} {} {}-{}{}".format(
                etq, d["nivel"], d["a"], d["c"],
                " ({})".format(d["motivo"]) if d.get("motivo") else ""))
    return " · ".join(partes)


def render(equipo_visitante, equipo_local, mercado, totales, r):
    normaliza_cuotas(mercado)
    L = abrev_equipo(equipo_local)
    V = abrev_equipo(equipo_visitante)
    fu = r.get("fund")
    SEP = "-" * 51

    def _ln(lbl, val):
        return "  {:<18}: {}".format(lbl, val)

    # Par local | visitante con el separador siempre en la misma columna: el
    # bloque de mercado de [6] se lee en vertical, y con el | bailando no se
    # puede comparar de un vistazo.
    def _par(izq, der, ancho=12):
        return "{:<{w}} | {}".format(izq, der, w=ancho)

    def _bloque_equipo(lado):
        if lado == "local":
            co, cc = mercado["local_open"], mercado["local_current"]
            var, allc, ratio = r["var_loc"], mercado["local_all_cash"], mercado["local_ratio"]
            tilt, vm, prom, dsv = r["tilt_loc"], r["vm_loc"], r["prom_loc"], r["dsv_car_loc"]
            efe = fu["efe_loc"] if fu else None
            hr, br, ops, vent = (fu["hr_loc_eq"], fu["br_loc_eq"], fu["ops_loc"], fu["vent_loc"]) if fu else (0, 0, 0, 0)
            pen, lim, efe_ef = (fu["pen_loc"], fu["lim_loc"], fu["efe_ef_loc"]) if fu else (None, 0, None)
        else:
            co, cc = mercado["visitante_open"], mercado["visitante_current"]
            var, allc, ratio = r["var_vis"], mercado["visitante_all_cash"], mercado["visitante_ratio"]
            tilt, vm, prom, dsv = r["tilt_vis"], r["vm_vis"], r["prom_vis"], r["dsv_car_vis"]
            efe = fu["efe_vis"] if fu else None
            hr, br, ops, vent = (fu["hr_vis_eq"], fu["br_vis_eq"], fu["ops_vis"], fu["vent_vis"]) if fu else (0, 0, 0, 0)
            pen, lim, efe_ef = (fu["pen_vis"], fu["lim_vis"], fu["efe_ef_vis"]) if fu else (None, 0, None)
        # Cuota, variación y cash salen al final de [6], en una sola línea con
        # los dos equipos: son datos de mercado y se leen mejor enfrentados.
        print(_ln("Cuota", "{:.2f} → {:.2f}".format(co, cc)))
        print(_ln("TILT (5P)", "{:+.2f}".format(tilt)))
        print(_ln("VM", "{:.1f}".format(vm)))
        print(_ln("Carreras/part", "CF {:.2f} | CC {:.2f} | Tot {:.2f}".format(prom[0], prom[1], prom[2])))
        print(_ln("Desv. estándar σ", "{:.2f}".format(dsv)))
        if efe is not None:
            _d = fu["disp_loc"] if lado == "local" else fu["disp_vis"]
            _ipa = fu["ip_ab_loc"] if lado == "local" else fu["ip_ab_vis"]
            _lz0 = ((mercado.get("fundamentales") or {}).get("lanzadores") or {}).get(lado) or {}
            _reg = fu["reg_loc"] if lado == "local" else fu["reg_vis"]
            _fte = ("registro {}".format(_reg["n"]) if _reg
                    else "IP/G" if _lz0.get("ip") and _lz0.get("g")
                    else "{}P".format(lim) if lim else "defecto")
            print(_ln("EFE abridor", "{:.2f} ({:.1f} IP · {}) · σ curva {:.2f}".format(
                efe, _ipa, _fte, _d)))
            # Forma reciente del abridor. Se publica junto a la de temporada para
            # poder ver de un vistazo si la tarjeta y las ultimas salidas cuentan
            # la misma historia. NO entra en ningun calculo.
            if _reg:
                print(_ln("Ultimas {}".format(_reg["n"]),
                          "EFE {:.2f} · WHIP {:.3f} · HR/9 {:.2f}  ({:.1f} IP, σ cruda {:.2f})".format(
                              _reg["efe9"], _reg["whip9"], _reg["hr9"],
                              _reg["ip_total"], _reg["sigma_cruda"])))
            if pen is not None:
                print(_ln("Bullpen EFE/WHIP", "{:.2f} | {:.2f}  (K/9 {:.1f} · BB/9 {:.1f} · {} brazos, {:.0f} IP{})".format(
                    pen["era"], pen["whip"], pen["k9"], pen["bb9"], pen["n"], pen["ip"],
                    "" if pen["filtrado"] else ", sin filtrar")))
                # efe_ef es None cuando el abridor viene sin EFE (0.0): la guarda
                # de arriba no basta, porque 0.0 no es None.
                print(_ln("EFE efectiva staff",
                          "{:.2f}".format(efe_ef) if efe_ef is not None else "N/A"))
                _wef = fu["whip_ef_loc"] if lado == "local" else fu["whip_ef_vis"]
                _lz = ((mercado.get("fundamentales") or {}).get("lanzadores") or {}).get(lado) or {}
                _wab = _lz.get("whip")
                print(_ln("WHIP efectivo",
                          "{}  (abridor {})".format(
                              "{:.2f}".format(_wef) if _wef is not None else "N/A",
                              "{:.2f}".format(_wab) if _wab else "sin dato")))
            _nb = fu["n_bat_loc"] if lado == "local" else fu["n_bat_vis"]
            print(_ln("HR / BR / OPS", "{} | {} | {:.3f} ({} bat.)".format(hr, br, ops, _nb)))
            # 'Platoon ventaja' retirado: la metrica ya no se calcula.

    # --- Encabezado ---
    print("=" * 51)
    print("  MLB — {} (L)  @  {} (V)".format(L, V))
    print("=" * 51)


    # --- [1] / [2] MÉTRICAS POR EQUIPO ---
    print("[1] METRICAS: {} (LOCAL)".format(L))
    print(SEP)
    _bloque_equipo("local")
    print("[2] METRICAS: {} (VISITANTE)".format(V))
    print(SEP)
    _bloque_equipo("visitante")

    # --- [3] PROYECCIÓN (fundamentales) ---
    print("[3] PROYECCIÓN (fundamentales)")
    print(SEP)
    if fu is not None:
        # Solo los dos scores. El desglose de factores (lean_t, lean_e y sus
        # detalles) se sigue calculando y alimentando al modelo, pero ya no se
        # imprime: ocupaba media pantalla y sus conclusiones salen en [6].
        # Scores contrapuestos: +score a Over / al visitante.
        print(_ln("Score Totales", "Over {:+d} / Under {:+d}".format(fu["score_t"], -fu["score_t"])))
        print(_ln("Score Equipo", "{} {:+d} / {} {:+d}".format(L, -fu["score_e"], V, fu["score_e"])))
    else:
        print("  (sin datos de alineaciones/abridores)")

    # --- Proyección externa: CONTEXTO, no señal ---
    # Todo lo de aquí abajo sale del bloque "proyeccion" de la ficha, que es la
    # estimación de un tercero para este partido. No entra en los scores de
    # arriba ni en ningún caso; solo la línea de contraste toca la confianza.
    # Con dos equipos no hay correlación estadística que calcular: lo que se
    # imprime son RAZONES entre magnitudes proyectadas y su DISTANCIA a lo que el
    # modelo mide por su cuenta, que es lo que da contexto al leer la señal.
    _p = r.get("pry")
    if _p:
        def _n(x, f="{:.2f}"):
            return f.format(x) if x is not None else "s/d"

        print("  " + "·" * 47)
        print(_ln("Total proyectado", "{}  (L) {} (V) {}".format(
            _n(_p["total"]), _n(_p["r_loc"]), _n(_p["r_vis"]))))
        # ¿Aporta algo que el modelo no tenga ya? Si repite el conjunto corto,
        # está devolviendo la forma reciente que el propio modelo consumió.
        if _p["delta_conj"] is not None:
            print(_ln("vs Conjunto 5P", "{} / Δ {:+.2f} → {}".format(
                _n(r["prom_conjunto"]), _p["delta_conj"],
                "REDUNDANTE (repite forma reciente)" if _p["redundante"]
                else "independiente")))
        # Dónde cae el total proyectado en la dispersión real de los 10 últimos.
        if _p["z_amp"] is not None:
            print(_ln("Posición en 10P", "z {:+.2f}σ  (pm {:.2f} · σ {:.2f})".format(
                _p["z_amp"], r["prom_conjunto_amp"], r["dsv_prom"])))
        # Tráfico: el WHIP que proyecta el tercero contra el que arma el modelo
        # desde abridor + bullpen. Sirve de auditoría de captura de la ficha.
        _mod = fu["whip_ef"] if fu and fu.get("whip_ef") else None
        print(_ln("WHIP proyectado", "(L) {} (V) {} / (P) {}{}".format(
            _n(_p["whip_loc"], "{:.3f}"), _n(_p["whip_vis"], "{:.3f}"),
            _n(_p["whip_pry"], "{:.3f}"),
            "  · modelo {:.2f} Δ {:+.3f}".format(_mod, _p["d_whip"])
            if _mod and _p["d_whip"] is not None else "")))
        # Disciplina de la OFENSIVA (K/BB): cuanto más bajo, más tráfico crea el
        # bateo por vías que no dependen de conectar. Canal que el modelo no mira.
        print(_ln("Disciplina K/BB", "(L) {} (V) {}".format(
            _n(_p["kbb_loc"]), _n(_p["kbb_vis"]))))
        # Eficiencia: carreras por corredor que la ofensiva pone en base. Separa
        # "anota porque crea tráfico" de "anota porque lo convierte".
        print(_ln("R por corredor", "(L) {} (V) {}  sobre (L) {} (V) {} corr.".format(
            _n(_p["ef_loc"], "{:.3f}"), _n(_p["ef_vis"], "{:.3f}"),
            _n(_p["cor_vis"]), _n(_p["cor_loc"]))))
        # Carreras no limpias: defensa. Empujan el Over y no están modeladas.
        print(_ln("Carreras sucias", "(L) {} (V) {}".format(
            _n(_p["sucias_loc"], "{:.1f}%"), _n(_p["sucias_vis"], "{:.1f}%"))))
        # Único renglón con consecuencia: cómo cae la proyección contra la línea.
        if _p["veredicto"] in ("CONFIRMA", "CONTRADICE"):
            print(_ln("Contraste RUN", "{} {} vs {:.1f} ({:+.2f}) → fuerza {:+.1f}{}".format(
                _p["veredicto"], _p["banda"], _p["linea"], _p["brecha"], _p["puntos"],
                "  (anulada por redundante)"
                if _p["redundante"] and _p["veredicto"] == "CONFIRMA" else "")))
        elif _p["veredicto"] == "NEUTRO":
            print(_ln("Contraste RUN", "NEUTRO ({:+.2f} vs {:.1f}) → sin efecto".format(
                _p["brecha"], _p["linea"])))
        else:
            print(_ln("Contraste RUN", "N/A (RUN sin línea)"))
        for _a in _p["avisos"]:
            print(_ln("  ⚠ auditoría", _a))

    # --- [4] TOTALES ---
    print("[4] TOTALES")
    print(SEP)
    print(_ln("Carreras CONJUNTO", "corto (5P) {:.2f} | amplio (10P) {:.2f} / Δ {:+.2f}".format(
        r["prom_conjunto"], r["prom_conjunto_amp"],
        r["prom_conjunto_amp"] - r["prom_conjunto"])))
    print(_ln("Desv. estándar", "(L) {:.2f} (V) {:.2f} / (P) {:.2f}".format(
        r["dsv_car_loc"], r["dsv_car_vis"], r["dsv_prom"])))
    # Variación promedio de las dos cuotas de totales, en magnitud: es la fuerza
    # del movimiento que define la dirección (ambas se mueven en sentido opuesto,
    # así que promediar con signo las cancelaría).
    _var_dir = (abs(r["guard_var_over"]) + abs(r["guard_var_under"])) / 2.0
    print(_ln("Dirección Totales", "{} {:.2f}%".format(r["dir_tot"], _var_dir)))
    if fu is not None:
        _mv, _ml = fu["whip_m_vis"], fu["whip_m_loc"]
        print(_ln("Dirección Whip", "{}  (L) {} {} | (V) {} {}{}".format(
            fu["dir_whip"],
            fu["whip_lec_loc"], "{:.3f}".format(_ml) if _ml else "s/d",
            fu["whip_lec_vis"], "{:.3f}".format(_mv) if _mv else "s/d",
            "  → GUARD" if r["guard_whip_activo"] else "")))
    # Curva de totales: reparto de partidos contra el punto medio del propio equipo.
    # CFB — carreras A FAVOR por partido de los dos equipos, ventana 5P: la mitad
    # ofensiva del CP, de la que sale el CTP. Misma fuente y ventana que el CP.
    _cfb_val = round(r["prom_vis"][0] + r["prom_loc"][0], 2)
    _cv, _cl = r["curva_vis"], r["curva_loc"]
    print(_ln("Curva Totales", "pm {:.2f} — (L) {} {}/{} | (V) {} {}/{}{}".format(
        _cl["mid"],
        _cl["veredicto"], _cl["overs"], _cl["n"],
        _cv["veredicto"], _cv["overs"], _cv["n"],
        "  → CONTRADICCIÓN" if r["guard_contra_activo"] else "")))
    if fu is not None:
        _hr_prom = fu["hr_prom"]
        _dyn = {"Over": "Pro-hit", "Under": "Anti-Hit"}.get(fu["lean_t"], fu["lean_t"])
        print(_ln("Cara a cara", _dyn))
        print(_ln("EFE abridor", "(L) {:.2f} (V) {:.2f} / (P) {:.2f}".format(
            fu["efe_loc"], fu["efe_vis"], fu["efe_prom"])))
        # Oscilación por abridor: qué dice su curva sobre su propia EFE. El
        # veredicto agregado del partido sale en [6]; aquí va el detalle por lado.
        for _et, _c in ((L, fu["osc_loc"]), (V, fu["osc_vis"])):
            print(_ln("  {}".format(_et), _c["salida"] if _c else "N/A"))
        if fu["efe_ef"] is not None:
            print(_ln("EFE efectiva", "(L) {:.2f} (V) {:.2f} / (P) {:.2f}".format(
                fu["efe_ef_loc"], fu["efe_ef_vis"], fu["efe_ef"])))
            # Un lado puede no tener bullpen (ficha sin esa tabla). Todo el
            # modelo lo soporta —_agg_bullpen devuelve None y los consumidores
            # lo comprueban—, así que esta línea tampoco puede asumir los dos.
            _pl, _pv = fu["pen_loc"], fu["pen_vis"]
            print(_ln("Bullpen", "(L) {} (V) {} / WHIP {} en ~{:.1f} IP".format(
                "{:.2f}".format(_pl["era"]) if _pl else "s/d",
                "{:.2f}".format(_pv["era"]) if _pv else "s/d",
                "{:.2f}".format(fu["pen_whip_prom"]) if fu["pen_whip_prom"] else "s/d",
                fu["rel_total"] or 0.0)))
        print(_ln("Home Run", "(L) {} (V) {} / (P) {:.1f}".format(
            fu["hr_loc_eq"], fu["hr_vis_eq"], _hr_prom)))
    else:
        print(_ln("Cara a cara", "N/A"))

    # INCLINACIÓN — vive aquí, en [4] TOTALES, y no al final de [7]. Un nivel por
    # salida publicada: "Alta 3-1" = tres familias a favor, una en contra.
    # Se imprime con la rejilla de [4] (etiqueta 18, sangría 2), no con la de [7].
    # La vieja confianza se sigue calculando y vive en r["confianza"]; solo deja
    # de imprimirse.
    print(_ln("Inclinacion", _inclinacion_txt(r) or "N/A"))

    # --- Cálculos para PROXIMIDADES y CONCLUSIONES ---
    def _nombre(lado):
        return L if lado == "local" else V

    algun_caso_ab = r["caso_a"] or r["caso_b"]

    # Salidas organizadas por LADO, no por rol. "Equipo" (el predicho) y "Rival"
    # pueden caer cualquiera de los dos en local o visitante — de hecho varían de
    # partido a partido — así que para repartir las salidas por columna hay que
    # usar su campo "lado", no renombrar las etiquetas.
    # ✅ marca las salidas APROBADAS, las que constituyen apuesta. Nunca acompaña a
    # un "Sin señal", ni a una señal anulada por un guard.
    def _linea_lado(lado):
        se = r["salida_equipo"]
        partes = []
        # El VM de cada salida se sigue calculando y sigue gobernando los
        # triggers; solo se retira de esta línea. Vive en r["salida_equipo"]["vm"]
        # y en cada entrada de r["salida_cd"].
        # ACUMULACIÓN DE CASOS. Dos casos distintos pueden llegar a la MISMA
        # salida sobre el MISMO lado —G e I emiten los dos "Over 4.5", C y E los
        # dos "Over 3.5"—. Repetir la salida entera una vez por caso alargaba la
        # línea sin añadir nada: lo que cambia es la etiqueta, no la apuesta. Se
        # imprime una sola vez con las etiquetas encadenadas, "Over 4.5 [G][I]",
        # que además deja ver de un vistazo cuántos casos la respaldan. El orden
        # de aparición en salida_cd se conserva.
        # La salida A/B va PRIMERO en la lista: es la del caso predicho, y así
        # conserva la cabecera de la línea que ya tenía.
        # "solo_medir" lo pone el caso K sobre el dog VISITANTE (ver
        # K_SOLO_LOCAL): sigue disparando y calculandose, pero no ocupa celda.
        # Aparece en "Casos sin publicar", que es donde se le puede seguir la
        # pista sin apostarlo.
        _todas = ([se] if se and se["lado"] == lado else []) + \
                 [c for c in (r.get("salida_cd") or [])
                  if c["lado"] == lado and not c.get("solo_medir")]
        _acum = []
        for c in _todas:
            for prev in _acum:
                if prev["texto"] == c["texto"]:
                    prev["casos"].append(c["caso"])
                    # Si un caso VALIDADO coincide con una sonda en la misma
                    # salida, la línea deja de ser sonda: hay señal real detrás.
                    prev["sonda"] = prev["sonda"] and bool(c.get("sonda"))
                    break
            else:
                _acum.append({"texto": c["texto"], "casos": [c["caso"]],
                              "sonda": bool(c.get("sonda"))})
        for a in _acum:
            # GANADOR o TOTAL. Se decide por la forma de la salida, no por el
            # caso que la emite: un mismo caso puede emitir de los dos tipos
            # según el RUN (C y D emiten "Over 3.5" con RUN Over, y "ML" o
            # "HA +1.5" sin él). Mezclarlas en un renglón obligaba a leer el
            # texto de cada una para saber a qué mercado apuntaba.
            #   GANADOR -> ML, HA ±X.Y     TOTAL -> Over/Under X.Y
            if a["texto"].startswith(("Over", "Under")):
                a["tipo"] = "total"
            else:
                a["tipo"] = "ganador"
            # Las SONDAS (J, K) llevan 🔬 en vez de ✅: no son señal aprobada del
            # modelo, son hipótesis en prueba. Que se distingan de un vistazo es
            # lo único que impide que dentro de tres meses se lean como iguales.
            # "ML" se imprime como "Gana": en el renglón "Resultado" es lo que
            # significa, y ahorra traducir la jerga al leer el informe.
            _txt = "Gana" if a["texto"] == "ML" else a["texto"]
            a["txt"] = "{} {} {}".format(
                _txt, "".join("[{}]".format(k) for k in a["casos"]), OK_MARCA)
        # Sin el nombre del equipo: la cabecera "Equipo" de [7] ya dice qué
        # columna es cuál. Las salidas concurrentes del MISMO tipo se separan
        # con · para no chocar con el | que divide local de visitante.
        for _t in ("ganador", "total"):
            _p = [a["txt"] for a in _acum if a["tipo"] == _t]
            partes.append(" · ".join(_p) if _p else "Sin señal")
        return partes

    _gan_loc, _tot_loc = _linea_lado("local")
    _gan_vis, _tot_vis = _linea_lado("visitante")

    base_over = base_under = False
    if fu is not None:
        _lean = fu["lean_t"]
        _score_abs = abs(fu["score_e"])
        rival_favor_vis = max(0, -fu["score_e"])
        rival_favor_loc = max(0,  fu["score_e"])
        vm_v, vm_l = r["vm_vis"], r["vm_loc"]
        over_vm  = (vm_v > 60 and rival_favor_vis < 2) or (vm_l > 60 and rival_favor_loc < 2)
        under_vm = (vm_v >= 60 and rival_favor_vis >= 2) or (vm_l >= 60 and rival_favor_loc >= 2)
        base_over  = (r["dir_tot"] == "Over" and _lean == "Over" and over_vm)
        base_under = (r["dir_tot"] == "Under" and _lean == "Under"
                      and (under_vm or _score_abs <= 1))
    base_str = "Abierto" if base_over else "Cerrado" if base_under else "Neutra"

    # --- [5] PROXIMIDADES (equipo + RUN, unificadas) ---
    print("[5] PROXIMIDADES")
    print(SEP)
    # Si un guard canceló la señal, se muestra QUÉ se canceló: sin esto el print
    # solo dice "Sin señal (Guard X)" y se pierde el caso que llegó a aprobarse.
    if r["guards_activos"]:
        print(_ln("RUN preliminar", "{}  → anulado por Guard {}".format(
            r["run_base"], "/".join(r["guards_activos"]))))
    # Solo se listan los casos a UN trigger de activarse. Los que fallan por dos
    # o más no son accionables, y los que ya dispararon salen en conclusiones.
    # Entran TODOS los casos evaluados: equipo A-G, RUN A-L y el rescate.
    _algo = False

    def _prox(etq, pares, lado=None):
        """pares = [(nombre_trigger, ok)]. Imprime si falta exactamente uno."""
        faltan = [n for n, ok in pares if not ok]
        if len(faltan) != 1:
            return False
        estado = " ".join("✓" if ok else "✗" for _, ok in pares)
        suf = " {}".format(L if lado == "local" else V) if lado else ""
        print("  {}{} [{}] — falta: {}".format(etq, suf, estado, faltan[0]))
        return True

    # --- casos de EQUIPO ---
    for pp in proximidades(r):
        checks = r["checks"][pp["caso"]][pp["lado"]]
        _algo |= _prox("Equipo {}".format(pp["caso"]),
                       [(c["nombre"], c["ok"]) for c in checks], pp["lado"])
    for _caso, _lado in (("C", r.get("lado_fav")), ("D", r.get("lado_dog")),
                         ("E", (r.get("desercion") or {}).get("abandonado")),
                         ("F", r.get("lado_fav")),
                         ("G", r.get("lado_g")),
                         ("H", r.get("lado_dog")),
                         ("I", r.get("lado_i")),
                         ("J", r.get("lado_j")), ("K", r.get("lado_dog"))):
        checks = r.get("checks_{}_eq".format(_caso.lower()))
        if checks:
            _algo |= _prox("Equipo {}".format(_caso),
                           [(c["nombre"], c["ok"]) for c in checks], _lado)

    # --- casos de RUN ---
    for nombre, checks in (r.get("run_prox") or []):
        _algo |= _prox("RUN {}".format(nombre), checks)

    # --- rescate Under ---
    if r.get("resc_checks"):
        _algo |= _prox("Rescate Under", r["resc_checks"])

    if not _algo:
        print("  (ningún caso a un trigger de activarse)")
    # Idx — índice homologado de triggers, normalizado a 100 entre los dos lados:
    # reparte el peso de la evidencia de TODOS los casos de RUN (A..H y J; I no,
    # que se deriva de él). 50/50 es equilibrio; Under es 100 − Over, así que la
    # suma cierra siempre en 100. Sale SIEMPRE, haya o no proximidades que listar.
    print(_ln("Idx RUN", "Over {} | Under {}".format(r["idx_over"], r["idx_under"])))
    # Local primero, como el resto del print: encabezado, [4] y conclusiones.
    print(_ln("Idx Equipo", "{} {} | {} {}".format(
        L, r["idx_eq_loc"], V, r["idx_eq_vis"])))
    # Contador de triggers: aprobados/posibles por lado, sumando todos los casos
    # de RUN (A..H). Sale siempre que haya casos evaluados, con señal o sin ella.

    # CASOS SIN PUBLICAR — los que dispararon y NO se están apostando.
    # POR QUÉ AQUÍ Y NO EN [7]. Estuvo un tiempo en conclusiones y ahí estorba:
    # [7] es lo apostable, y esto es justo lo contrario. [5] ya es la sección de
    # lo que no llegó a salir —las proximidades son casos a un trigger de
    # activarse— así que un caso que disparó y se quedó fuera pertenece al mismo
    # sitio.
    # POR QUÉ NO SE BORRA. Es la única forma de PUNTUAR los casos A, B, G, I y W:
    # emiten totales de EQUIPO, ese renglón se retiró del informe por ir 5/9, y
    # sin esta línea disparan 20 veces sin dejar rastro en ningún sitio. Medirlos
    # es lo que permitirá decidir si alguno merece volver.
    # LAS TRES RAZONES por las que un caso acaba aquí, y se distinguen mirando la
    # celda de "Resultado" de ese lado:
    #   · total de equipo -> no hay renglón donde publicarlo (19 de 42)
    #   · lo retiró un filtro -> el motivo sale en la celda ("IOF 50.9 < 52", …)
    #   · otra salida ocupa la celda -> dos casos sobre el mismo equipo
    # NO ES APOSTABLE. Ninguna de las tres razones deja una apuesta viva.
    _sinpub = {"local": [], "visitante": []}
    _sp = r.get("salida_equipo")
    if _sp:
        _sinpub[_sp["lado"]].append((_sp.get("caso") or "AB", _sp.get("texto")))
    for _c in (r.get("salida_cd") or []):
        _sinpub[_c["lado"]].append((_c["caso"], _c.get("texto")))

    # --- [6] DEFINICIONES DE MODELO ---
    # El Rango se calcula AQUÍ, antes de [6], porque el renglón CPA sale del
    # mismo dict y [6] se imprime antes que [7]. Su consumidor principal sigue
    # siendo [7] (renglón "Carreras" y alarma), que lo reutiliza sin recalcular.
    _r9 = rango9((mercado.get("fundamentales") or {}).get("lanzadores"))
    DBL = "=" * 51
    print(DBL)
    print("[6] DEFINICIONES DE MODELO {} (L)  @  {} (V)".format(L, V))
    print(DBL)

    # [6] comparte rejilla con [7]: sin sangría y con la columna izquierda de 6,
    # el separador "|" cae en la misma posición en las dos secciones y el informe
    # se puede leer en vertical. La etiqueta se queda en 18 porque aquí hay
    # nombres largos ("Desercion fanatica", "Carreras prom (5P)").
    # EXCEPCIÓN: ML esp/real y Spread esp/real llevan valores de 10 caracteres
    # ("75.0/81.0%") y desbordan esos 6, así que su "|" queda cuatro columnas a
    # la derecha. No hay forma de alinearlas sin recortar el dato.
    def _ln6(lbl, val):
        return "{:<18}: {}".format(lbl, val)

    def _par6(izq, der, ancho=6):
        return "{:<{w}} | {}".format(izq, der, w=ancho)
    _cv, _cl = r["curva_vis"], r["curva_loc"]
    _curva = curva_totales_combinada(_cv["veredicto"], _cl["veredicto"])
    if fu is not None:
        print(_ln6("EFE efectiva", "{:.2f}".format(fu["efe_ef"]) if fu["efe_ef"] is not None else "N/A"))
        print(_ln6("Oscilacion EFE", fu["osc_partido"] or "N/A"))
        print(_ln6("WHIP efectiva", "{:.2f}".format(fu["whip_ef"]) if fu["whip_ef"] is not None else "N/A"))
        print(_ln6("OPS prom", "{:.3f}".format(fu["ops_glob"])))
        print(_ln6("HR prom", "{:.1f}".format(fu["hr_prom"])))
        print(_ln6("BR prom", "{:.1f}".format(fu["br_prom"])))
    else:
        for _e in ("EFE efectiva", "WHIP efectiva", "OPS prom", "HR prom"):
            print(_ln6(_e, "N/A"))
    # Las dos sigmas, con la marca de cual manda. Desde el reemplazo, la (A) es
    # la que gobierna TODOS los consumidores y la (P) se queda como contraste
    # —la brecha entre ambas sigue siendo el dato legible—, salvo en las fichas
    # sin marcadores en ultimas9, donde la (A) no existe y manda la (P).
    _rige_a = r.get("sigma_src") == "A"
    print(_ln6("Desv. Estandar (P)", "{:.2f}{}".format(
        r["dsv_prom"], "" if _rige_a else "   <- EN USO (sin sigma A)")))
    # VSA — Desv. Estandar (A): la misma cuenta que la linea de arriba pero sobre
    # las 'ultimas9' de los dos abridores, no sobre los ultimos partidos de los
    # equipos. Va pegada a la (P) porque solo se leen enfrentadas: la brecha
    # entre las dos es el dato (equipo estable con abridor volatil, o al reves).
    # Contexto puro: no entra en lineas, guardas ni RUN.
    _vsa = varianza_abridores((mercado.get("fundamentales") or {}).get("lanzadores"))
    if _vsa["dsv_prom"] is not None:
        print(_ln6("Desv. Estandar (A)", "{:.2f}  (V {:.2f}/n{} · L {:.2f}/n{}){}".format(
            _vsa["dsv_prom"], _vsa["dsv_vis"], _vsa["n_vis"],
            _vsa["dsv_loc"], _vsa["n_loc"], "   <- EN USO" if _rige_a else "")))
    else:
        # Un lado puede tener muestra y el otro no; se publica el que hay.
        _lado_ok = ("V {:.2f}/n{}".format(_vsa["dsv_vis"], _vsa["n_vis"])
                    if _vsa["dsv_vis"] is not None else
                    "L {:.2f}/n{}".format(_vsa["dsv_loc"], _vsa["n_loc"])
                    if _vsa["dsv_loc"] is not None else None)
        print(_ln6("Desv. Estandar (A)", "N/A ({}){}".format(
            _vsa["motivo"] or "sin marcadores en ultimas9",
            "  ·  " + _lado_ok if _lado_ok else "")))
    print(_ln6("Carreras prom (5P)", "{:.2f}".format(r["prom_conjunto"])))
    # CPA — Carreras Promedio segun Abridor. Contexto, no prevision: ver el bloque
    # de constantes CPA_*. Va pegado al CP porque son las dos medias de carreras
    # del informe y se leen enfrentadas: el CP promedia los ultimos 5 partidos del
    # equipo sin mirar quien lanzaba, el CPA solo las salidas del abridor de hoy.
    # El reparto por lado NO se publica: por separado no ordena (r = 0.21).
    if _r9 is not None and _r9.get("cpa") is not None:
        print(_ln6("CPA (abridores)", "{:.2f}  (sesgo medido +{:.2f} sobre el total real)".format(
            _r9["cpa"], CPA_SESGO)))
        # CPFA y CTP salen del mismo registro. El CPFA se publica SOLO como
        # pieza del CTP: por si solo no tiene relacion con el total (r = -0.05)
        # y no debe leerse como una prevision de nada. El CTP si: es el total
        # medio de los partidos que han lanzado estos dos abridores.
        _ctp_val = round((_r9["cpa"] + _cfb_val) / 2.0, 2)
        print(_ln6("CPFA (a favor)", "{:.2f}  (sin relacion con el total por si solo)".format(
            _r9["cpfa"])))
        # CTP = (CPA + CFB)/2. MEZCLA DOS VENTANAS a propósito: el CPA son las
        # 9 salidas del abridor de hoy, el CFB los ultimos 5 partidos de cada
        # equipo (la misma ventana del CP, su mitad ofensiva). No es el "total
        # medio de las salidas" de nadie; es media de pitcheo reciente del
        # abridor y ofensiva reciente del equipo.
        print(_ln6("CTP (compuesto)", "{:.2f}  (CPA+CFB)/2 · CFB {:.2f}".format(
            _ctp_val, _cfb_val)))
    else:
        print(_ln6("CPA (abridores)", "N/A ({})".format(
            (_r9 or {}).get("motivo") or "sin registro de abridores")))
    print(_ln6("Direccion Totales", "{} {:.2f}%".format(r["dir_tot"], r["dir_tot_var"])))
    print(_ln6("Direccion WHIP", fu["dir_whip"] if fu is not None else "N/A"))
    print(_ln6("Curva totales", _curva))
    # Forma reciente de los dos abridores, del registro de ultimas salidas.
    # Publicadas para seguimiento: ningun trigger las consume todavia.
    if fu is not None and (fu["efe9_loc"] is not None or fu["efe9_vis"] is not None):
        print(_ln6("EFE ultimas {}".format(REG_N), _par6(
            "{:.2f}".format(fu["efe9_loc"]) if fu["efe9_loc"] is not None else "N/A",
            "{:.2f}".format(fu["efe9_vis"]) if fu["efe9_vis"] is not None else "N/A")))
        print(_ln6("HR/9 abridor", _par6(
            "{:.2f}".format(fu["hr9_loc"]) if fu["hr9_loc"] is not None else "N/A",
            "{:.2f}".format(fu["hr9_vis"]) if fu["hr9_vis"] is not None else "N/A")))
    # Brecha ERA − FIP por abridor: positiva = su ERA está peor que su
    # rendimiento real (defensa o secuencia en contra) y debería bajar.
    if fu is not None and (fu["brecha_fip_loc"] is not None
                           or fu["brecha_fip_vis"] is not None):
        print(_ln6("Brecha FIP", _par6(
            "{:+.2f}".format(fu["brecha_fip_loc"]) if fu["brecha_fip_loc"] is not None else "N/A",
            "{:+.2f}".format(fu["brecha_fip_vis"]) if fu["brecha_fip_vis"] is not None else "N/A")))
    # Campos de la tarjeta de temporada que el modelo YA consume pero que hasta
    # ahora no se veían. QS% es el más importante: gobierna un trigger real
    # (UMB_QS_SUPRIME) que aparece en [5] como "QS% >= 58" sin que se pudiera
    # comprobar a qué distancia estaba. FIP e IP dan el contexto de la brecha de
    # arriba: la misma brecha sobre 40 entradas o sobre 140 no vale lo mismo.
    if fu is not None:
        def _p2(a, b, f="{:.2f}"):
            return _par6(f.format(a) if a is not None else "N/A",
                        f.format(b) if b is not None else "N/A")

        if fu["qs_pct_loc"] is not None or fu["qs_pct_vis"] is not None:
            print(_ln6("QS% abridor",
                      _p2(fu["qs_pct_loc"], fu["qs_pct_vis"], "{:.1f}%")))
        if fu["whip9_loc"] is not None or fu["whip9_vis"] is not None:
            print(_ln6("WHIP ultimas {}".format(REG_N),
                      _p2(fu["whip9_loc"], fu["whip9_vis"], "{:.3f}")))
        if fu["fip_loc"] is not None or fu["fip_vis"] is not None:
            print(_ln6("FIP temporada", _p2(fu["fip_loc"], fu["fip_vis"])))
        if fu["ip_temp_loc"] is not None or fu["ip_temp_vis"] is not None:
            print(_ln6("IP temporada", _p2(fu["ip_temp_loc"], fu["ip_temp_vis"], "{:.1f}")))
        # Parte de lesión: solo se imprime si lo hay. Penaliza la confianza
        # (PEN_LESION) y hasta ahora esa penalización aparecía sin su causa.
        if fu["estado_loc"] or fu["estado_vis"]:
            print(_ln6("Parte de lesion", _par6(fu["estado_loc"] or "—",
                                              fu["estado_vis"] or "—")))
    # Cash de cada mercado y variación de las cuotas ML. Local a la izquierda del
    # separador y visitante a la derecha, igual que en las dos líneas de esp/real
    # de arriba: solo la línea de deserción se ordena por la dinámica detectada.
    # El signo de Variación es el de la propia cuota: + si se alargó (sale
    # dinero), − si se acortó (entra dinero).
    def _pct(x):
        return "{:.1f}%".format(x) if x is not None else "N/A"

    print(_ln6("ML Cash", _par6(_pct(mercado["local_all_cash"]),
                              _pct(mercado["visitante_all_cash"]))))
    print(_ln6("Spread Cash", _par6(_pct(mercado.get("local_spread_cash")),
                                  _pct(mercado.get("visitante_spread_cash")))))
    print(_ln6("Variación", _par6("{:+.2f}%".format(r["var_loc"]),
                                "{:+.2f}%".format(r["var_vis"]))))
    # Deserción fanática: adónde va el público que no explican precio, marca y
    # forma. Dato de mercado, sin lectura de señal. Se imprime en DOS TRAMOS:
    # las dos líneas de esperado/real son columnas de mercado y acompañan a ML
    # Cash / Spread Cash / Variación; el veredicto en prosa cierra la sección.
    _des = desercion_publico(mercado, V, L, r["tilt_vis"], r["tilt_loc"])
    _rec = _aba = None
    if _des is not None and _des["receptor"] is not None:
        _rec = L if _des["receptor"] == "local" else V
        _aba = L if _des["abandonado"] == "local" else V
        print(_ln6("ML esp/real", _par6(
            "{:.1f}/{:.1f}%".format(_des["esperado_loc"], _des["real_loc"]),
            "{:.1f}/{:.1f}%".format(_des["esperado_vis"], _des["real_vis"]))))
        if _des["esperado_spr_vis"] is not None:
            print(_ln6("Spread esp/real", _par6(
                "{:.1f}/{:.1f}%".format(100.0 - _des["esperado_spr_vis"], _des["real_spr_loc"]),
                "{:.1f}/{:.1f}%".format(_des["esperado_spr_vis"], _des["real_spr_vis"]))))
    # Cierre de [6]: las tres líneas del veredicto de deserción, las últimas.
    if _des is None:
        print(_ln6("Desercion fanatica", "N/A (falta ALL PUBLIC, cuota ML o FPI)"))
    elif _des["receptor"] is None:
        print(_ln6("Desercion fanatica", "sin desercion apreciable (residuo {:+.1f})".format(
            _des["residuo"])))
    else:
        print(_ln6("Desercion fanatica", "{} -> {}".format(_aba, _rec)))
        # Dos escalas del mismo movimiento: la del mercado (puntos que cambiaron
        # de sitio) y la del equipo abandonado (fracción de los suyos que se fue).
        print(_ln6("Desplazamiento", "{:.1f}% del mercado".format(_des["desplazamiento"])))
        print(_ln6("Desercion de base", "{:.1f}% de {}".format(_des["desercion"], _aba)))
    # RUN/MODELO — el RUN COMPLETO: lado, línea y tokens de caso. Vive aquí
    # porque el renglón de [7] ya solo lleva números, y la lectura del modelo
    # tenía que seguir viéndose entera en alguna parte. Es lo que permite saber
    # si el modelo coincide o choca con la dirección del PIC. Va el ÚLTIMO de
    # [6]: es la conclusión de todo lo que la sección acaba de exponer.
    # LOS TRES ÍNDICES, Y SOLO AQUÍ. [6] es el bloque de DEFINICIONES DE MODELO
    # —donde vive cada magnitud cruda que alimenta los casos— y estos tres son
    # magnitudes, no conclusiones: el IAB entra en el PIC, el IPEN en la EFE
    # efectiva y el IOF en el filtro del canal Gana. Antes se imprimían además en
    # [7], duplicando el mismo valor en dos secciones; esa copia se retiró.
    # Escala 0-100: 50 = mediano del conjunto, más alto mejor. El valor impreso
    # YA lleva aplicado el encogimiento por fiabilidad; el desglose sigue en
    # fu["<idx>_*"]["encoge"] y ["bruto"] para quien lo necesite.
    # Orden: primero los dos de pitcheo, que cubren las mismas nueve entradas
    # repartidas, y la ofensiva al final.
    for _e6, _c6 in (("IAB abridor", "iab"), ("IPEN bullpen", "ipen"),
                     ("IOF ofensiva", "iof")):
        _d6l = fu["{}_loc".format(_c6)] if fu is not None else None
        _d6v = fu["{}_vis".format(_c6)] if fu is not None else None
        if _d6l or _d6v:
            _f6 = lambda d: ("{:.1f} {}".format(d["valor"], d["nivel"])
                             if d else "N/A")
            # ancho 11 y no el 6 por defecto: "N/A" y "52.4 Medio" miden muy
            # distinto, y con el ancho corto el | de estos tres renglones bailaba
            # entre ellos. Once cubre el texto más largo ("100.0 Medio").
            print(_ln6(_e6, _par6(_f6(_d6l), _f6(_d6v), 11)))

    # CAB — carreras previstas de cada abridor en SU salida. Va detras de los
    # tres indices porque es la traduccion de todo lo anterior a la escala del
    # marcador: los indices ordenan, esta cifra se puede leer contra una linea.
    # Tres renglones y no uno porque las tres cosas se necesitan juntas: la TASA
    # (que es lo que clasifica, y no depende de cuanto dure), las CARRERAS de la
    # salida con su rango, y el STAFF completo a nueve entradas.
    _cabl, _cabv = ((fu or {}).get("cab_loc"), (fu or {}).get("cab_vis"))
    if _cabl or _cabv:
        _ft = lambda d: ("{:.2f} {}".format(d["tasa"], d["nivel"]) if d else "N/A")
        _fe = lambda d: ("{:.1f} en {:.1f} IP".format(d["total"], d["ip"])
                         if d else "N/A")
        _fr = lambda d: ("{:.1f}-{:.1f}".format(*d["rango"]) if d else "N/A")
        print(_ln6("CAB tasa/9", _par6(_ft(_cabl), _ft(_cabv), 11)))
        print(_ln6("CAB salida", _par6(_fe(_cabl), _fe(_cabv), 11)))
        print(_ln6("CAB rango", _par6(_fr(_cabl), _fr(_cabv), 11)))
        _stl, _stv = ((fu or {}).get("cab_staff_loc"), (fu or {}).get("cab_staff_vis"))
        if _stl is not None or _stv is not None:
            _fs = lambda x: ("{:.1f}".format(x) if x is not None else "N/A")
            print(_ln6("CAB staff 9", _par6(_fs(_stl), _fs(_stv), 11)))
        # Las guardas de valores extremos se imprimen SOLO cuando disparan: son
        # la parte del calculo que contradice al promedio ponderado, y una linea
        # rota que cambia la lectura tiene que verse, no quedarse en el dict.
        for _et6, _cb6 in (("local", _cabl), ("visitante", _cabv)):
            if _cb6 and _cb6.get("forzado"):
                print(_ln6("  aviso " + _et6[:3], _cb6["forzado"]))

    # [6] NO CIERRA AQUI. El renglon "Carreras" pasa a imprimirse debajo de
    # RUN/Modelo, y su texto se calcula dentro de [7] —depende del pivote, de la
    # Alineacion y de la cadena de filtros entera—. Para no reordenar ese
    # calculo se BUFFERIZA [7] completo y se vuelca despues de Carreras.
    _run_txt6 = _ln6("RUN/Modelo", r["run"])
    _buf7 = io.StringIO()
    _stdout_real = sys.stdout
    sys.stdout = _buf7

    # --- [7] CONCLUSIONES ---
    # Todo el bloque se lee en DOS COLUMNAS, local a la izquierda y visitante a
    # la derecha, con el separador siempre en la misma posición. La cabecera
    # "Equipo" fija esa convención para las cuatro líneas de pares que siguen.
    print("[7] CONCLUSIONES")
    print(SEP)

    # [7] tiene su propia rejilla: los ":" van cuatro columnas a la izquierda de
    # donde caen en el resto del informe. Se consigue por dos vías, porque solo
    # con el ancho no llegaba: la etiqueta baja de 18 a 12 —el mínimo posible,
    # porque "IPEN bullpen" mide exactamente 12— y se retira la sangría de dos
    # espacios que llevan las demás secciones.
    def _ln(lbl, val):
        # 14 y no 12: "Security Under" son 14 caracteres y con el ancho anterior
        # ese renglón salía descolgado de los demás. Los dos puntos de todo el
        # bloque tienen que caer en la misma columna o la lista deja de leerse
        # como lista.
        return "{:<14}: {}".format(lbl, val)

    # PIVOTE DE ASIMETRÍA — se resuelve aquí arriba, antes de imprimir nada,
    # porque no solo afecta al renglón "Carreras" donde se publica: cuando se
    # activa, ARRASTRA los totales de equipo. Ver el bloque de "Carreras" más
    # abajo para el criterio.
    _pic = r.get("pic")
    _cp = r["prom_conjunto"]
    _dir = _hcap = _linea_mkt = None
    _pivot_asim = False
    # Alineación del pick contra la banda. Se rellena dentro del bloque de
    # "Carreras" —necesita el lado YA pivotado y la línea ya resuelta— y se
    # consume dos veces: en el filtro de ese mismo bloque y en su propio renglón,
    # que se imprime fuera. None = no hay pick que alinear.
    _alin = None
    if _pic:
        # DIRECCIÓN DEL RENGLÓN "Carreras". La comparación es RELATIVA (contra el
        # CP) y no contra la línea: ver el bloque de UMB_CONF_ALTA. Qué lectura
        # la fija lo decide CPA_DIRECCION_MODO; por defecto, el PIC de siempre.
        _dir_pic = "Over" if _pic["total_iab"] > _cp else "Under"
        _cpa_val = (_r9 or {}).get("cpa")
        _ctp_val = None if _cpa_val is None else round((_cpa_val + _cfb_val) / 2.0, 2)
        _dir_cpa = None if _cpa_val is None else ("Over" if _cpa_val > _cp else "Under")
        _osc = (fu or {}).get("osc_partido")
        # La dirección del CPA exige equipos volátiles: ver CPA_DIR_SIGMA_MIN.
        _sd_ok = (r.get("sigma_uso") is not None
                  and r["sigma_uso"] >= r["sigma_umb"]["cpa_dir"])
        if CPA_DIRECCION_MODO == "cpa" and _dir_cpa is not None and _sd_ok:
            _dir = _dir_cpa
        elif (CPA_DIRECCION_MODO == "regimen" and _osc == "Alta" and _sd_ok
              and _dir_cpa is not None):
            _dir = _dir_cpa
        elif CPA_DIRECCION_MODO == "regimen_ctp" and _osc == "Alta" and _ctp_val:
            _dir = "Over" if _ctp_val > _cp else "Under"
        else:
            _dir = _dir_pic
        # LÍNEA DE MERCADO si la ficha la trae en main_line["linea"]. Es la única
        # contra la que se puede apostar, así que es la que se publica. La regla C
        # queda de respaldo para fichas sin línea capturada.
        # El 0.0 es el VALOR POR DEFECTO de la extracción, no una línea: la
        # directriz obliga al extractor a emitir 'linea': 0.0 siempre, porque el
        # dato lo rellena el operador a mano después. Una ficha sin rellenar tiene
        # que caer a la regla C, así que el cero se trata como ausencia. Sin esto
        # el renglón publicaba "Under 0.0" en toda ficha recién extraída.
        try:
            _linea_mkt = float((totales or {}).get("linea"))
        except (TypeError, ValueError):
            _linea_mkt = None
        if _linea_mkt is not None and _linea_mkt <= 0:
            _linea_mkt = None
        if _linea_mkt is not None:
            _hcap = _linea_mkt
        else:
            _hcap_cp = round(_cp * 2) / 2.0
            _hcap_ief = round(_pic["total"] * 2) / 2.0
            _hcap = (min(_hcap_cp, _hcap_ief) if _dir == "Over"
                     else max(_hcap_cp, _hcap_ief))
        # El pivote lo dispara LA ASIMETRÍA, no el lado: con los abridores
        # descompensados el promedio no representa al partido y la lectura
        # utilizable es siempre la baja. Si el lado nativo era Over se VOLTEA a
        # Under; si ya era Under (caso N) el lado no se toca y el pivote solo
        # cambia la marca — pero cuenta como pivote a todos los efectos, incluida
        # la cancelación de los totales de equipo.
        _pivot_asim = bool(_pic["asimetrico"])
        # LADO DEFINITIVO, ALINEACIÓN Y FILTRO — se resuelven AQUÍ y no en el
        # bloque de "Carreras" porque ahora los consume también el renglón
        # "Resultado", que se imprime bastante antes. El volteo se guarda aparte:
        # la marca 🔵(p) solo se pone cuando hubo volteo REAL de Over a Under.
        _volteo = _dir == "Over" and _pivot_asim
        if _pivot_asim:
            _dir = "Under"
        _alin = alineacion_rango(_pic["banda"], _hcap, _dir)
        _sd_cj = r.get("sigma_uso")
        _car_filtrada = bool(
            (_alin is not None and _alin["nivel"] == "Baja"
             and _sd_cj is not None and _sd_cj < r["sigma_umb"]["alin"])
            or (ALIN_FILTRO_PIVOTE_ALTA and _pivot_asim
                and _alin is not None and _alin["nivel"] == "Alta"))
    else:
        _volteo = False
        _car_filtrada = True   # sin PIC no hay dirección que publicar ni convertir

    # ------------------------------------------------------------------
    # UNDER SIN RESPALDO DEL DINERO. Retira el Under —el de Carreras y el de la
    # conversión, que son la misma lectura apostada en dos mercados— cuando se
    # dan LAS DOS cosas a la vez:
    #     1) la línea está >= UMB_PISO_UNDER_TOPE por debajo del CP, o sea dentro
    #        de la zona donde el Piso Under ya está documentado como INVERTIDO
    #     2) la cuota Under SUBE (var >= 0): el dinero se está yendo del Under
    # La segunda es la que decide, y no es una variable nueva: es la misma lectura
    # y el mismo signo que usa direccion_totales() —cuota Under que sube, señal
    # Over—. El sentido conjunto es directo: la casa ya bajó la línea mucho y aun
    # así el dinero sigue abandonando el Under, así que la premisa del Piso Under
    # ("la casa ve algo") ya no la sostiene nadie.
    # SOBRE LOS TRES CASOS DE LA ZONA INVERTIDA:
    #       T1  brecha 3.20  varUnder +0.54  -> Under 7.5 con 13 carreras   FALLO
    #       F   brecha 2.50  varUnder -4.64  -> acierta
    #       Y   brecha 4.40  varUnder -5.18  -> acierta
    # En los dos que aciertan el dinero ENTRA al Under con fuerza. Retira T1 en
    # sus dos canales y no toca ningún otro pick: de las 54 fichas sólo B y T1
    # cumplen las dos condiciones, y B publica Over.
    # EL AVISO, QUE AQUÍ ES GRANDE. Se barrieron las 85 variables escalares del
    # modelo buscando cuáles separan T1 de F e Y, y 48 lo hacen. Con tres
    # observaciones, más de la mitad de todo lo que se calcula aísla a cualquiera
    # de las tres: encontrar una no es un hallazgo. Ésta se elige porque el signo
    # apunta donde debe ANTES de mirar el marcador, porque el módulo ya la usa con
    # esa misma lectura, y porque varias de las alternativas apuntan al REVÉS —T1
    # tenía la mejor EFE de abridores de las tres (3.00 contra 3.95 y 4.30) y el
    # idx_under más alto (42 contra 25 y 32)—. Sigue siendo UN fallo capturado
    # sobre TRES casos, y el "no toca nada más" está medido sobre las mismas 54
    # fichas de las que salió. Provisional, como la propia zona Piso Under.
    _under_sin_dinero = False
    if _cp is not None and _linea_mkt:
        _var_und = variacion_pct((totales or {}).get("open_under"),
                                 (totales or {}).get("curr_under")) \
            if (totales or {}).get("open_under") else None
        _under_sin_dinero = ((_cp - _linea_mkt) >= UMB_PISO_UNDER_TOPE
                             and _var_und is not None and _var_und > 0)

    # ------------------------------------------------------------------
    # RANGO Y ALARMA — se calculan AQUÍ aunque se impriman al final, porque el
    # renglón "Carreras", que va antes, necesita saber si la alarma está encendida.
    # _r9 ya viene calculado de antes de [6] (ver allí el motivo).
    _iof_max = max([_d["valor"] for _d in
                    ((fu or {}).get("iof_loc"), (fu or {}).get("iof_vis"))
                    if _d] or [None])
    if _r9 is not None and _r9.get("lo") is not None and _pic and _cp is not None:
        _alarma = ((_pic["total_iab"] - _cp) > RANGO9_ALERTA_PIC_CP
                   and _iof_max is not None
                   and _iof_max >= RANGO9_ALERTA_IOF)
    else:
        _alarma = None

    # DESPIVOTE POR ALARMA. Ver el bloque de DESPIVOTE_LINEA_MIN. Va AQUÍ, en
    # cuanto la alarma existe y antes de que nadie consuma _dir, porque deshace
    # el volteo del pivote y hay que rehacer todo lo que colgaba de él.
    _despivote = bool(_volteo and _alarma is True and _linea_mkt is not None
                      and _linea_mkt >= DESPIVOTE_LINEA_MIN)
    if _despivote:
        _dir = "Over"
        _hcap = _linea_mkt
        # LA ALINEACIÓN SE REHACE. Estaba calculada contra el lado pivotado
        # (Under) y ahora el pick es el contrario: reutilizarla mediría la
        # contradicción de un pick que ya no se publica.
        _alin = alineacion_rango(_pic["banda"], _hcap, _dir)
        # Y EL FILTRO TAMBIÉN, sin la regla del pivote. ALIN_FILTRO_PIVOTE_ALTA
        # existe para retirar los Under FABRICADOS por el pivote —es la que tiene
        # retirados a H2, U1, N1, Y1, A1 y B2— y aquí ya no hay pivote que
        # corregir: se acaba de deshacer. Dejarla activa retiraría exactamente
        # los picks que este bloque publica. La regla de Alineación Baja + Desv
        # se conserva, que mide otra cosa.
        # NO SE LE APLICA NINGÚN FILTRO DE ALINEACIÓN, y esto es una decisión,
        # no un descuido. Los dos filtros están calibrados sobre picks que NO
        # pasaron por aquí:
        #   · ALIN_FILTRO_PIVOTE_ALTA mide Under fabricados por el pivote. Aquí
        #     el pivote está deshecho, así que no hay nada que corregir.
        #   · ALIN_FILTRO_SD (Baja + Desv) se mide contra la banda del PIC, que
        #     está sesgada AL ALZA. Un pick Over nunca la contradice, así que
        #     rehacer la Alineación contra el lado Over la devuelve "Baja" casi
        #     por construcción: sobre los seis despivotados retiraría H2 (Desv
        #     3.07) y N1 (Desv 2.84), que salieron 10 y 12 carreras — LOS DOS
        #     ACIERTOS. No es que el filtro falle: es que mide otra cosa.
        # El despivote ES la decisión de publicar. Si se le monta un filtro
        # encima, hay que medirlo aparte y escribir aquí el resultado.
        _car_filtrada = False

    # OVER SIN RESPALDO DEL MERCADO. Retira el Over de Carreras cuando la alarma
    # está APAGADA y la línea de la casa no llega a OVER_LINEA_MIN.
    # EL MECANISMO, que va al revés de lo que parece. Los tres fallos tienen las
    # líneas MÁS BAJAS (8.0, 8.5, 8.5) y los aciertos las más altas (9.0, 9.0,
    # 9.5) — o sea que fallaron con el Over más FÁCIL. Eso sólo se explica si la
    # línea no mide dificultad aquí sino CORROBORACIÓN: una línea alta es el
    # mercado diciendo que también espera volumen. Es la misma regla que ya filtra
    # la conversión a Under 3.5 (no apostar Under contra una línea alta), aplicada
    # al otro lado, y por eso el corte va en la misma zona.
    # POR QUÉ SÓLO SIN ALARMA. Con la alarma encendida el modelo tiene su propia
    # razón para esperar carreras y no necesita que el mercado se la confirme: los
    # tres Over con alarma y línea 8.0 —A2, P y V— acertaron los tres, con 12, 17 y
    # 12 carreras. Aplicar el corte a todo el canal los mataría.
    # LO QUE CUESTA: W1 acertó con 13 carreras y línea 8.5, y el corte lo tira. Está
    # en la frontera exacta —empatado con L1 y R1, que fallan— así que no hay forma
    # de salvarlo sin recuperar los otros dos. Balance: se van 3 fallos y 1 acierto,
    # +2 apuestas ganadas.
    # LA CONVERSIÓN A OVER 3.5 YA NO SALE con el filtro activo. Estuvo fuera a
    # propósito mientras el filtro sólo RETIRABA la señal —el informe callaba y la
    # conversión no contradecía a nadie—, pero con el vuelco a Under el renglón de
    # Carreras publica Under y el de Resultado publicaría Over 3.5 en el mismo
    # partido. Ver la puerta _over_sin_mercado en la conversión del underdog.
    # SON 7 OBSERVACIONES CON 3 FALLOS y el umbral se eligió después de ver cuáles
    # fallaron. Cualquier corte en 8.5-9.0 da la misma partición. Provisional.
    _over_sin_mercado = (_alarma is False and _linea_mkt is not None
                         and _linea_mkt < OVER_LINEA_MIN)
    # VUELCO A UNDER. Ver el bloque de OVER_LINEA_MIN: los que caen en el filtro
    # se publican Under de la línea salvo que la Dirección Totales sea Over.
    _over_vuelca_under = (_over_sin_mercado
                          and (r.get("dir_tot") or "") != "Over")

    # ARRASTRE DEL PIVOTE SOBRE LOS TOTALES DE EQUIPO. Los totales de equipo
    # (Over/Under de un solo lado) se apoyan en la misma lectura de anotación que
    # el pivote acaba de voltear: si el partido ya no se lee Over, un "Over 4.5"
    # de equipo emitido bajo esa lectura queda sin base y se retira a "Sin señal"
    # en los dos lados. NO se toca el renglón "Resultado": ganador y hándicap no
    # dependen del volumen de carreras, y un HA sigue siendo válido con el
    # partido leyendo Under.
    if _pivot_asim:
        _tot_loc = _tot_vis = "Sin señal"

    print(_ln("Equipo", _par(L, V, 12)))
    print(SEP)
    # ============================================================
    # RESULTADO — favorito/underdog, y conversión del dog
    # ============================================================
    # HALLAZGO QUE MOTIVA ESTE BLOQUE (54 partidos, 27 señales de ganador):
    #       equipo predicho FAVORITO   7/7   100.0%
    #       equipo predicho UNDERDOG  13/20   65.0%
    # Los SIETE fallos del canal son underdogs, sin excepción. Y el corte está en
    # la cuota 2.00, no en la magnitud: por debajo va 10/10 y por encima 10/17,
    # mientras que dentro de cada lado el tamaño de la cuota no distingue nada
    # (favorito a 1.37 y a 1.97 aciertan igual; dog a 2.05 y a 2.70 fallan igual).
    #   ESTO ATRAVIESA LOS CASOS. [J] parecía mejor que [K] (81.8% contra 68.8%)
    #   pero es un espejismo: [J] concentra los siete favoritos. En underdog, [J]
    #   va 2/4, peor que [K]. Controlando por lado, la diferencia se evapora.
    #   OJO CON EL 7/7: con siete observaciones la tasa real puede estar en el
    #   75-80%, y parte del acierto lo pone el mercado, no el modelo — apostar al
    #   favorito acierta ~55-60% por defecto. Lo sólido es el CONTRASTE, no el 100%.
    # SE IMPRIME LA CUOTA para que las dos mitades se distingan al leer: hoy un
    # 7/7 y un 65% salían escritos exactamente igual.
    _cuo = {"local": None, "visitante": None}
    for _lado, _clave in (("local", "local_current"),
                          ("visitante", "visitante_current")):
        try:
            _cuo[_lado] = float((mercado or {}).get(_clave))
        except (TypeError, ValueError):
            _cuo[_lado] = None

    def _es_dog(lado):
        """True si el equipo de ese lado NO es el favorito del mercado."""
        _p, _r = _cuo[lado], _cuo["visitante" if lado == "local" else "local"]
        return None if (_p is None or _r is None) else _p >= _r

    # CONVERSIÓN DEL UNDERDOG. Sobre los 20 dogs, cambiar "Gana" por el total de
    # equipo que marca la dirección de Carreras sube de 13/20 (65%) a 15/20 (75%)
    # SIN empeorar ningún caso: rescata X1 (Padres perdían 1-2 -> Mets Under 3.5
    # con 2 carreras) y A2 (White Sox perdían 5-7 -> White Sox Over 3.5 con 5).
    #   Over  -> el MISMO equipo predicho, Over 3.5.
    #   Under -> el RIVAL, Under 3.5. Por eso la salida cambia de columna.
    # NO SE APLICA A FAVORITOS: van 7/7, no hay nada que arreglar, y traducir la
    # apuesta solo añadiría una capa sobre lo único que funciona perfecto.
    # NO SE APLICA SIN DIRECCIÓN PUBLICADA. Es la condición decisiva: usando la
    # dirección ANTES del filtro el resultado se INVIERTE a 18/27 (66.7%), peor
    # que no convertir. La mejora no es que el total de equipo sea mejor apuesta
    # que el ganador — es que el filtro de Carreras ya sabe en qué partidos la
    # dirección es fiable. Sin ese filtro delante, la conversión destruye valor.
    #   SON 2 PARTIDOS SOBRE 20. Lo mejor que tiene es que ningún caso empeora,
    #   que es un argumento de forma, no de magnitud. Reevaluar con más fichas.
    _res = {"local": _gan_loc, "visitante": _gan_vis}
    # LADOS QUE SALEN DE LA CONVERSIÓN DEL DOG. El canal "⟵ vol" de más abajo
    # convierte a Over 3.5 todo lo que diga "Gana" o "HA +1.5", y desde que esta
    # conversión emite HA +1.5 su propia salida encajaba en ese patrón: el pick
    # medido se reescribía a un mercado distinto por coincidencia de texto. Se
    # marcan aquí para que "⟵ vol" los respete — una conversión no se reconvierte.
    _ya_convertido = set()
    if not _car_filtrada and _dir is not None:
        _conv = {}
        for _lado in ("local", "visitante"):
            if not _res[_lado].startswith("Gana") or not _es_dog(_lado):
                continue
            _cs = re.search(r"\[(\w)\]", _res[_lado])
            _cs = " [{}]".format(_cs.group(1)) if _cs else ""
            # EL NOMBRE DEL EQUIPO VA DENTRO DE LA APUESTA CONVERTIDA. El resto
            # del bloque [7] se lee por columna contra la cabecera "Equipo", y eso
            # basta mientras las celdas son cortas; en cuanto una crece, el | se
            # desplaza y la correspondencia visual con la cabecera se rompe. Estas
            # dos salidas son además las únicas que pueden CAMBIAR de columna, así
            # que son justo donde no se puede depender de la posición: la apuesta
            # tiene que decir a quién se le apuesta.
            # UNA CELDA, UN EQUIPO. La versión anterior nombraba a los DOS en el
            # mismo renglón ("Under 3.5 Yankees ⟵ caso en Orioles" y, enfrente,
            # "Sin señal (Under 3.5 ⟶ Yankees)") para dejar ver de dónde venía la
            # apuesta. Se lee peor, no mejor: con dos nombres en la misma línea hay
            # que parar a decidir cuál es el apostado. La celda dice a quién se le
            # apuesta y nada más; que la salida venga de una conversión lo marca
            # "⟵ conv dog", que no nombra a nadie.
            #   "conv dog" Y NO SOLO "conv": el Under aterriza en el RIVAL del
            #   equipo del caso, que suele ser el FAVORITO, y una celda que dice
            #   "Under 3.5 Brewers (1.60 fav)" sin más invita a pensar que la
            #   conversión se hizo sobre el favorito. Dice "conv dog" para que se
            #   lea lo que es: viene de convertir el caso del underdog. El motivo
            #   de que viaje: si el caso predice que gana el dog y la dirección es
            #   Under, la vía por la que ese dog gana es que aguanten al FAVORITO,
            #   así que la apuesta es que el favorito no pase de 3. Apostar el
            #   Under sobre el propio dog contradiría el pick — medido sobre las 6
            #   conversiones del conjunto, al rival va 6/6 y al dog 2/6.
            _eq = {"local": L, "visitante": V}
            # CASH RATIO DEL DOG. _lado ES el lado del dog: el bucle ya lo filtró
            # con _es_dog. Lo consume la puerta de la rama Under (ver
            # CONV_DOG_RATIO_MAX). Ausente o ilegible -> None, y la puerta cierra.
            try:
                _ratio_dog = float((mercado or {}).get(
                    "local_ratio" if _lado == "local" else "visitante_ratio"))
            except (TypeError, ValueError):
                _ratio_dog = None
            if _dir == "Over":
                # PUERTA ANTES DE CONVERTIR A OVER — _over_sin_mercado. Si el
                # filtro está activo, la dirección Over NO se publica en Carreras
                # (se vuelca a Under, ver el bloque de OVER_LINEA_MIN), y una
                # conversión que la traslada al total de equipo estaría apostando
                # a favor de una lectura que el propio informe acaba de dar por
                # no fiable. El renglón de Carreras diría Under y el de Resultado
                # Over 3.5 en el mismo partido.
                # ESTO ERA LA INCONSISTENCIA CONSCIENTE que quedó anotada en el
                # filtro cuando sólo retiraba la señal. Con el vuelco ya no se
                # sostiene: allí el informe callaba, aquí publica lo contrario.
                # SE RETIRA EL PICK ENTERO, no se devuelve a "Gana", igual que
                # hacen las dos puertas del Under de abajo y por el mismo motivo.
                # LO QUE CUESTA, medido: la puerta toca Q2 y W1, los dos únicos
                # partidos del conjunto donde esta conversión sale sin Over
                # publicado en Carreras. Los dos emitían "Tigers Over 3.5" y van
                # UNO Y UNO:
                #       Q2  Tigers 3, Pirates 4   Over 3.5 FALLA  -> se evita
                #       W1  Pirates 5, Tigers 8   Over 3.5 acierta -> se pierde
                # O sea que en apuestas ganadas la puerta es NEUTRA sobre estas
                # dos fichas, y lo que la justifica no es el registro sino la
                # coherencia: no publicar Under en Carreras y Over 3.5 en
                # Resultado para el mismo partido. Queda escrito para que la
                # próxima revisión sepa que el balance medido es 1-1 y no crea
                # que la puerta se ganó su sitio por acierto.
                # Los otros seis casos con Over 3.5 y Carreras muda (C1, E2, H2,
                # K2, U1, Y1) NO vienen de aquí: los emite el canal "⟵ vol" de
                # más abajo, que no mira la dirección de Carreras y que esta
                # puerta no toca.
                if _over_sin_mercado:
                    _conv[_lado] = "Sin señal (Over sin mercado)"
                    continue
                _conv[_lado] = "Over 3.5{} {}".format(_cs, OK_MARCA)
            else:
                # DOS PUERTAS ANTES DE CONVERTIR A UNDER, y las dos retiran el
                # pick entero en vez de devolverlo a "Gana". Devolverlo sería
                # peor: el dog que iba a convertirse perdió en los dos casos
                # (Orioles 6-7 en T1, Athletics 3-5 en G1), así que reponer el
                # ganador cambiaría un fallo por otro fallo.
                #   1) UNDER SIN DINERO — ver _under_sin_dinero arriba.
                #   2) LÍNEA ALTA. Apostar a que un equipo anota <= 3 con la casa
                #      esperando 9.5 carreras es apostar contra la línea, y es lo
                #      que pasó en G1 (línea 9.5, los Rangers anotaron 5). Sobre
                #      los 8 convertidos, el corte retira ese fallo y ningún
                #      acierto; bajarlo a 9.0 ya cuesta G, que acierta. El umbral
                #      lo decide UNA observación —G1 es el de línea más alta de
                #      los ocho y resulta ser fallo—, así que vale cualquier corte
                #      entre 9.0 y 9.5 y no hay forma de afinarlo más con esto.
                if _under_sin_dinero:
                    _conv[_lado] = "Sin señal (Under sin dinero)"
                    continue
                if _linea_mkt is not None and _linea_mkt >= CONV_UNDER_LINEA_MAX:
                    _conv[_lado] = "Sin señal (linea {:.1f})".format(_linea_mkt)
                    continue
                # ------------------------------------------------------
                # LA SALIDA YA NO ES "Under 3.5" AL RIVAL, SINO "HA +1.5" AL
                # PROPIO DOG. Ver el bloque CONV_DOG_RATIO_MAX.
                # ------------------------------------------------------
                if _ratio_dog is None or _ratio_dog >= CONV_DOG_RATIO_MAX:
                    _conv[_lado] = "Sin señal (cash ratio {})".format(
                        "N/D" if _ratio_dog is None
                        else "{:.2f}".format(_ratio_dog))
                    continue
                _conv[_lado] = "HA +1.5{} {}".format(_cs, OK_MARCA)
                continue
                # ------------------------------------------------------
                # CÓDIGO MUERTO desde el cambio a HA +1.5: el Under viajaba al
                # RIVAL y la apuesta dejaba de ser sobre el equipo predicho.
                # Se conserva porque documenta el viaje de columna, que es lo
                # único que el HA no hereda.
                # EL RÓTULO NO PUEDE DECIR "dog" EN ESTA COLUMNA. El Over se queda
                # en el equipo del caso y ahí "⟵ dog" es cierto; el Under aterriza
                # en el RIVAL, que casi siempre es el favorito, y la celda salía
                # diciendo "⟵ dog (1.93 fav)" — el rótulo y la cuota se
                # contradecían dentro del mismo renglón. Ahora dice de dónde viene
                # (el caso está en el rival, que es el dog) y la columna del dog
                # dice a dónde se fue, para que las dos mitades se lean juntas.
                _otro = "visitante" if _lado == "local" else "local"
                # NO PISAR EL PICK QUE YA VIVA EN LA CELDA DEL RIVAL. Esto era un
                # bug con consecuencias: en N2 el caso F publicaba "Gana" sobre
                # los Brewers y la conversión del caso K, al mover su Under 3.5 a
                # esa misma celda, lo BORRABA. Brewers ganaron 22-0, así que el
                # pick destruido era un acierto y el que quedó en su sitio, un
                # fallo. Los dos casos son independientes y los dos mercados
                # también: se acumulan con " · ", igual que hace _linea_lado
                # cuando dos casos coinciden de lado.
                _prev = _conv.get(_otro, _res[_otro])
                _und = "Under 3.5{} {}".format(_cs, OK_MARCA)
                _conv[_otro] = (_und if _prev.startswith("Sin señal")
                                else "{} · {}".format(_prev, _und))
                _conv[_lado] = "Sin señal"
        _res.update(_conv)
        _ya_convertido.update(_conv)

    # ------------------------------------------------------------------
    # FILTRO IOF DEL CANAL "Gana". Un pick de ganador que sobrevive a todo lo
    # anterior se retira si NINGUNA de las dos alineaciones llega a GANA_IOF_MIN.
    # SOBRE LOS 13 "Gana" DEL CONJUNTO la separación es total:
    #       IOF max >= 52   10 picks, 10 aciertos
    #       IOF max <  52    3 picks,  0 aciertos   (M1 51.4 · B1 50.9 · H1 39.2)
    # El canal pasa de 10/13 (76.9%) a 10/10, y Resultado de 23/28 a 23/25. No se
    # pierde ni un acierto: el filtro sólo toca los tres fallos.
    # POR QUÉ EL MÁXIMO Y NO EL IOF DEL EQUIPO PREDICHO. Con el IOF propio la
    # separación se rompe: S1 tiene 27.2 y ganó (le vale el 67.9 del rival), y la
    # marca cae a 9/9 arriba con 1 acierto perdido abajo. Queda dicho que ese
    # detalle —"el rival batea bien" ayudando a que MI equipo gane— no tiene
    # mecanismo obvio, y que es UNA ficha la que decide entre las dos versiones.
    # EL UMBRAL TIENE HUECO, que es lo único que lo salva de ser un corte pegado a
    # una observación: entre M1 (51.4, falla) y M (52.9, acierta) no hay nada, así
    # que cualquier valor en 51.5-52.9 da la misma partición. Se toma 52.0, en
    # mitad del hueco. Subirlo a 53.6 ya cuesta un acierto.
    # LEER ESTO CON LA FUERZA QUE TIENE: son TRES fallos capturados. Que los tres
    # caigan en los tres IOF más bajos de 13 tiene p ~ 1/286, así que no es
    # casualidad pura — pero es exactamente el tamaño de muestra sobre el que este
    # módulo ya se equivocó antes (ver RANGO9_ALERTA_IOF). Reevaluar con más fichas.
    # NO TOCA NADA MÁS: ni las conversiones a Over/Under 3.5, ni Carreras, ni el
    # hándicap. Sólo se aplica a lo que sigue diciendo "Gana" al final de todo.
    _iof_max_r = max([_d["valor"] for _d in
                      ((fu or {}).get("iof_vis"), (fu or {}).get("iof_loc"))
                      if _d] or [None])
    # RETIRA SOLO LA PARTE "Gana" DE LA CELDA, no la celda entera. Una celda puede
    # llevar acumuladas varias salidas separadas por " · " —un Gana de un caso y
    # un total de equipo de otro—, y este filtro está medido sobre el canal Gana,
    # no sobre los totales. Borrar la celda completa se llevaba por delante
    # apuestas de otro mercado que este umbral nunca ha juzgado.
    if _iof_max_r is not None and _iof_max_r < GANA_IOF_MIN:
        for _lado in ("local", "visitante"):
            _partes = [p.strip() for p in _res[_lado].split(" · ")]
            _quedan = [p for p in _partes if not p.startswith("Gana")]
            if len(_quedan) == len(_partes):
                continue                       # no había Gana que retirar
            _res[_lado] = (" · ".join(_quedan) if _quedan
                           else "Sin señal (IOF {:.1f} < {:.0f})".format(
                               _iof_max_r, GANA_IOF_MIN))

    # ------------------------------------------------------------------
    # SIN LECTURA DE VOLUMEN, NO SE PUBLICA EQUIPO.
    # Un caso de equipo dice a quién apostar; la Lectura de volumen (el antiguo
    # "RUN") dice si el partido tiene una forma que otras familias del modelo
    # reconocen. Cuando esa lectura no existe, el caso está solo, y eso se nota:
    #       Resultado con lectura   18 picks   18 aciertos   100.0%
    #       Resultado sin lectura   15 picks    9 aciertos    60.0%
    # 40 puntos de diferencia sobre 33 picks. Los 6 fallos del canal —E2 y K2 (los
    # dos únicos HA emitidos), V, F2, L2 y N2— caen TODOS en el grupo sin lectura.
    # SOLO EL CANAL DE EQUIPO. En "Carreras" la relación se INVIERTE (87.5% con
    # lectura contra 92.9% sin ella), así que aplicarlo allí sería quitar aciertos
    # a cambio de nada. El conjunto pasa de 63 picks / 85.7% a 48 / 93.8%;
    # aplicarlo también a Carreras daría 34 / 94.1%, o sea 0.3 puntos más por 14
    # picks menos, que no compensa.
    # QUÉ CUENTA COMO "sin lectura". Tanto que el modelo no encontrara señal como
    # que un guard se la llevara: en los dos casos el pick de equipo se queda sin
    # corroboración, y los tres fallos con guard activo (A2, M1, O) confirman que
    # el guard no protege al canal de equipo — sólo anula el volumen.
    # LO QUE CUESTA, en unidades: retira 15 picks, 9 aciertos y 6 fallos. La TASA
    # sube 8 puntos pero el neto en apuestas ganadas BAJA en 3. Esto se implementa
    # porque el 100%-60% es la separación más limpia del módulo, no porque el
    # beneficio esté demostrado.
    # Y EL AVISO QUE MÁS IMPORTA: 18 aciertos seguidos sin un fallo no es el
    # comportamiento de una regla real. Parte de ese 100% no lo pone la lectura de
    # volumen, lo pone haber excluido por la puerta de atrás a los casos D, E, F y
    # K, que son justo los que más disparan con la lectura muda y los que peor
    # registro tienen por sí solos. Esperar 85-92% en la próxima tanda; por debajo
    # de eso, el filtro no era lo que parecía.
    # EN VEZ DE RETIRAR, CONVERTIR — pero solo el GANADOR y el HA +1.5.
    # Sin señal de volumen el pick de equipo no se sostiene COMO GANADOR (60% de
    # acierto frente al 100% cuando la señal existe), pero el caso sigue diciendo
    # algo: que ese equipo es el bando fuerte del partido. Trasladarlo al total de
    # equipo conserva esa lectura en un mercado más fácil de cobrar.
    # LO MEDIDO sobre los 21 picks que el filtro retiraba:
    #       equipo Over 3.5    14/21   67%        <- lo que se implementa
    #       equipo Under 3.5    7/21   33%
    #       rival  Over 3.5    17/21   81%
    #       rival  Under 3.5    4/21   19%
    # contra una base del 56.8% (un equipo cualquiera anota >=4 en 75 de 132
    # equipos-partido). El 67% son diez puntos sobre esa base, con 21 casos.
    #   POR QUÉ NO EL RIVAL, QUE SALE MEJOR: el 81% es circular. El grupo retirado
    #   está ENRIQUECIDO en fallos —es justo lo que el filtro selecciona—, así que
    #   el rival del equipo predicho suele ser quien ganó y anotó. Apostar al rival
    #   sería apostar contra el propio caso que emitió la señal, y su ventaja
    #   aparente viene de cómo se construyó la muestra, no de una lectura.
    # SOLO "Gana" Y "HA +1.5". Las demás salidas ya son totales de equipo (Over
    # 3.5/4.5) y convertirlas no significa nada; se retiran como antes.
    # LO QUE CUESTA: el canal Resultado pasa de 18/18 (100%) a 32/39 (82.1%) y el
    # conjunto de 48/93.8% a 69 picks / 85.5%. Se recuperan 14 aciertos y entran 7
    # fallos. Es un cambio de VOLUMEN por TASA en la dirección contraria al filtro
    # de la señal de volumen: el que decide es quien apuesta, y por eso queda a la
    # vista en el renglón con la marca ⟵ vol.
    _hay_lectura = not str(r.get("run") or "Sin señal").startswith("Sin señal")
    if not _hay_lectura:
        _eqv = {"local": L, "visitante": V}
        for _lado in ("local", "visitante"):
            if _res[_lado].startswith("Sin señal") or _lado in _ya_convertido:
                continue
            _cs2 = re.search(r"\[(\w)\]", _res[_lado])
            _cs2 = " [{}]".format(_cs2.group(1)) if _cs2 else ""
            # EL K LOCAL NO SE CONVIERTE. Ver K_SOLO_LOCAL: ese pick se publica
            # a HA +1.5 por si mismo (11/14, 78.6%), y convertirlo a Over 3.5 lo
            # mandaba a un mercado que ya no existe, o sea a la nada. El resto
            # sigue igual que antes.
            if _cs2 == " [K]" and _lado == "local" and K_SOLO_LOCAL:
                pass
            elif re.match(r"(Gana|HA \+1\.5)", _res[_lado]):
                _res[_lado] = "Over 3.5{} {}".format(_cs2, OK_MARCA)
            else:
                _res[_lado] = "Sin señal (sin lectura de volumen)"

    # ------------------------------------------------------------------
    # RESCATE DE Over 3.5 POR CPA. Ver el bloque de constantes CPA_RESCATE_*.
    # Va AQUÍ, lo último antes de imprimir: opera sobre la celda ya cerrada por
    # todo lo demás y solo la ocupa si sigue vacía.
    _sinpub = {"local": [], "visitante": []}
    _sp = r.get("salida_equipo")
    if _sp:
        _sinpub[_sp["lado"]].append((_sp.get("caso") or "AB", _sp.get("texto")))
    for _c in (r.get("salida_cd") or []):
        _sinpub[_c["lado"]].append((_c["caso"], _c.get("texto")))
    _cpa_part = (_r9 or {}).get("cpa")
    _txt_35 = "Over {}".format(CPA_RESCATE_LINEA)
    if _cpa_part is not None and _cpa_part >= CPA_RESCATE_PARTIDO:
        for _lado in ("local", "visitante"):
            if not _res[_lado].startswith("Sin señal"):
                continue
            # CPA del RIVAL: lo que concede el otro lado, que es el registro del
            # abridor al que este equipo se enfrenta hoy.
            _cpa_riv = _r9.get("cpa_vis" if _lado == "local" else "cpa_loc")
            if _cpa_riv is None or _cpa_riv < CPA_RESCATE_RIVAL:
                continue
            for _cs, _tx in _sinpub[_lado]:
                if _tx != _txt_35:
                    continue
                _res[_lado] = "{} [{}] {}  ⚑ CPA {:.1f}/{:.1f}".format(
                    _txt_35, _cs, OK_MARCA, _cpa_part, _cpa_riv)
                break

    # ------------------------------------------------------------------
    # CONDICIONANTE DEL HA +1.5 — ver el bloque HA_EFE9_*. Va aqui, despues de
    # todas las conversiones y rescates, porque el "HA +1.5" puede llegar a la
    # celda por varias rutas y lo que se gatea es el pick FINAL, no una de sus
    # procedencias.
    _lz_ha = (mercado.get("fundamentales") or {}).get("lanzadores") or {}
    _reg_ha = {}
    for _l in ("local", "visitante"):
        try:
            _reg_ha[_l] = _registro9(_lz_ha.get(_l)) or {}
        except Exception:
            _reg_ha[_l] = {}
    for _lado in ("local", "visitante"):
        if not _res[_lado].startswith("HA +1.5"):
            continue
        # EL K LOCAL NO PASA POR ESTE GUARD. Ver K_SOLO_LOCAL. El guard se
        # calibro sobre los HA +1.5 que emitian OTROS casos, y sobre los K
        # locales corta al reves: retira 13 de 16 y esas 13 van 10/13 (76.9%),
        # mientras las 3 que deja pasar van 3/3. Sin el guard, el K local va
        # 13/16 (81.2%). Es una poblacion distinta —el underdog local del caso
        # K— y el umbral de otra no le sirve.
        #   Aviso: 16 casos, y esto se midio sobre las mismas 43 fichas que
        # eligieron K_SOLO_LOCAL. Sin validacion fuera de muestra.
        if K_SOLO_LOCAL and _lado == "local" and "[K]" in _res[_lado]:
            continue
        _riv = "visitante" if _lado == "local" else "local"
        _efe_riv = _reg_ha[_riv].get("efe9")
        _whip_yo = _reg_ha[_lado].get("whip9")
        if _efe_riv is None and _whip_yo is None:
            _res[_lado] += "  ⚑ sin ultimas9"
            continue
        # Y logica. Una metrica que la ficha no trae NO cuenta como incumplida
        # —mismo criterio que arriba: no se castiga al ejecutor por falta de
        # dato—, asi que solo bloquea la pata que si se puede medir.
        _via_efe = _efe_riv is None or _efe_riv > HA_EFE9_RIVAL
        _via_whip = _whip_yo is None or _whip_yo < HA_WHIP9_PROPIO
        if not (_via_efe and _via_whip):
            _falla = []
            if not _via_efe:
                _falla.append("EFE9 rival {:.2f} <= {:.2f}".format(_efe_riv, HA_EFE9_RIVAL))
            if not _via_whip:
                _falla.append("WHIP9 propio {:.2f} >= {:.2f}".format(_whip_yo, HA_WHIP9_PROPIO))
            _res[_lado] = "Sin señal ⟵ (HA sin sustento · {})".format(" y ".join(_falla))

    # ------------------------------------------------------------------
    # AVISO DE OFENSIVA RIVAL SOBRE EL PICK "Gana". NO BLOQUEA NADA.
    #
    # QUÉ MIDE Y DE DÓNDE SALE. Sobre los 200 equipos-partido del conjunto —los
    # 100 con marcador, contados por los dos lados— la ofensiva del RIVAL separa
    # el ganar mucho mejor que la propia, y separa lo que el mercado no ve:
    #       IOF propio >= 60   24-20  54.5%   el mercado esperaba 56.1%   -1.5
    #       IOF rival  <= 40   30-14  68.2%   el mercado esperaba 55.0%  +13.2
    # Tener buena ofensiva no vale nada; enfrentarse a una mala vale trece puntos
    # sobre la línea. La curva por umbrales decae suave y ordenada (rival <=25 da
    # +15.4, <=45 da +9.4, cruza cero cerca de 50 y sigue bajando al otro lado),
    # aguanta leave-one-team-out —el peor caso, sin los Phillies, sigue en 63.6%—,
    # aparece en las dos mitades del conjunto (64.0% y 69.6%) y sobrevive a una
    # permutación de 20.000 barajadas que castiga la búsqueda del umbral:
    # p ajustado = 0.0084.
    #
    # Y DENTRO DE LOS PICKS DE GANA TAMBIÉN ESTÁ:
    #       Gana con rival IOF <= 45   7/7  = 100.0%
    #       Gana con rival IOF >  45   7/9  =  77.8%   (R3 rival 49.1 · X2 58.1)
    # Los dos únicos fallos del canal tienen la ofensiva rival por encima del
    # corte.
    #
    # POR QUÉ ES UN AVISO Y NO UN FILTRO, que es la parte que importa. Se probaron
    # las cuatro formas de cablearlo y NINGUNA mejora el neto de apuestas ganadas:
    #       baseline                                74/86  86.0%    —
    #       reemplazar el filtro por rival<=45      65/76  85.5%   -9 aciertos
    #       añadirlo con O                          75/89  84.3%   +1 acierto
    #       exigir AMBOS (max>=52 Y rival<=45)      64/73  87.7%  -10 aciertos
    #       exigir ambos con corte suave (<=50)     67/77  87.0%   -7 aciertos
    # La versión que deja el canal Gana en 7/7 se lleva por delante SIETE aciertos
    # para evitar DOS fallos. A cuota par eso es perder dinero, y es exactamente el
    # mismo intercambio que ya se documentó en el filtro de lectura de volumen.
    #
    # LA LECCIÓN, escrita para no repetirla: el +13.2 se midió sobre los 200
    # equipos-partido SIN filtrar. Los 16 "Gana" que sobreviven a toda la cadena ya
    # están cribados por el resto del modelo, y sobre una selección previa el
    # margen que queda es mucho menor que el que la población general promete. Un
    # efecto poblacional NO transfiere automáticamente a un subgrupo ya filtrado.
    #
    # Y UN EFECTO COLATERAL QUE NO SE VE VENIR: el filtro de Gana alimenta la
    # maquinaria de conversión a Over/Under 3.5 de más arriba, así que moverlo
    # cambia picks de OTRO canal (K3 y L2 aparecen y desaparecen según la
    # variante). Cualquier cambio aquí hay que medirlo sobre el cuadro completo,
    # nunca sobre el canal Gana aislado. Por eso este aviso se cuelga al FINAL,
    # después de toda la cadena y justo antes de imprimir: así no puede alterar
    # ninguna decisión, sólo describirla.
    #
    # OBJETIVO: acumular observaciones. Con 16 picks de Gana no se decide; con 30
    # o 40 sí, y entonces se vuelve sobre el intercambio con datos en vez de con
    # una tasa sobre siete.
    _iofs_av = {"local": ((fu or {}).get("iof_loc") or {}).get("valor"),
                "visitante": ((fu or {}).get("iof_vis") or {}).get("valor")}
    for _lado in ("local", "visitante"):
        if not _res[_lado].startswith("Gana"):
            continue
        _riv_av = _iofs_av["visitante" if _lado == "local" else "local"]
        if _riv_av is not None and _riv_av > GANA_IOF_RIVAL_AVISO:
            _res[_lado] += "  ⚑ rival batea (IOF {:.1f})".format(_riv_av)

    def _con_cuota(lado):
        # LA CUOTA YA NO SE IMPRIME. Colgaba "(2.21 dog)" o "(1.37 fav)" de cada
        # pick de ganador. En un total de equipo era directamente el precio de
        # OTRO mercado —se retiró antes por eso— y en el ganador tampoco aporta:
        # el apostador ve la cuota en la casa al colocar la apuesta, y aquí sólo
        # alargaba la celda y desplazaba el separador de columnas. El rol
        # fav/dog, cuando importa, se lee en el bloque de mercado de [6].
        return _res[lado]

    # ------------------------------------------------------------------
    # "Over 3.5" DE EQUIPO SE RETIRA COMO MERCADO PUBLICABLE.
    #   Iba 11/17 (64.7%) sobre las 43 fichas con marcador, el peor de los
    # publicados, y su margen es irreal: SEIS de los once aciertos anotaron
    # exactamente 4 carreras, o sea que ganaban por media carrera. Una carrera
    # menos en esos seis partidos lo dejaba en 5/17 (29%).
    #   Y no reparte al azar: depende de si el partido es alto, que es lo que
    # "Total pick" ya mide mejor.
    #       con Total pick Over        4/4
    #       con Total pick Under       2/3
    #       con Total pick silenciado  5/10   <- el 59% de los picks, a cara o cruz
    # Los casos que disparan siguen calculandose y salen en "Casos sin publicar".
    # Lo que hacian esos disparos ahora lo recoge la SEGUNDA RAMA UNDER de
    # "Total pick": ver el bloque de TP_CP_OFFSET y la rama en [7].
    _over35_disparo = False
    for _ld35 in ("local", "visitante"):
        if _res[_ld35].startswith("Over 3.5"):
            _over35_disparo = True
            _res[_ld35] = ("Sin señal ⟵ (Over 3.5 retirado · lo recoge "
                           "Total pick)")

    print(_ln("Resultado", _par(_con_cuota("local"), _con_cuota("visitante"), 12)))

    # ------------------------------------------------------------------
    # EL RENGLÓN "Total" (totales de EQUIPO) SE RETIRA DEL INFORME.
    # Sobre los 54 partidos va 5/9 (55.6%), el peor canal con diferencia frente al
    # 83.3% de Carreras y el 74-100% del ganador, y arrastraba el promedio de todo
    # lo publicado: sin él, el conjunto sube de 76.1% a 79.3%. No es que el
    # concepto sea malo — es que a 55.6% no aporta nada que los otros canales no
    # cubran mejor, y publicarlo al lado de ellos invita a apostarlo igual.
    # Se sigue calculando y vive en _tot_loc / _tot_vis por si vuelve.

    # LOS TRES ÍNDICES (IAB / IPEN / IOF) YA NO SE IMPRIMEN AQUÍ. Se publicaban
    # en esta sección y también en [6], el mismo valor dos veces. Quedan solo en
    # [6], que es donde les corresponde: son magnitudes crudas del modelo —el IAB
    # alimenta el PIC, el IPEN la EFE efectiva y el IOF el filtro del canal
    # Gana—, no conclusiones. Nada más cambia: siguen calculándose igual y
    # viviendo en fu["<idx>_loc"] / fu["<idx>_vis"] para quien los consuma.

    # RUN aprobado = tiene lado y ningún guard lo tumbó. Debajo, el rango: el
    # marco dentro del cual vive esa línea.
    # CP/PIC — las dos lecturas del total, enfrentadas:
    #   CP   conjunto corto en carreras promedio, lo que el modelo mide.
    #   PIC  la previsión del IAB de los dos abridores, calculada sin tocar nada
    #        del modelo. Enfrentarlas es el control que el predictor existe para
    #        permitir.
    # El RUN NO sale aquí. Vive entero en "RUN/Modelo", dentro de [6], y su única
    # relación con esta sección es la doble marca de la línea "Carreras".
    # ALARMA — renglón propio, y se imprime TAMBIÉN cuando está apagada.
    # Colgaba del Rango como sufijo, y así sólo existía cuando saltaba: no se
    # podía distinguir "no hay peligro" de "no se calculó". Ahora dice las tres
    # cosas: Over extremo / No / N/A.
    # QUÉ SIGNIFICA, porque el nombre invita a leerla de más: NO dice que el
    # partido vaya a romper el techo del Rango. Dice que ESTE es de los partidos
    # donde el techo se rompe más a menudo. Ver RANGO9_ALERTA_PIC_CP y
    # RANGO9_ALERTA_IOF: hacen falta las DOS condiciones, el PIC por encima del CP
    # y que el MAYOR de los dos IOF llegue al corte —basta con que UN equipo
    # batee para que un partido se dispare—.
    # SE ARMA AQUI Y SE IMPRIME ARRIBA, debajo de "Carreras". Ver _orden_7.
    if _alarma is None:
        _alarma_txt = _ln("Alarma", "N/A (sin Rango)")
    elif _alarma:
        _alarma_txt = _ln("Alarma", "Over extremo  (PIC +{:.2f} sobre CP · IOF {:.1f})"
                                    .format(_pic["total_iab"] - _cp, _iof_max))
    else:
        _alarma_txt = _ln("Alarma", "No")

    # SECURITY UNDER — la línea de Under más alta que este partido admite cuando
    # NO hay alarma. Techo del Rango + SEC_UNDER_MARGEN, con tope SEC_UNDER_TOPE.
    # DE DÓNDE SALE. Sobre las 46 fichas con Rango y marcador real, un partido sin
    # alarma llega a 14 o más carreras 1 vez de 31 (3.2%); con alarma, 6 de 15
    # (40%). Los seis totales más altos del conjunto llevan todos alarma. Ese
    # contraste —x12 -- es lo que hace publicable un Under alto justo cuando la
    # alarma calla, y es MÁS fuerte que el de la alarma contra el techo (x4.8).
    # LAS DOS PIEZAS, y por qué no basta ninguna sola:
    #   +1 SOBRE EL TECHO. El techo es el p20-p80, o sea que por construcción ~20%
    #      de los partidos lo rebasan, y medido va 26/31. Apostar EN el techo es
    #      apostar a un percentil que ya se sabe que se rompe una de cada cinco
    #      veces; la carrera de margen compra el colchón. De las 5 fichas sin
    #      alarma que rebasaron su techo, T1 (13 sobre 11) e I1 (15 sobre 12) lo
    #      hacen por más de 1 y seguirían fallando: el margen no las salva, y no
    #      se ensancha para taparlas porque ensancharlo hunde el precio.
    #   EL TOPE DE 13.5. Es el corte donde vive el contraste de la alarma: sin
    #      alarma, sólo 1 de 31 partidos llegó a 13.5 o más. Por encima de ahí la
    #      línea deja de apoyarse en nada medido, y además una línea de Under de 15
    #      o 16 no paga: el techo del Rango está POR ENCIMA de la línea de la casa
    #      en 30 de 30 casos, con mediana +4.0 carreras.
    # LO QUE HAY QUE SABER ANTES DE APOSTARLA. El acierto alto es en buena parte
    # aritmético —es un Under muy por encima del mercado—, así que el precio será
    # corto y puede no compensar. Esto NO es una señal del modelo: es un techo de
    # seguridad. Y NO se publica con alarma encendida, que es justo cuando un Under
    # alto se rompe.
    if _alarma is None:
        _secu_txt = _ln("Security Under", "N/A (sin Rango)")
    elif _alarma:
        _secu_txt = _ln("Security Under", "N/A (alarma Over activa)")
    else:
        # SIN ✅: el ✅ marca el mercado apostable, y ese es "Total pick".
        # Security Under es el techo que respalda a ese pick, no un pick aparte.
        _secu_txt = _ln("Security Under", "Under {:.1f}  (techo {:.1f} +{:.0f}{})".format(
            min(_r9["hi"] + SEC_UNDER_MARGEN, SEC_UNDER_TOPE),
            _r9["hi"], SEC_UNDER_MARGEN,
            ", tope {:.1f}".format(SEC_UNDER_TOPE)
            if _r9["hi"] + SEC_UNDER_MARGEN > SEC_UNDER_TOPE else ""))

    # La linea "Carreras" ya no se imprime dentro de la cadena: se CAPTURA. El
    # canal [O] (ver RESC_R9_OSC_MIN) necesita saber si la cadena entera acabo
    # sin publicar nada, y eso solo se sabe cuando termina. _CAR recoge el texto
    # que cada rama habria impreso; la impresion ocurre despues, una sola vez.
    _car_txt = [None]
    def _CAR(t):
        _car_txt[0] = t

    if _pic:
        # CP/PIC SE IMPRIME DESPUES DE "Carreras", no antes. Es el par de números
        # del que sale esa línea —CP contra PIC decide el lado— así que se lee
        # como su justificación, y una justificación va detrás de lo que
        # justifica. Arriba obligaba a leer dos cifras sueltas antes de saber
        # para qué servían. El texto se arma aquí y se imprime al final del
        # bloque, en _cppic_txt.
        _cppic_txt = _ln("CP/PIC", "{:.1f} | {:.2f}{}".format(
            r["prom_conjunto"], _pic["total_iab"],
            "  ⚠ extrapolado" if _pic["extrapola"] else ""))
        # CARRERAS — el veredicto del predictor:
        #   lado    de enfrentar CP contra PIC (IAB). El IAB es el que SEPARA:
        #           sus previsiones quedan lejos de la línea, y una dirección
        #           necesita esa distancia.
        #   línea   LA DEL MERCADO (main_line["linea"]) cuando la ficha la trae.
        #           Es la única contra la que se puede apostar, así que es la
        #           única que puede publicarse sin que el renglón sea circular.
        #           Si falta, se cae a la REGLA C — ver abajo.
        #
        # POR QUÉ SE ABANDONÓ LA LÍNEA PROPIA. Con las líneas reales de las 15
        # fichas de control quedó medido: la línea del modelo era MÁS FÁCIL que la
        # del mercado en 10 de 15, más exigente en 4, con un sesgo medio de +0.53
        # carreras a su favor. Eso no es precisión, es pedir menos. Los registros:
        #     línea propia (regla C)        14-1
        #     mismo lado, línea de mercado  13-1-1 push
        # Es EL MISMO resultado: cambia un solo partido, H, donde el modelo
        # publicaba Under 7.5 contra un mercado de 7.0 y el total fue exactamente
        # 7 —victoria comprada con media carrera que nadie te da—. Y había casos
        # de regalo grande: L publicaba Under 12.0 contra 8.5 de mercado, F Under
        # 10.0 contra 7.5. Se ganaban, pero a ese precio no las paga nadie.
        #
        # LO QUE NO CAMBIA: EL LADO SIGUE SALIENDO DEL CP. Comprobado también, y
        # es importante porque la tentación es usar la línea de mercado como
        # referencia del lado ahora que existe: eligiendo el lado por PIC contra
        # la línea de la casa el registro CAE a 11-3-1 (falla F y L, que el CP
        # acierta). El conjunto corto ve algo que la línea no. La línea se usa
        # para PUBLICAR, no para decidir.
        #
        # REGLA C — RESPALDO, solo cuando la ficha no trae línea de mercado.
        # La MÁS FAVORABLE al lado elegido entre el hándicap del CP y el del PIC
        # (IEF): la MENOR de las dos para un Over, la MAYOR para un Under.
        # POR QUÉ LA MÁS FAVORABLE Y NO LA DEL IEF. El lado se decide contra el
        # CP, así que publicar la línea del IEF emitía apuestas contra una línea
        # que nadie había validado: sobre los 9 de control caía a 4-4-1, frente
        # al 7-2 del lado. La regla C DOMINA a publicar el CP a secas — si el
        # total supera el hándicap del CP, supera también el menor de los dos —
        # y a la vez aprovecha el IEF cuando este es el conservador, en vez de
        # tirar esa información. Sobre los 9: 7-2, igual que el CP, sin ningún
        # caso en que empeore.
        #   LO QUE LA REGLA C NO DICE: una línea más asequible paga menos. Cuando
        #   actúa de respaldo el renglón vuelve a ser circular —el modelo elige su
        #   propia línea— y hay que leerlo sabiéndolo. De ahí la marca (mod).
        # MARCAS — dependen SOLO de la asimetría del duelo:
        #   ✅  sin asimetría: lectura utilizable.
        #   ⚠️  duelo asimétrico — el promedio de los dos abridores no
        #       representa al partido y la lectura vale menos.
        # Ya NO existe el doble ✅ de coincidencia con el RUN. Esa coincidencia
        # dejó de ser información suelta cuando entró en el cálculo de la
        # confianza (FZA_PIC_ACUERDO): marcarla aquí además la contaría dos
        # veces, una en la confianza y otra a ojo. [7] ya no mira al RUN.
        # _dir / _hcap ya vienen calculados arriba, junto con _pivot_asim: el
        # pivote tenía que conocerse antes de imprimir el renglón "Total".
        # _dir ya viene pivotado y _alin / _car_filtrada ya resueltos desde
        # arriba: los necesitaba el renglón "Resultado", que se imprime antes.
        # SIN ✅: la marca de mercado apostable se la lleva "Total pick".
        # "Carreras" es ahora diagnostico y vive en [6], bajo RUN/Modelo.
        _marca = "⚠️" if _pic["asimetrico"] else ""
        # PIVOTE DE ASIMETRÍA — mismo criterio que el pivote del ejecutor J: un
        # duelo asimétrico no invalida la lectura, la VOLTEA. Con los abridores
        # descompensados el promedio que sostiene el Over no representa al
        # partido, así que todo duelo asimétrico se publica Under sobre la misma
        # línea. Si el lado nativo YA era Under el renglón no cambia de lado,
        # pero sí de marca: la lectura sigue siendo la del pivote y hay que poder
        # distinguirla de una asimetría sin más. Cuando se activa, además retira
        # los totales de EQUIPO (ver arriba).
        if _pivot_asim:
            # "(pivot)" solo cuando hubo VOLTEO real de lado. Si el lado nativo
            # ya era Under el renglón no se ha volteado —solo se ha marcado— y
            # anotar la palabra ahí haría creer que venía de un Over. El lado
            # definitivo y el volteo se decidieron arriba.
            _marca = "🔵 (pivot)" if _volteo else "🔵"
        if _despivote:
            # EL PIVOTE SE DESHIZO: la celda no puede llevar su marca. Dice de
            # dónde viene el Over —de una alarma que ganó al pivote— porque es
            # un pick que contradice al 🔵 que habría salido aquí.
            _marca = "⚠ despivote (alarma Over sobre pivot · linea " \
                     "{:.1f} >= {:.1f} · 5/6)".format(
                         _linea_mkt, DESPIVOTE_LINEA_MIN)
        # Sin línea de mercado el renglón vuelve a ser circular —el modelo elige
        # la línea contra la que se juzga—, así que se marca "(mod)" para que no
        # se lea como una apuesta real.
        # ZONA PISO UNDER — ver UMB_PISO_UNDER. Solo se marca con línea de
        # mercado: sin ella el "CP - línea" se compara contra una línea que puso
        # el propio modelo y la señal no significa nada.
        # ZONA PISO UNDER — ahora con techo. Ver UMB_PISO_UNDER / _TOPE: la franja
        # 1.5-2.5 va 5/5 a Under con exceso mediano -5.0; por encima de 2.5 la
        # señal se INVIERTE (2/5) y hay que decirlo, no callarlo, porque es
        # justamente donde esta marca ha hecho perder partidos (B, T1, I).
        # NO SE MARCA EN UN DESPIVOTE. La zona Piso Under dice "la línea está
        # muy por debajo del CP, lee Under", que es exactamente la lectura que el
        # despivote acaba de descartar: colgarla de un pick Over pone las dos
        # direcciones en la misma celda (J salía "Over 8.0 ... zona Piso Under").
        _piso = ""
        if _linea_mkt is not None and not _despivote:
            _brecha = _cp - _linea_mkt
            if UMB_PISO_UNDER <= _brecha < UMB_PISO_UNDER_TOPE:
                _piso = ("  ⚠ linea {:.1f} bajo CP "
                         "(zona Piso Under · 5/5)".format(_brecha))
            elif _brecha >= UMB_PISO_UNDER_TOPE:
                _piso = ("  ⚠ linea {:.1f} bajo CP (brecha EXCESIVA · zona "
                         "invertida, solo 2/5 Under)".format(_brecha))
        # FILTRO ALINEACIÓN + VOLATILIDAD — ver ALIN_FILTRO_SD. Alineación Baja
        # (el pick se apoya en una banda sesgada al alza) con σ del conjunto por
        # debajo del corte va 7/15; el resto 26/29. Se retira la señal y se dice
        # por qué, en vez de publicarla con una advertencia que nadie aplica.
        # _car_filtrada ya se resolvió arriba, junto al lado definitivo: lo
        # consume también el renglón "Resultado", que se imprime antes. Aquí solo
        # se elige QUÉ motivo se escribe.
        # EL DESPIVOTE SE EXCLUYE del filtro Baja + Desv. Ver el motivo entero
        # donde se calcula _despivote: la Alineación de un pick Over sale "Baja"
        # casi por construcción, y aplicarla aquí retiraría H2 y N1, los dos
        # aciertos del canal.
        _alin_baja = (_alin is not None and _alin["nivel"] == "Baja"
                      and not _despivote)
        # VETO DE LA RUTA PROYECTADA — ver PROY_ALIN_SD_TECHO. Se resuelve aqui,
        # y no dentro de la cadena, porque el canal [O] tambien tiene que poder
        # consultarlo: [O] RESCATA lo que los filtros dejan fuera, asi que sin
        # esta variable el veto se aplicaba solo a los picks que no pasaban por
        # [O] — es decir, a cuales dependia del orden de las ramas y no de la
        # medicion. Los tres picks Baja con sigma alta que [O] rescataba van 0/3.
        _techo_proy = bool(
            _alin_baja and PROY_ALIN_SD_TECHO is not None
            and PROY_MODO == "anclas_proy"
            and (r.get("fund") or {}).get("proy_of")
            and _sd_cj is not None and _sd_cj >= PROY_ALIN_SD_TECHO)
        # TECHO GLOBAL — va PRIMERO en la cadena a proposito: cualquier otra rama
        # que resuelva antes publicaria el pick, y los dos fallos Over entraban
        # justamente por ramas de mas abajo. Solo actua con sigma de abridores
        # real; una ficha que cayo a la sigma de equipos no se gatea aqui, porque
        # el 4.58 no esta calibrado para esa escala.
        if (SA_TECHO_CARRERAS and r.get("sigma_src") == "A"
                and _sd_cj is not None and _sd_cj >= SA_TECHO_CARRERAS):
            _CAR(_ln("Carreras", "Sin señal ⟵ (volatilidad de abridores · "
                                  "Desv A {:.2f} >= {:.2f})".format(
                                      _sd_cj, SA_TECHO_CARRERAS)))
        elif _alin_baja and _sd_cj is not None and _sd_cj < r["sigma_umb"]["alin"]:
            _CAR(_ln("Carreras", "Sin señal ⟵ (Alineacion Baja · "
                                  "Desv {:.2f} < {:.1f})".format(
                                      _sd_cj, r["sigma_umb"]["alin"])))
        # TECHO DE LA RUTA PROYECTADA — ver PROY_ALIN_SD_TECHO. Va pegado a su
        # gemelo de temporada porque miden la MISMA celda (Baja) sobre la MISMA
        # variable, cada uno por un extremo. Solo actua con la proyeccion viva:
        # con PROY_MODO "off" esta rama no existe y la regresion byte a byte
        # contra el original se mantiene.
        elif _techo_proy:
            _CAR(_ln("Carreras", "Sin señal ⟵ (Alineacion Baja · "
                                  "Desv {:.2f} >= {:.1f} · escala proyectada "
                                  "1/7)".format(_sd_cj, PROY_ALIN_SD_TECHO)))
        elif _car_filtrada:
            _CAR(_ln("Carreras", "Sin señal ⟵ (Alineacion Alta "
                                  "fabricada por el pivote · 3/8)"))
        elif (r["sigma_umb"]["cpa_under"] and _dir == "Under" and _sd_cj is not None
              and _sd_cj >= r["sigma_umb"]["cpa_under"]):
            _CAR(_ln("Carreras", "Sin señal ⟵ (Under sin cobertura · "
                                  "Desv {:.2f} >= {:.1f})".format(
                                      _sd_cj, r["sigma_umb"]["cpa_under"])))
        elif (CPA_FILTRO_OVER and _dir == "Over" and _cp is not None
              and (_r9 or {}).get("cpa") is not None and _r9["cpa"] <= _cp):
            _CAR(_ln("Carreras", "Sin señal ⟵ (Over sin su duelo · "
                                  "CPA {:.2f} <= CP {:.2f})".format(_r9["cpa"], _cp)))
        elif _dir == "Over" and _over_vuelca_under:
            # EL FILTRO YA NO RETIRA: VUELCA. Ver el bloque de OVER_LINEA_MIN.
            # Se publica el Under de la línea de la casa TAL CUAL, sin hándicap
            # propio: la cifra apostable es la del mercado, no una del modelo.
            # LLEVA LA MARCA ✅ COMO CUALQUIER OTRA APUESTA. El vuelco no es un
            # aviso ni una salida de segunda: es un pick publicado y apostable, y
            # tiene que leerse como tal en la columna. El "⚠ vuelco" que va
            # detrás dice de dónde sale, no que haya que dudarlo.
            _CAR(_ln("Carreras", "Under {:.1f}  ⚠ vuelco (Over sin mercado · "
                                  "sin alarma, linea {:.1f} < {:.1f} y "
                                  "Direccion Totales {} · 5/6)".format(
                                      _linea_mkt, _linea_mkt,
                                      OVER_LINEA_MIN,
                                      r.get("dir_tot") or "N/A")))
        elif _dir == "Over" and _over_sin_mercado:
            # Queda "Sin señal" el caso que el vuelco NO cubre: Dirección
            # Totales Over, el mercado acompañando al modelo (W1, el único fallo).
            _CAR(_ln("Carreras", "Sin señal ⟵ (Over sin mercado · "
                                  "sin alarma, linea {:.1f} < {:.1f} y "
                                  "Direccion Totales Over)".format(
                                      _linea_mkt, OVER_LINEA_MIN)))
        elif _dir == "Under" and _under_sin_dinero:
            # Mismo filtro que retira la conversión: el Under de Carreras y el
            # Under 3.5 son la misma lectura apostada en dos mercados, y no tiene
            # sentido retirar uno y publicar el otro.
            _CAR(_ln("Carreras", "Sin señal ⟵ (Under sin dinero · "
                                  "linea {:.1f} bajo CP y cuota Under al "
                                  "alza)".format(_brecha)))
        elif (r.get("dir_tot_var") or 0) >= ALIN_DIRTOT_EXTREMO:
            # DIRECCIÓN TOTALES EXTREMA — ya no es marca, es filtro. Ver
            # ALIN_DIRTOT_EXTREMO.
            _CAR(_ln("Carreras", "Sin señal ⟵ (Direccion Totales "
                                  "{:.2f}% · el mercado repreció el total)"
                                  .format(r["dir_tot_var"])))
        else:
            _CAR(_ln("Carreras", "{} {:.1f} {}{}{}".format(
                _dir, _hcap, _marca, "" if _linea_mkt is not None else " (mod)",
                _piso)))
    # ---------- CANAL [O] — RANGO9 bajo oscilacion EFE Alta ----------
    # Ver el bloque de constantes RESC_R9_OSC_MIN para el mecanismo, las cifras
    # y las advertencias. Aqui solo la mecanica.
    #
    # DONDE VIVE Y POR QUE. Al FINAL de la cadena, cuando ya se sabe que ninguna
    # rama publico nada. NO compite con SA_TECHO_CARRERAS ni con ALIN_FILTRO_SD:
    # los respeta enteros y actua solo sobre lo que dejan fuera. La primera
    # version vivia en evaluar(), dentro de `run`, y era INERTE —los filtros de
    # esta cadena la interceptaban en los 14 ejecutores en que disparaba, con
    # cero cambios en la linea publicada—. Medido: desactivar el techo para
    # dejarla pasar costaba 32/35 -> 37/44, de 91.4% a 84.1%. El techo se queda.
    #
    # QUE PUBLICA. El lado CRUDO de rango9() contra la LINEA DE LA CASA, que es
    # la comparacion sobre la que esta medido. Sin handicap propio, sin pivotes y
    # sin marca de aprobado: lleva "[O]" para poder aislarlo en el conteo y
    # retirarlo entero de una pasada si no aguanta fuera de muestra.
    _o_pub = None
    # El veto de PROY_ALIN_SD_TECHO es la UNICA silenciacion que [O] no rescata.
    # El resto las rescata a proposito (ver arriba); esta no, porque la celda que
    # veta va 0/3 DENTRO del propio canal [O], no solo fuera.
    if RESC_R9_OSC_MIN and not _techo_proy and (_car_txt[0] is None
                            or "Sin señal" in _car_txt[0]):
        _o_med = (_r9 or {}).get("mediana") if (_r9 or {}).get("lo") is not None else None
        # La linea de la casa, que es contra la que esta medido el canal.
        # _linea_mkt cae a None por varias vias mas arriba; se relee de `totales`
        # para no perder el pick por un efecto colateral de otra rama.
        _o_lin = _linea_mkt if _linea_mkt else (totales or {}).get("linea")
        _o_fu = r.get("fund") or {}
        _o_na = sum(1 for _o in (_o_fu.get("osc_vis"), _o_fu.get("osc_loc"))
                    if _o and _o.get("nivel") == "Alta")
        _o_lado = (("Over" if _o_med > _o_lin else "Under" if _o_med < _o_lin else None)
                   if (_o_med is not None and _o_lin) else None)
        if _o_lado and _o_na >= RESC_R9_OSC_MIN:
            _o_pub = "{} {:.1f} [O]  (rango9 {:.1f} · {} abridor{} de oscilacion Alta)".format(
                _o_lado, _o_lin, _o_med, _o_na, "" if _o_na == 1 else "es")
            _car_txt[0] = _ln("Carreras", _o_pub)

    # TOTAL PICK — ver el bloque TP_OFFSET / TP_SIGMA_MIN. Ocupa la celda que
    # tenia "Carreras", que ahora vive en [6] como diagnostico. El lado NO sale
    # del motor: lo fija la alarma Over, leida a traves de Security. Security se
    # publica exactamente cuando NO hay alarma, asi que "_alarma is False"
    # equivale a "Security activo" == el motor no ve un partido alto.
    if _linea_mkt is None:
        _tp_txt = _ln("Total pick", "Sin señal ⟵ (sin linea de mercado)")
    elif _alarma is False:
        # Ancla CP, no linea. Ver TP_CP_OFFSET.
        _tp_u = round((_cp + TP_CP_OFFSET) * 2) / 2.0
        _tp_txt = _ln("Total pick", "Under {:.1f} {}  (Security activo · "
                                    "CP {:.1f} +{:.1f} · linea {:.1f})".format(
                                        _tp_u, OK_MARCA, _cp, TP_CP_OFFSET,
                                        _linea_mkt))
    elif (r.get("sigma_src") == "A" and _sd_cj is not None
          and _sd_cj >= TP_SIGMA_MIN):
        _tp_txt = _ln("Total pick", "Over {:.1f} {}  (sin Security · Desv A "
                                    "{:.2f} >= {:.1f} · linea {:.1f} "
                                    "-{:.0f})".format(
                                        _linea_mkt - TP_OFFSET, OK_MARCA,
                                        _sd_cj, TP_SIGMA_MIN, _linea_mkt,
                                        TP_OFFSET))
    elif _over35_disparo and _cp is not None:
        # SEGUNDA RAMA UNDER. Recoge lo que dejo el mercado "Over 3.5" retirado:
        # fichas donde un caso de equipo disparo Over 3.5 y "Total pick" no
        # publica Over —sin Security y con sigma baja—. Son partidos que el
        # motor marca como altos por un lado y no confirma por el otro, y en las
        # 43 fichas se fueron ABAJO: total real medio 7.33 contra una linea
        # media de 8.28. Se publican Under sobre el CP, igual que la rama
        # principal.
        _tp_u2 = round((_cp + TP_CP_OFFSET) * 2) / 2.0
        _tp_txt = _ln("Total pick", "Under {:.1f} {}  (2a rama · Over 3.5 sin "
                                    "confirmar · CP {:.1f} +{:.1f})".format(
                                        _tp_u2, OK_MARCA, _cp, TP_CP_OFFSET))
    elif _alarma is None:
        _tp_txt = _ln("Total pick", "Sin señal ⟵ (sin Rango: no hay alarma "
                                    "que leer)")
    else:
        _tp_txt = _ln("Total pick", "Sin señal ⟵ (sin Security y Desv A "
                                    "{} < {:.1f} · 4/9)".format(
                                        "{:.2f}".format(_sd_cj)
                                        if _sd_cj is not None else "N/A",
                                        TP_SIGMA_MIN))
    print(_tp_txt)

    # EL ORDEN DE [7], que no es casual. Primero lo APOSTABLE —Resultado y
    # Carreras—, después lo que respalda a Carreras y en el orden en que se lee
    # una apuesta de totales:
    #   Security Under  el techo hasta donde ese Under aguanta
    #   CP/PIC          las dos cifras de las que sale la dirección publicada
    #   Rango           la banda de las 18 salidas en la que cae ese total
    #   Alarma          el aviso sobre ese techo
    # y al final la Alineacion, marco de referencia que no decide nada. Alarma y
    # Security Under se calculan más arriba, junto al Rango del que dependen, y se
    # guardan en texto para poder imprimirlos aquí.
    # RANGO — se arma aquí (texto) para poder intercalarlo entre CP/PIC y Alarma.
    # Ver el bloque RANGO9_* y el comentario largo más abajo: es MARCO DE
    # REFERENCIA, no señal. Va entre las dos cifras de volumen y el aviso sobre el
    # techo porque las tres hablan del mismo total.
    if _r9 is not None and _r9.get("lo") is not None:
        # Los percentiles (p20-p80) y la palabra "cruzado" salían del renglón y
        # no se leían: son CÓMO se construye la banda, no qué dice, y viven en el
        # bloque RANGO9_*. El conteo "18 salidas 9+9" repetía el 9x9 con otras
        # palabras. Queda lo que se mira: la banda, de cuántas salidas por lado
        # sale, y la mediana.
        _rango_txt = _ln("Rango", "{:.1f} - {:.1f}  ({}x{} salidas · "
                                  "mediana {:.1f})".format(
                                      _r9["lo"], _r9["hi"], _r9["n_vis"],
                                      _r9["n_loc"], _r9["mediana"]))
    else:
        _alarma = None
        _rango_txt = _ln("Rango", "N/A ({})".format(
            (_r9 or {}).get("motivo") or "sin datos de abridores"))

    if _pic:
        # SECURITY UNDER VA DEBAJO DE ALARMA. Las dos hablan de lo mismo —el
        # techo del partido y si se rompe— y Security no se publica justamente
        # cuando la alarma esta activa. Puestas seguidas, la segunda explica a
        # la primera; separadas por CP/PIC y Rango, habia que buscarla.
        print(_cppic_txt)
        print(_rango_txt)
        print(_alarma_txt)
        print(_secu_txt)
    else:
        print(_rango_txt)

    # ALINEACIÓN — sustituye al renglón "Rango". Ver el bloque de constantes
    # ALIN_* y la función alineacion_rango().
    # POR QUÉ SE VA EL RANGO. La banda del PIC se imprimía como marco de
    # incertidumbre, pero sobre 44 partidos NO es un marco: contiene el total real
    # 11 de 44 veces y su centro queda +1.56 carreras por encima del resultado de
    # media (mediana +1.85). Publicar dos números que fallan 3 de cada 4 veces
    # invita a leerlos como pronóstico. Lo que la banda sí tiene es información
    # RELATIVA —de qué lado de la línea cae respecto del pick— y eso es
    # exactamente lo que mide la Alineación, en un nivel legible de una ojeada.
    #   La banda se sigue calculando y vive en _pic["banda"]; el marco del RUN
    #   (senal_over / senal_under) también, para los casos de RUN que lo consumen.
    #   Solo dejan de imprimirse.
    # PRIMERA MITAD — ver el bloque TPM_* y tendencia_primera_mitad().
    # VA DESPUES de todo lo del partido completo y ANTES de la Alineacion porque
    # es lo unico de [7] que habla de OTRO tramo: mezclarlo entre los renglones
    # que discuten las nueve entradas se leeria como si las contradijera.
    # SOLO LA PALABRA. No lleva cifra a proposito: no hay linea de primera mitad
    # contra la que fijar un numero, y publicar uno invitaria a leerlo como
    # marcador previsto. Lo que se imprime entre parentesis es el DESVIO sobre su
    # propia referencia —una magnitud relativa, no un total— para que la
    # direccion se pueda auditar sin sugerir una cifra apostable.
    _tpm = (fu or {}).get("tpm")
    if _tpm:
        if _tpm["direccion"] == "Neutro":
            _t_txt = "Neutro" + (" (senal degradada por volatilidad de abridores)"
                                 if _tpm["degradado"] else "")
        else:
            _t_txt = "{} ({:+.2f} sobre su referencia{})".format(
                _tpm["direccion"], _tpm["dif"],
                " · margen ancho por VA alta" if _tpm["va_alta"] else "")
        print(_ln("Primera mitad", _t_txt))

    if _alin is not None:
        print(_ln("Alineacion", "{} (contradice {:.0f}% de la banda)".format(
            _alin["nivel"], 100.0 * _alin["frac"])))
    else:
        print(_ln("Alineacion", "N/A"))

    # RANGO — el renglón se imprime más arriba, entre CP/PIC y Alarma. Está
    # medido sobre las 18 salidas de los dos abridores en vez de sobre la banda
    # del PIC: ver el bloque RANGO9_*, 56.8% de cobertura contra el 25% de la
    # anterior y sesgo mediano cero. Es MARCO DE REFERENCIA, no señal: no entra en
    # ningún filtro ni vota en ninguna familia. Ojo con confundirlo con la
    # Alineación: las dos hablan de bandas y NO son la misma.
    # PELIGRO OVER EXTREMO — ver RANGO9_ALERTA_PIC_CP. Hacen falta las DOS
    # condiciones. El IOF que manda es el MAYOR de los dos: basta con que UN equipo
    # batee para que el partido se dispare, y exigirlo a los dos perdía fugas donde
    # una ofensiva sola hizo el trabajo (Q1 con 19.0 en el otro lado y 20 carreras
    # en el marcador).
    # _r9, _iof_max y _alarma vienen calculados de arriba: los necesita el renglón
    # "Carreras", que se imprime antes que este.


    # EL RENGLÓN "CPEN" SE RETIRA DEL INFORME. Medido contra los 54 marcadores
    # reales quedó en un EMPATE con la línea de la casa (MAE 3.64 contra 3.65) y
    # no vota en ningún filtro ni caso: era un marco de referencia que no cambiaba
    # ninguna decisión, y ocupaba renglón al lado del Rango invitando a leerlo como
    # si la cambiara. Su único tramo con fuerza medida —el Alto, 9-4 a Over sobre
    # 13 partidos— no es significativo (p ~ 0.13).
    # Se sigue calculando: carreras_solo_bullpen() y las constantes CPEN_* siguen
    # ahí, con toda la calibración escrita, por si vuelve. Mismo trato que se le
    # dio al renglón "Total" de totales de equipo.


    # La INCLINACIÓN ya NO se imprime aquí: se ha movido a [4] TOTALES, que es
    # donde se lee junto al resto de la evidencia de volumen. El texto lo arma
    # _inclinacion_txt().

    # DATOS DE ENTRADA — CIERRE DEL INFORME. El modelo degrada en silencio: si
    # falta un dato, cada función hace lo razonable —el Rango dice N/A, el IOF
    # encoge, la línea se la inventa el modelo y sale marcada (mod)— y el informe
    # queda tan limpio como uno completo. I1 publicó "Under 10.0" contra una línea
    # que no existía en la ficha y nada lo gritaba. Este renglón cierra el informe
    # diciendo si lo que se acaba de leer estaba construido con todo o no.
    # NO ES UN FILTRO: no retira nada ni cambia ninguna salida. Ver chequeo_datos().
    print("=" * 51)

    # CASOS SIN PUBLICAR — los que dispararon y NO se estan apostando.
    # POR QUE EN EL PIE Y NO EN [7]. Estuvo en conclusiones y ahi estorba: [7] es
    # lo apostable y esto es exactamente lo contrario. Aqui abajo, junto al
    # chequeo de datos, queda como lo que es: diagnostico.
    # POR QUE NO SE BORRA. Es la unica forma de PUNTUAR los casos A, B, G, I y W:
    # emiten totales de EQUIPO, ese renglon se retiro del informe por ir 5/9, y
    # sin esta linea disparan 20 veces sin dejar rastro en ningun sitio. Medirlos
    # es lo que permitira decidir si alguno merece volver.
    # LAS TRES RAZONES por las que un caso acaba aqui (42 sobre los 68 ejecutores):
    #   - total de equipo, no hay renglon donde publicarlo   19
    #   - otra salida ocupa la celda                         12
    #   - lo retiro un filtro (el motivo sale en [7])        11
    # NINGUNA deja una apuesta viva: esta linea NO es apostable.
    # _sinpub se construye ARRIBA, antes del renglón "Resultado": el rescate por
    # CPA lo necesita para saber qué casos quedaron fuera.
    _fuera = []
    for _lado, _etq in (("local", L), ("visitante", V)):
        _cel = _res[_lado]
        for _cs, _tx in _sinpub[_lado]:
            _t = "Gana" if _tx == "ML" else _tx
            if "[{}]".format(_cs) in _cel:
                continue
            if not _cel.startswith("Sin señal") and _t in _cel:
                continue
            _fuera.append("{} {} [{}]".format(_etq, _t, _cs))
    if _fuera:
        print("Casos sin publicar: " + " · ".join(_fuera))
        print("=" * 51)
    # No usa _ln: su etiqueta es de 12 y "Datos de entrada" son 16, así que el
    # renglón salía sin cuadrar con los de arriba. Las faltas van sangradas bajo
    # los dos puntos, para que se lean como continuación y no como renglones
    # nuevos del informe.
    _ok_dat, _faltas = chequeo_datos(mercado, totales)
    if _ok_dat:
        print("Datos de entrada: COMPLETOS")
    else:
        print("Datos de entrada: INCOMPLETOS — {} hueco{}".format(
            len(_faltas), "" if len(_faltas) == 1 else "s"))
        for _f in _faltas:
            print("{:<18}· {}".format("", _f))
    print("=" * 51)

    # CIERRE DEL BUFFER DE [7]. Se restaura la salida real y se vuelca en el
    # orden nuevo: la cola de [6] —RUN/Modelo y debajo "Carreras"— y despues el
    # bloque [7] entero, que ya se ha construido en memoria.
    sys.stdout = _stdout_real
    print(_run_txt6)
    if _car_txt[0] is not None:
        # El texto se armo con la rejilla de [7] (etiqueta de 12). Aqui va
        # en [6], que usa 18, asi que se reetiqueta sin tocar el contenido.
        print(_ln6("Carreras", _car_txt[0].split(":", 1)[1].strip()))
    print(DBL)
    sys.stdout.write(_buf7.getvalue())


# ============================================================
# [7] MAIN
# ============================================================
def main():
    equipo_visitante, equipo_local, mercado, totales = cargar_datos_partido()
    r = evaluar(mercado, totales, equipo_visitante, equipo_local)
    render(equipo_visitante, equipo_local, mercado, totales, r)


if __name__ == "__main__":
    main()
