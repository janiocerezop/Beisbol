import os
import types
_mpath = os.path.join(os.path.dirname(os.path.abspath(__file__)), "mlb2.py")
mlb = types.ModuleType("mlb2")
mlb.__file__ = _mpath
with open(_mpath, "r", encoding="utf-8") as _mf:
    exec(compile(_mf.read(), _mpath, "exec"), mlb.__dict__)

def cargar_datos_partido():
    fecha_partido = "20/08/2026"
    equipo_visitante = "San Francisco Giants"
    equipo_local = "Cleveland Guardians"
    stats_partido = {
        # CF: 0+8+0+6+5 = 19   CC: 1+1+5+1+7 = 15
        "cf_cc_visitante": (19, 15),
        # CF: 1+1+13+1+5 = 21   CC: 0+8+7+7+2 = 24
        "cf_cc_local":     (21, 24),
        "racha_visitante": ["P", "G", "P", "G", "P"],
        "racha_local":     ["G", "P", "P", "G", "P"],
        "resultados_visitante": [(0, 1), (8, 1), (0, 5), (6, 1), (5, 7)],
        "resultados_local":     [(1, 0), (1, 8), (13, 7), (1, 7), (5, 2)],
        "visitante_open": 2.578,
        "visitante_current": 2.839,
        "visitante_all_cash": 43.0,
        "visitante_all_public": 18.0,
        "visitante_ratio": 0.76,
        "local_open": 1.581,
        "local_current": 1.497,
        "local_all_cash": 57.0,
        "local_all_public": 82.0,
        "local_ratio": 1.31,
        "visitante_spread_current": 1.795,
        "visitante_spread_public":  29.0,
        "visitante_spread_cash":    48.0,
        "local_spread_current":     2.158,
        "local_spread_public":      71.0,
        "local_spread_cash":        52.0,
        "proyeccion": {
            "visitante": {"r": 3.98, "k_of": 9.68, "bb_of": 3.55,
                          "ip_staff": 8.58, "h_ac": 8.92, "bb_ac": 4.57,
                          "r_ac": 4.69, "er_ac": 4.31},
            "local":     {"r": 4.77, "k_of": 6.65, "bb_of": 4.57,
                          "ip_staff": 9.15, "h_ac": 8.32, "bb_ac": 3.55,
                          "r_ac": 3.90, "er_ac": 3.59},
        },
        "fundamentales": {
            "lanzadores": {
                "visitante": {"nombre": "Roupp", "mano": "R", "efe": 4.3,
                              "limite_pitches": 0,
                              "ultimas9": [
                                  (5.2, 4, 5, 3, 1, 4.31, 2, 5),   # 1 · 14/8 vs Rockies      L 5-2
                                  (5.1, 1, 2, 5, 0, 4.22, 0, 8),   # 2 · 8/8 vs Tigers        L 8-0
                                  (4.2, 5, 6, 4, 1, 4.34, 4, 5),   # 3 · 2/8 @ Padres         L 4-5
                                  (3.2, 4, 4, 3, 0, 4.12, 2, 8),   # 4 · 28/7 vs Brewers      L 8-2
                                  (6.0, 2, 4, 0, 1, 3.93, 4, 5),   # 5 · 22/7 @ Royals        L 4-5
                                  (7.0, 0, 2, 3, 0, 3.98, 7, 0),   # 6 · 17/7 @ Mariners      W 7-0
                                  (8.0, 1, 3, 2, 1, 4.27, 1, 10),  # 7 · 6/7 vs Blue Jays     W 1-10
                                  (2.2, 6, 5, 6, 1, 4.55, 2, 8),   # 8 · 30/6 @ Diamondbacks  L 2-8
                                  (6.0, 2, 6, 1, 0, 4.07, 6, 9),   # 9 · 25/6 vs Athletics    L 9-6
                              ],
                              "whip": 1.300, "fip": 3.66, "ip": 129.1, "g": 24,
                              "qs": 10, "k": 128, "baa": .230,
                              "estado": "", "ultimo_juego": "14/8/26"},
                "local":     {"nombre": "Williams", "mano": "R", "efe": 3.8,
                              "limite_pitches": 0,
                              "ultimas9": [
                                  (4.1, 5, 7, 4, 2, 3.75, 5, 7),   # 1 · 14/8 vs Padres       L 7-5
                                  (5.2, 2, 3, 2, 1, 3.55, 3, 6),   # 2 · 8/8 @ White Sox      L 3-6
                                  (5.2, 0, 1, 1, 0, 3.56, 0, 5),   # 3 · 2/8 vs Diamondbacks  W 0-5
                                  (7.0, 2, 3, 1, 1, 3.71, 0, 2),   # 4 · 28/7 @ Reds          L 0-2
                                  (7.0, 0, 2, 0, 0, 3.78, 1, 3),   # 5 · 23/7 vs Twins        L 3-1
                                  (6.0, 5, 7, 0, 3, 4.00, 1, 7),   # 6 · 18/7 vs Pirates      L 7-1
                                  (7.0, 2, 3, 1, 1, 3.81, 5, 2),   # 7 · 9/7 @ Twins          W 5-2
                                  (4.2, 3, 5, 2, 1, 3.89, 3, 4),   # 8 · 3/7 vs White Sox     W 3-4
                                  (5.0, 2, 6, 3, 0, 3.81, 5, 6),   # 9 · 28/6 vs Mariners     W 5-6
                              ],
                              "whip": 1.080, "fip": 3.63, "ip": 149.0, "g": 25,
                              "qs": 9, "k": 190, "baa": .210,
                              "estado": "", "ultimo_juego": "14/8/26"},
            },
            "bullpen": {
                "visitante": [
                    ("Brubaker", 3.59, "57.2", 44, 25, 38),
                    ("Foley", 4.66, "9.2", 8, 5, 6),
                    ("Harris", 7.71, "4.2", 6, 3, 10),
                    ("Hentges", 3.07, "29.1", 26, 22, 32),
                    ("Houser", 4.08, "108.0", 108, 34, 73),
                    ("Sanmartin", 7.45, "9.2", 15, 3, 10),
                    ("Seymour, C", 6.23, "13.0", 16, 6, 9),
                    ("Smith, D", 2.73, "26.1", 19, 12, 33),
                    ("Tidwell", 4.33, "27.0", 23, 10, 20),
                    ("Webb, L", 3.50, "139.0", 116, 32, 110),
                    ("Whisenhunt", 7.03, "32.0", 39, 20, 23),
                    ("Wilkinson", 0.00, "2.0", 1, 0, 0),
                ],
                "local": [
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
            },

            # ================================================================
            # DATOS PROYECTADOS POR PARTIDO (modelo externo)
            # Generado por construir_ejecutor.py desde proy_E3.txt.
            # Ver el bloque [3c-bis] de mlb2.py. Conviven con las claves crudas
            # de arriba, no las sustituyen. Todo es POR PARTIDO.
            # La MANO del bateador no viene en la proyeccion: se sigue leyendo
            # de 'alineacion_*', que es lo unico que la alimenta.
            # ================================================================
            "alineacion_proj_visitante": [   # San Francisco Giants
                # ord  pa    ab    h     1B    2B    3B    HR    RBI   R     BB    K     SB    CS    AVG   OBP   SLG
                (1,  4.79,  4.25,  0.97,  0.63,  0.20,  0.04,  0.10,  0.40,  0.54,  0.48,  1.02,  0.07,  0.02, .227, .314, .364),   # Drew Gilbert
                (2,  4.68,  3.97,  0.96,  0.52,  0.22,  0.01,  0.21,  0.54,  0.60,  0.68,  1.33,  0.01,  0.00, .243, .357, .459),   # Rafael Devers
                (3,  4.57,  4.11,  0.90,  0.57,  0.19,  0.00,  0.14,  0.47,  0.45,  0.42,  1.39,  0.06,  0.02, .219, .296, .366),   # Willy Adames
                (4,  4.45,  3.91,  0.90,  0.54,  0.20,  0.00,  0.16,  0.53,  0.48,  0.52,  1.47,  0.01,  0.00, .231, .325, .405),   # Bryce Eldridge
                (5,  4.35,  3.98,  1.07,  0.72,  0.23,  0.04,  0.07,  0.45,  0.44,  0.32,  0.55,  0.07,  0.02, .268, .329, .400),   # Jung Hoo Lee
                (6,  4.24,  3.99,  0.96,  0.68,  0.20,  0.01,  0.07,  0.42,  0.36,  0.21,  0.84,  0.08,  0.03, .241, .286, .346),   # Osleivis Basabe
                (7,  4.13,  3.71,  0.93,  0.66,  0.18,  0.04,  0.05,  0.38,  0.38,  0.37,  0.65,  0.14,  0.05, .251, .327, .360),   # Turner Hill
                (8,  4.03,  3.54,  0.76,  0.52,  0.16,  0.01,  0.08,  0.38,  0.37,  0.42,  1.29,  0.04,  0.01, .215, .310, .327),   # Drew Cavanaugh
                (9,  3.91,  3.70,  0.86,  0.61,  0.19,  0.01,  0.05,  0.37,  0.34,  0.16,  1.03,  0.08,  0.02, .233, .275, .331),   # Christian Koss
            ],
            "alineacion_proj_local": [   # Cleveland Guardians
                # ord  pa    ab    h     1B    2B    3B    HR    RBI   R     BB    K     SB    CS    AVG   OBP   SLG
                (1,  4.75,  4.04,  1.19,  0.90,  0.21,  0.03,  0.06,  0.44,  0.70,  0.68,  0.38,  0.13,  0.03, .295, .400, .404),   # Steven Kwan
                (2,  4.64,  3.92,  0.99,  0.63,  0.22,  0.04,  0.09,  0.51,  0.64,  0.68,  0.97,  0.16,  0.05, .252, .369, .399),   # Travis Bazzana
                (3,  4.53,  3.86,  1.10,  0.69,  0.26,  0.02,  0.14,  0.68,  0.64,  0.65,  0.49,  0.25,  0.06, .286, .392, .470),   # José Ramírez
                (4,  4.42,  3.74,  0.98,  0.65,  0.20,  0.01,  0.12,  0.68,  0.53,  0.66,  0.93,  0.01,  0.00, .263, .377, .420),   # Nathaniel Lowe
                (5,  4.31,  3.82,  1.09,  0.75,  0.24,  0.03,  0.07,  0.60,  0.48,  0.46,  0.69,  0.07,  0.02, .284, .365, .413),   # Angel Genao
                (6,  4.20,  3.88,  0.98,  0.63,  0.23,  0.02,  0.09,  0.56,  0.45,  0.28,  0.82,  0.11,  0.04, .252, .309, .393),   # Angel Martínez
                (7,  4.10,  3.66,  0.86,  0.59,  0.17,  0.03,  0.07,  0.45,  0.44,  0.41,  0.93,  0.02,  0.01, .236, .317, .357),   # Patrick Bailey
                (8,  3.99,  3.64,  0.88,  0.60,  0.17,  0.04,  0.07,  0.44,  0.45,  0.32,  0.88,  0.11,  0.03, .242, .308, .373),   # Petey Halpin
                (9,  3.87,  3.43,  0.92,  0.63,  0.19,  0.03,  0.06,  0.44,  0.49,  0.40,  0.51,  0.12,  0.04, .269, .353, .400),   # Brayan Rocchio
            ],
            "bullpen_proj": {
                "visitante": [   # San Francisco Giants
                    #  nombre        rol     W     L     SV    HLD   IP    Outs   BF     H     HR    BB    K     R     ER    ERA
                    ("Landen Roupp", "SP",  0.27,  0.38,  0.00,  0.00,  5.25,  15.74,  23.96,  5.44,  0.49,  3.04,  4.20,  3.02,  2.78,  4.76),
                    ("Adrian Houser", "LR",  0.03,  0.04,  0.00,  0.20,  0.89,   2.66,   3.88,  0.96,  0.07,  0.32,  0.59,  0.41,  0.38,  3.80),
                    ("Reiver Sanmartin", "MR",  0.01,  0.01,  0.00,  0.09,  0.34,   1.02,   1.51,  0.39,  0.02,  0.12,  0.22,  0.17,  0.15,  4.08),
                    ("Jason Foley",  "MR",  0.01,  0.01,  0.00,  0.08,  0.35,   1.04,   1.59,  0.40,  0.03,  0.17,  0.23,  0.21,  0.19,  4.94),
                    ("Carson Seymour", "MR",  0.01,  0.01,  0.00,  0.08,  0.34,   1.03,   1.56,  0.38,  0.03,  0.17,  0.24,  0.19,  0.17,  4.50),
                    ("Trent Harris", "MR",  0.01,  0.01,  0.00,  0.08,  0.36,   1.08,   1.63,  0.37,  0.03,  0.19,  0.28,  0.19,  0.17,  4.34),
                    ("Sam Hentges",  "SU",  0.01,  0.03,  0.01,  0.11,  0.33,   1.00,   1.45,  0.32,  0.02,  0.15,  0.30,  0.15,  0.13,  3.60),
                    ("JT Brubaker",  "SU",  0.01,  0.03,  0.00,  0.10,  0.32,   0.96,   1.45,  0.35,  0.04,  0.16,  0.21,  0.19,  0.18,  5.01),
                    ("Dylan Smith",  "CL",  0.03,  0.09,  0.21,  0.01,  0.39,   1.16,   1.77,  0.39,  0.04,  0.23,  0.32,  0.19,  0.18,  4.17),
                ],
                "local": [   # Cleveland Guardians
                    #  nombre        rol     W     L     SV    HLD   IP    Outs   BF     H     HR    BB    K     R     ER    ERA
                    ("Gavin Williams", "SP",  0.41,  0.24,  0.00,  0.00,  5.54,  16.63,  23.80,  5.04,  0.60,  2.25,  5.95,  2.45,  2.25,  3.65),
                    ("Logan Allen",  "LR",  0.03,  0.02,  0.00,  0.28,  0.67,   2.02,   2.76,  0.61,  0.04,  0.15,  0.63,  0.20,  0.18,  2.42),
                    ("Matt Festa",   "MR",  0.02,  0.01,  0.00,  0.11,  0.45,   1.34,   1.96,  0.46,  0.06,  0.17,  0.41,  0.23,  0.21,  4.28),
                    ("Colin Holderman", "MR",  0.02,  0.01,  0.00,  0.11,  0.45,   1.35,   1.97,  0.43,  0.04,  0.20,  0.42,  0.21,  0.19,  3.82),
                    ("Tim Herrin",   "MR",  0.02,  0.01,  0.00,  0.12,  0.47,   1.41,   2.00,  0.41,  0.03,  0.19,  0.49,  0.17,  0.16,  2.97),
                    ("Craig Yoho",   "MR",  0.02,  0.01,  0.00,  0.12,  0.45,   1.35,   1.98,  0.43,  0.04,  0.21,  0.43,  0.20,  0.19,  3.76),
                    ("Erik Sabrowski", "SU",  0.03,  0.02,  0.00,  0.14,  0.32,   0.97,   1.36,  0.24,  0.02,  0.15,  0.40,  0.10,  0.10,  2.65),
                    ("Hunter Gaddis", "SU",  0.03,  0.03,  0.00,  0.13,  0.33,   0.99,   1.43,  0.33,  0.04,  0.12,  0.29,  0.16,  0.15,  4.07),
                    ("Cade Smith",   "CL",  0.05,  0.05,  0.29,  0.00,  0.46,   1.37,   1.89,  0.37,  0.04,  0.15,  0.56,  0.15,  0.14,  2.75),
                ],
            },
        },
    }
    main_line = {
        'open_over': 1.95,
        'curr_over': 2.00,
        'open_under': 1.86,
        'curr_under': 1.79,
        'public_over': 54.0,
        'public_under': 46.0,
        'cash_over_visitante': 44.0,
        'cash_under_visitante': 56.0,
        'linea': 7,
    }

    return equipo_visitante, equipo_local, stats_partido, main_line


def main():
    equipo_visitante, equipo_local, mercado, totales = cargar_datos_partido()
    r = mlb.evaluar(mercado, totales, equipo_visitante, equipo_local)
    mlb.render(equipo_visitante, equipo_local, mercado, totales, r)


if __name__ == "__main__":
    main()
