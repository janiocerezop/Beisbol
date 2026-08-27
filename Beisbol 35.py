import os
import types
_mpath = os.path.join(os.path.dirname(os.path.abspath(__file__)), "mlb2.py")
mlb = types.ModuleType("mlb2")
mlb.__file__ = _mpath
with open(_mpath, "r", encoding="utf-8") as _mf:
    exec(compile(_mf.read(), _mpath, "exec"), mlb.__dict__)


def cargar_datos_partido():
    fecha_partido = "21/08/2026"
    equipo_visitante = "Cleveland Guardians"
    equipo_local = "Colorado Rockies"
    stats_partido = {
        # CF: 5+0+8+0+6 = 19   CC: 2+1+1+5+1 = 10
        "cf_cc_visitante": (19, 10),
        # CF: 4+6+5+13+1 = 29   CC: 6+7+11+7+7 = 38
        "cf_cc_local": (29, 38),
        "racha_visitante": ["G", "P", "G", "P", "G"],
        "racha_local": ["P", "P", "P", "G", "P"],
        "resultados_visitante": [(5, 2), (0, 1), (8, 1), (0, 5), (6, 1)],
        "resultados_local":     [(4, 6), (6, 7), (5, 11), (13, 7), (1, 7)],
        "visitante_all_cash": 54.0,
        "visitante_all_public": 76.0,
        "visitante_ratio": 1.18,
        "local_all_cash": 46.0,
        "local_all_public": 24.0,
        "local_ratio": 0.85,
        "visitante_spread_open": 2.069,
        "visitante_spread_current": 2.022,
        "visitante_spread_public": 76.0,
        "visitante_spread_cash": 54.0,
        "local_spread_open": 1.862,
        "local_spread_current": 1.901,
        "local_spread_public": 24.0,
        "local_spread_cash": 46.0,
        "proyeccion": {
            "visitante": {"r": 7.60, "k_of": 6.54, "bb_of": 3.98,
                          "ip_staff": 8.80, "h_ac": 9.86, "bb_ac": 3.40,
                          "r_ac": 5.20, "er_ac": 4.79},
            "local":     {"r": 5.26, "k_of": 9.21, "bb_of": 3.40,
                          "ip_staff": 9.10, "h_ac": 12.47, "bb_ac": 3.98,
                          "r_ac": 7.53, "er_ac": 6.93},
        },
        "fundamentales": {
            "lanzadores": {
                "visitante": {"nombre": "Cantillo", "mano": "L", "efe": 3.80,
                              "limite_pitches": 0,
                              "ultimas9": [
                                  (6.0, 1, 1, 3, 0, 3.80, 6, 1),   # 1 · 15/8 vs Padres        W 1-6
                                  (1.0, 1, 3, 0, 0, 3.91, 3, 5),   # 2 ·  9/8 @ White Sox      L 3-5
                                  (5.0, 2, 7, 2, 2, 3.87, 2, 5),   # 3 ·  4/8 vs Mets          L 6-2
                                  (4.0, 0, 4, 1, 0, 3.88, 6, 1),   # 4 · 29/7 @ Reds          W 6-1
                                  (3.2, 5, 8, 1, 1, 4.02, 3, 11),  # 5 · 24/7 @ Rays          L 3-11
                                  (5.0, 4, 7, 3, 0, 3.74, 1, 7),   # 6 · 19/7 vs Pirates       L 7-1
                                  (5.0, 1, 6, 2, 0, 3.56, 5, 2),   # 7 · 12/7 @ Marlins       W 5-2
                                  (5.0, 0, 6, 3, 0, 3.66, 1, 3),   # 8 ·  7/7 @ Twins         L 1-3
                                  (5.0, 2, 3, 5, 0, 3.86, 4, 9),   # 9 ·  1/7 vs Rangers       W 4-9
                              ],
                              "whip": 1.440, "fip": 3.92, "ip": 125.2, "g": 26,
                              "qs": 5, "k": 139, "baa": .260,
                              "estado": "", "ultimo_juego": "15/08/26"},
                "local":     {"nombre": "Tanner Gordon", "mano": "L", "efe": 5.4,
              "limite_pitches": 0,
              "ultimas9": [
                  (7.0, 1, 6, 0, 1, 5.38, 13,  1),   # 1 · 26/8 @ Nationals     W 13-1
                  (5.1, 5, 9, 2, 1, 5.75,  1,  9),   # 2 · 21/8 vs Guardians     L 9-1
                  (4.0, 0, 3, 0, 0, 5.55,  1,  7),   # 3 · 15/8 @ Giants         L 1-7
                  (3.1, 2, 4, 0, 0, 5.88,  4,  7),   # 4 ·  9/8 @ Cardinals       L 4-7
                  (6.0, 4, 8, 0, 2, 5.91,  9, 13),   # 5 ·  3/8 vs Rays           L 13-9
                  (2.0, 1, 2, 1, 0, 5.90,  5,  8),   # 6 · 25/7 @ Brewers         L 5-8
                  (5.2, 1, 3, 1, 1, 5.95,  6,  9),   # 7 · 19/7 vs Reds           L 9-6
                  (5.0, 1, 8, 0, 1, 6.44,  4,  3),   # 8 · 10/7 @ Giants          W 4-3
                  (5.0, 5, 6, 2, 4, 6.95,  7,  6),   # 9 ·  5/7 vs Giants         W 6-7
              ],
              "whip": 1.430, "fip": 4.65, "ip": 83.2, "g": 19,
              "qs": 1, "k": 69, "baa": .310,
              "estado": "", "ultimo_juego": "26/8/26"},

# Autocomprobación: ΣER=20, ΣIP=42.2 → 20×9/42.2=4.27 ≈ ERA 5.4
# Autocomprobación: ΣH=49, ΣBB=6 → (49+6)/42.2=1.289 ≈ WHIP 1.430
# Tuplas válidas: 9
            },
            "bullpen": {
                "visitante": [
                    ("Allen, L.T.", 3.24, "8.1", 12, 4, 10),
                    ("Bibee", 4.01, "150.1", 130, 43, 117),
                    ("Cantillo", 3.80, "125.2", 122, 59, 139),
                    ("Festa, M", 3.93, "52.2", 58, 15, 57),
                    ("Gaddis", 3.46, "41.2", 39, 17, 42),
                    ("Griffin", 3.18, "144.1", 125, 35, 131),
                    ("Herrin", 3.59, "42.2", 34, 24, 38),
                    ("Holderman", 2.39, "49.0", 28, 17, 46),
                    ("Messick", 2.54, "149.0", 113, 40, 152),
                    ("Sabrowski", 3.34, "35.0", 23, 25, 59),
                    ("Smith, C", 2.25, "56.0", 43, 18, 79),
                    ("Yoho", 4.85, "26.0", 16, 13, 24),
                ],
                "local": [
                    ("Agnos", 5.53, "71.2", 78, 25, 46),
                    ("Bernardino", 2.84, "50.2", 48, 14, 37),
                    ("Feltner", 5.97, "92.0", 102, 39, 64),
                    ("Frasso", 6.75, "4.0", 6, 1, 5),
                    ("Gordon, T", 5.55, "71.1", 90, 13, 62),
                    ("Herget, J", 6.00, "36.0", 39, 20, 36),
                    ("Hill", 5.06, "26.2", 27, 17, 28),
                    ("Hughes", 6.69, "37.2", 39, 13, 33),
                    ("Manfredi", 0.0, "0.0", 0, 0, 0),
                    ("Mejia, J", 5.85, "52.1", 57, 30, 50),
                    ("Romano", 5.66, "20.2", 23, 13, 26),
                    ("Sugano", 4.70, "118.2", 123, 27, 69),
                ],
            },

            # ================================================================
            # DATOS PROYECTADOS POR PARTIDO (modelo externo)
            # Generado por construir_ejecutor.py desde proy_V3.txt.
            # Ver el bloque [3c-bis] de mlb2.py. Conviven con las claves crudas
            # de arriba, no las sustituyen. Todo es POR PARTIDO.
            # La MANO del bateador no viene en la proyeccion: se sigue leyendo
            # de 'alineacion_*', que es lo unico que la alimenta.
            # ================================================================
            "alineacion_proj_visitante": [   # Cleveland Guardians
                # ord  pa    ab    h     1B    2B    3B    HR    RBI   R     BB    K     SB    CS    AVG   OBP   SLG
                (1,  5.25,  4.62,  1.56,  1.09,  0.29,  0.05,  0.13,  0.65,  1.01,  0.59,  0.38,  0.14,  0.04, .337, .416, .504),   # Steven Kwan
                (2,  5.14,  4.62,  1.63,  0.97,  0.34,  0.04,  0.28,  0.97,  1.04,  0.51,  0.57,  0.08,  0.03, .352, .419, .627),   # Chase DeLauter
                (3,  5.04,  4.47,  1.55,  0.85,  0.35,  0.04,  0.32,  1.08,  0.99,  0.54,  0.46,  0.27,  0.07, .348, .422, .656),   # José Ramírez
                (4,  4.93,  4.61,  1.39,  0.77,  0.26,  0.02,  0.33,  1.10,  0.83,  0.22,  1.01,  0.04,  0.02, .301, .346, .584),   # Jo Adell
                (5,  4.81,  4.26,  1.35,  0.81,  0.25,  0.02,  0.26,  0.88,  0.81,  0.53,  0.89,  0.01,  0.00, .316, .395, .567),   # Nathaniel Lowe
                (6,  4.70,  4.31,  1.43,  0.91,  0.31,  0.05,  0.15,  0.72,  0.74,  0.37,  0.67,  0.07,  0.02, .332, .388, .533),   # Angel Genao
                (7,  4.59,  4.03,  1.23,  0.70,  0.27,  0.08,  0.17,  0.72,  0.76,  0.52,  0.83,  0.16,  0.05, .304, .389, .540),   # Travis Bazzana
                (8,  4.48,  4.10,  1.17,  0.73,  0.22,  0.06,  0.17,  0.75,  0.68,  0.36,  0.91,  0.03,  0.01, .286, .346, .491),   # Patrick Bailey
                (9,  4.37,  4.06,  1.19,  0.73,  0.23,  0.09,  0.14,  0.69,  0.70,  0.28,  0.85,  0.13,  0.04, .294, .344, .499),   # Petey Halpin
            ],
            "alineacion_proj_local": [   # Colorado Rockies
                # ord  pa    ab    h     1B    2B    3B    HR    RBI   R     BB    K     SB    CS    AVG   OBP   SLG
                (1,  4.83,  4.42,  1.25,  0.89,  0.19,  0.07,  0.09,  0.44,  0.70,  0.31,  0.88,  0.27,  0.07, .282, .342, .419),   # Jake McCarthy
                (2,  4.71,  4.08,  1.24,  0.78,  0.30,  0.02,  0.14,  0.59,  0.70,  0.60,  0.97,  0.05,  0.02, .303, .396, .489),   # Kyle Karros
                (3,  4.59,  4.18,  1.23,  0.77,  0.28,  0.05,  0.13,  0.65,  0.62,  0.39,  1.02,  0.23,  0.08, .294, .358, .480),   # Cole Carrigg
                (4,  4.48,  3.98,  1.07,  0.78,  0.18,  0.02,  0.10,  0.60,  0.53,  0.43,  0.82,  0.01,  0.01, .270, .352, .397),   # TJ Rumfield
                (5,  4.37,  3.93,  1.14,  0.73,  0.25,  0.02,  0.13,  0.64,  0.58,  0.40,  0.99,  0.11,  0.04, .290, .363, .464),   # Willi Castro
                (6,  4.28,  3.88,  1.05,  0.61,  0.25,  0.03,  0.16,  0.65,  0.56,  0.38,  1.15,  0.13,  0.04, .271, .338, .475),   # Jordan Beck
                (7,  4.16,  3.90,  0.99,  0.64,  0.15,  0.05,  0.15,  0.59,  0.50,  0.21,  1.19,  0.05,  0.02, .253, .301, .430),   # Mickey Moniak
                (8,  4.05,  3.65,  0.93,  0.53,  0.24,  0.02,  0.14,  0.53,  0.53,  0.37,  1.18,  0.09,  0.03, .254, .329, .443),   # Braxton Fulford
                (9,  3.94,  3.65,  0.99,  0.58,  0.26,  0.01,  0.13,  0.53,  0.52,  0.28,  0.98,  0.06,  0.02, .272, .326, .460),   # Ezequiel Tovar
            ],
            "bullpen_proj": {
                "visitante": [   # Cleveland Guardians
                    #  nombre        rol     W     L     SV    HLD   IP    Outs   BF     H     HR    BB    K     R     ER    ERA
                    ("Joey Cantillo", "SP",  0.53,  0.17,  0.00,  0.00,  5.35,  16.04,  24.00,  6.02,  0.68,  2.11,  5.54,  3.17,  2.92,  4.91),
                    ("Logan Allen",  "LR",  0.04,  0.03,  0.00,  0.43,  0.83,   2.48,   3.62,  0.95,  0.11,  0.22,  0.83,  0.43,  0.40,  4.34),
                    ("Matt Festa",   "MR",  0.01,  0.01,  0.01,  0.16,  0.43,   1.30,   1.97,  0.52,  0.07,  0.15,  0.43,  0.28,  0.26,  5.38),
                    ("Colin Holderman", "MR",  0.01,  0.01,  0.01,  0.16,  0.44,   1.32,   1.99,  0.51,  0.06,  0.17,  0.44,  0.28,  0.25,  5.20),
                    ("Tim Herrin",   "MR",  0.01,  0.01,  0.01,  0.16,  0.44,   1.33,   2.03,  0.50,  0.05,  0.20,  0.45,  0.27,  0.25,  5.08),
                    ("Craig Yoho",   "MR",  0.01,  0.01,  0.01,  0.16,  0.43,   1.29,   1.98,  0.50,  0.06,  0.18,  0.43,  0.28,  0.25,  5.30),
                    ("Erik Sabrowski", "SU",  0.02,  0.02,  0.00,  0.12,  0.25,   0.76,   1.13,  0.24,  0.04,  0.13,  0.32,  0.14,  0.13,  4.50),
                    ("Hunter Gaddis", "SU",  0.01,  0.02,  0.00,  0.12,  0.26,   0.77,   1.15,  0.30,  0.05,  0.08,  0.25,  0.17,  0.15,  5.40),
                    ("Cade Smith",   "CL",  0.03,  0.06,  0.24,  0.01,  0.36,   1.09,   1.55,  0.35,  0.04,  0.11,  0.48,  0.16,  0.14,  3.59),
                ],
                "local": [   # Colorado Rockies
                    #  nombre        rol     W     L     SV    HLD   IP    Outs   BF     H     HR    BB    K     R     ER    ERA
                    ("Tanner Gordon", "SP",  0.19,  0.47,  0.00,  0.00,  5.06,  15.17,  23.99,  7.38,  1.28,  1.66,  3.24,  4.43,  4.08,  7.25),
                    ("Nick Frasso",  "LR",  0.02,  0.03,  0.00,  0.13,  1.09,   3.27,   5.22,  1.37,  0.18,  0.63,  0.89,  0.79,  0.73,  6.02),
                    ("Juan Mejia",   "MR",  0.02,  0.01,  0.00,  0.06,  0.54,   1.63,   2.62,  0.67,  0.09,  0.35,  0.47,  0.42,  0.39,  6.49),
                    ("Jaden Hill",   "MR",  0.02,  0.01,  0.00,  0.06,  0.54,   1.63,   2.61,  0.68,  0.09,  0.32,  0.48,  0.42,  0.38,  6.38),
                    ("Zach Agnos",   "MR",  0.01,  0.01,  0.00,  0.06,  0.55,   1.64,   2.66,  0.77,  0.12,  0.29,  0.36,  0.48,  0.44,  7.31),
                    ("Mark Manfredi", "MR",  0.02,  0.01,  0.00,  0.06,  0.53,   1.60,   2.49,  0.62,  0.07,  0.29,  0.45,  0.35,  0.32,  5.49),
                    ("Jimmy Herget", "SU",  0.02,  0.03,  0.00,  0.08,  0.26,   0.77,   1.23,  0.34,  0.06,  0.13,  0.21,  0.23,  0.21,  7.35),
                    ("Brennan Bernardino", "SU",  0.02,  0.02,  0.00,  0.07,  0.25,   0.76,   1.16,  0.31,  0.03,  0.10,  0.21,  0.15,  0.14,  5.05),
                    ("Jordan Romano", "CL",  0.02,  0.07,  0.17,  0.00,  0.28,   0.85,   1.34,  0.35,  0.05,  0.15,  0.26,  0.21,  0.20,  6.23),
                ],
            },
        },
    }
    main_line = {
        'open_over': 2.063,
        'curr_over': 2.104,
        'open_under': 1.866,
        'curr_under': 1.834,
        'public_over': 75.0,
        'public_under': 25.0,
        'cash_over_visitante': 75.12,  # basándose en relación de tickets (154/205)
        'cash_under_visitante': 24.88, # basándose en relación de tickets (51/205)
        'linea': 7.5,
    }

    return equipo_visitante, equipo_local, stats_partido, main_line



def main():
    equipo_visitante, equipo_local, mercado, totales = cargar_datos_partido()
    r = mlb.evaluar(mercado, totales, equipo_visitante, equipo_local)
    mlb.render(equipo_visitante, equipo_local, mercado, totales, r)


if __name__ == "__main__":
    main()