import os
import types
_mpath = os.path.join(os.path.dirname(os.path.abspath(__file__)), "mlb2.py")
mlb = types.ModuleType("mlb2")
mlb.__file__ = _mpath
with open(_mpath, "r", encoding="utf-8") as _mf:
    exec(compile(_mf.read(), _mpath, "exec"), mlb.__dict__)


def cargar_datos_partido():
    fecha_partido = "22/08/2026"
    equipo_visitante = "Atlanta Braves"
    equipo_local = "Milwaukee Brewers"
    stats_partido = {
        # CF: 1+2+4+1+2 = 10   CC: 2+0+6+4+4 = 16
        "cf_cc_visitante": (10, 16),
        # CF: 2+7+5+22+6 = 42   CC: 1+4+7+0+2 = 14
        "cf_cc_local": (42, 14),
        "racha_visitante": ["P", "G", "P", "P", "P"],
        "racha_local": ["G", "G", "P", "G", "G"],
        "resultados_visitante": [(1, 2), (2, 0), (4, 6), (1, 4), (2, 4)],
        "resultados_local":     [(2, 1), (7, 4), (5, 7), (22, 0), (6, 2)],
        "visitante_all_cash": 50.0,
        "visitante_all_public": 30.0,
        "visitante_ratio": 0.94,
        "local_all_cash": 50.0,
        "local_all_public": 70.0,
        "local_ratio": 1.07,
        "visitante_spread_open":    1.669,
        "visitante_spread_current": 1.679,
        "visitante_spread_public":  43.0,
        "visitante_spread_cash":    50.0,
        "local_spread_open":        2.374,
        "local_spread_current":     2.353,
        "local_spread_public":      57.0,
        "local_spread_cash":        50.0,
        "proyeccion": {
            "visitante": {"r": 4.61, "k_of": 9.18, "bb_of": 3.25,
                          "ip_staff": 8.66, "h_ac": 8.84, "bb_ac": 3.98,
                          "r_ac": 4.47, "er_ac": 4.11},
            "local":     {"r": 4.54, "k_of": 7.28, "bb_of": 3.98,
                          "ip_staff": 9.14, "h_ac": 8.55, "bb_ac": 3.25,
                          "r_ac": 4.54, "er_ac": 4.17},
        },
        "fundamentales": {
            "lanzadores": {
                "visitante": {"nombre": "Pérez, M", "mano": "L", "efe": 3.2,
                              "limite_pitches": 0,
                              "ultimas9": [
                                  (5.0, 4, 9, 2, 0, 3.15, 2, 4),    # 1 · 17/8 @ Twins        L 2-4
                                  (6.0, 0, 4, 3, 0, 2.96, 0, 4),    # 2 · 11/8 vs Mets        W 0-4
                                  (3.0, 0, 0, 1, 0, 3.14, 3, 11),   # 3 ·  6/8 vs Marlins     W 3-11
                                  (7.0, 0, 1, 2, 0, 3.24, 3, 8),    # 4 ·  1/8 vs Nationals   W 3-8
                                  (5.0, 3, 8, 1, 1, 3.49, 3, 14),   # 5 · 27/7 @ Mets         L 3-14
                                  (4.0, 0, 1, 4, 0, 3.38, 6, 7),    # 6 · 22/7 vs Padres      W 6-7
                                  (4.1, 4, 6, 2, 1, 3.54, 10, 9),   # 7 ·  5/7 vs Mets        L 10-9
                                  (5.0, 4, 5, 3, 2, 3.27, 5, 3),    # 8 · 30/6 vs Cardinals   L 5-3
                                  (4.0, 3, 4, 4, 1, 3.00, 2, 5),    # 9 · 24/6 @ Padres       L 2-5
                              ],
                              "whip": 1.190, "fip": 4.16, "ip": 111.1, "g": 24,
                              "qs": 4, "k": 83, "baa": .220,
                              "estado": "", "ultimo_juego": "17/8/26"},
                "local":     {"nombre": "Henderson", "mano": "R", "efe": 2.7,
                              "limite_pitches": 0,
                              "ultimas9": [
                                  (7.0, 1, 3, 1, 1, 2.70, 6, 2),    # 1 · 16/8 @ Dodgers      W 6-2
                                  (6.1, 3, 5, 1, 2, 2.88, 2, 3),    # 2 · 10/8 @ Padres       L 2-3
                                  (6.0, 2, 4, 1, 2, 2.70, 2, 4),    # 3 ·  4/8 vs Pirates     W 2-4
                                  (5.2, 0, 2, 2, 0, 2.66, 8, 2),    # 4 · 28/7 @ Giants       W 8-2
                                  (5.0, 2, 5, 0, 2, 3.05, 3, 4),    # 5 · 22/7 vs Mets        W 3-4
                                  (5.0, 1, 3, 0, 1, 2.97, 1, 2),    # 6 · 17/7 vs Marlins     W 1-2
                                  (5.1, 3, 3, 1, 0, 3.18, 8, 4),    # 7 ·  9/7 @ Cardinals    W 8-4
                                  (5.0, 0, 2, 3, 0, 2.74, 1, 5),    # 8 · 22/5 vs Dodgers     W 1-5
                                  (5.0, 1, 6, 1, 1, 3.50, 2, 1),    # 9 · 16/5 @ Twins        W 2-1
                              ],
                              "whip": 0.870, "fip": 3.42, "ip": 63.1, "g": 12,
                              "qs": 4, "k": 75, "baa": .190,
                              "estado": "", "ultimo_juego": "16/8/26"},
            },
            "bullpen": {
                "visitante": [
                    ("Dodd", 2.31, "39.0", 22, 12, 41),
                    ("Elder", 3.92, "137.2", 124, 46, 113),
                    ("Fuentes", 2.65, "54.1", 45, 15, 70),
                    ("Holmes, G", 3.82, "117.2", 108, 51, 97),
                    ("Iglesias, R", 3.15, "45.2", 41, 14, 49),
                    ("Kerr", 0.00, "1.1", 1, 0, 0),
                    ("Lee, D", 1.92, "56.1", 28, 13, 70),
                    ("Mahle", 4.53, "113.1", 108, 40, 108),
                    ("Mederos", 3.48, "20.2", 15, 7, 20),
                    ("Pérez, M", 3.15, "111.1", 88, 45, 83),
                    ("Sale", 2.16, "129.0", 103, 28, 160),
                    ("Suter", 3.91, "71.1", 72, 20, 59),
                ],
                "local": [
                    ("Anderson, G", 3.65, "49.1", 36, 19, 41),
                    ("Ashby", 3.39, "69.0", 62, 34, 97),
                    ("Drohan", 3.94, "98.1", 91, 31, 98),
                    ("Gasser", 4.54, "73.1", 72, 19, 68),
                    ("Hall, D", 2.63, "37.2", 20, 26, 38),
                    ("Henderson", 2.70, "63.1", 43, 12, 75),
                    ("May", 4.13, "122.0", 112, 40, 117),
                    ("Megill", 2.44, "48.0", 28, 12, 54),
                    ("Misiorowski", 1.75, "139.0", 73, 31, 210),
                    ("Patrick", 3.39, "87.2", 73, 34, 78),
                    ("Senzatela", 3.95, "57.0", 56, 18, 49),
                    ("Wilson, B", 4.73, "26.2", 35, 2, 23),
                ],
            },

            # ================================================================
            # DATOS PROYECTADOS POR PARTIDO (modelo externo)
            # Generado por construir_ejecutor.py desde proy_C4.txt.
            # Ver el bloque [3c-bis] de mlb2.py. Conviven con las claves crudas
            # de arriba, no las sustituyen. Todo es POR PARTIDO.
            # La MANO del bateador no viene en la proyeccion: se sigue leyendo
            # de 'alineacion_*', que es lo unico que la alimenta.
            # ================================================================
            "alineacion_proj_visitante": [   # Atlanta Braves
                # ord  pa    ab    h     1B    2B    3B    HR    RBI   R     BB    K     SB    CS    AVG   OBP   SLG
                (1,  4.75,  4.25,  1.06,  0.65,  0.16,  0.02,  0.23,  0.56,  0.66,  0.46,  1.03,  0.03,  0.01, .250, .329, .462),   # Drake Baldwin
                (2,  4.65,  4.13,  1.00,  0.63,  0.16,  0.01,  0.21,  0.53,  0.62,  0.47,  1.19,  0.18,  0.05, .243, .327, .437),   # Ronald Acuña Jr.
                (3,  4.54,  3.95,  0.95,  0.48,  0.19,  0.01,  0.28,  0.67,  0.61,  0.56,  1.27,  0.01,  0.00, .241, .340, .505),   # Matt Olson
                (4,  4.44,  4.22,  1.12,  0.65,  0.21,  0.04,  0.22,  0.65,  0.53,  0.20,  1.00,  0.09,  0.03, .266, .302, .490),   # Michael Harris II
                (5,  4.33,  3.94,  0.93,  0.57,  0.18,  0.01,  0.16,  0.52,  0.46,  0.36,  0.80,  0.05,  0.02, .236, .304, .415),   # Ozzie Albies
                (6,  4.22,  4.02,  0.98,  0.70,  0.18,  0.01,  0.08,  0.38,  0.38,  0.17,  0.65,  0.05,  0.01, .243, .278, .355),   # Mauricio Dubón
                (7,  4.10,  3.61,  0.78,  0.41,  0.16,  0.03,  0.17,  0.46,  0.47,  0.46,  1.11,  0.03,  0.01, .215, .309, .418),   # Mike Yastrzemski
                (8,  3.99,  3.71,  0.84,  0.52,  0.15,  0.01,  0.16,  0.45,  0.43,  0.24,  1.32,  0.03,  0.01, .227, .282, .400),   # Austin Riley
                (9,  3.87,  3.55,  0.83,  0.56,  0.16,  0.04,  0.06,  0.33,  0.39,  0.28,  0.80,  0.13,  0.04, .233, .296, .354),   # Jim Jarvis
            ],
            "alineacion_proj_local": [   # Milwaukee Brewers
                # ord  pa    ab    h     1B    2B    3B    HR    RBI   R     BB    K     SB    CS    AVG   OBP   SLG
                (1,  4.70,  4.21,  1.19,  0.73,  0.26,  0.01,  0.19,  0.62,  0.68,  0.48,  0.87,  0.19,  0.06, .283, .358, .487),   # Jackson Chourio
                (2,  4.58,  4.16,  1.00,  0.77,  0.15,  0.02,  0.06,  0.41,  0.50,  0.40,  0.98,  0.18,  0.04, .241, .311, .333),   # Brice Turang
                (3,  4.47,  3.80,  1.10,  0.74,  0.21,  0.01,  0.14,  0.58,  0.56,  0.65,  0.66,  0.03,  0.01, .290, .396, .463),   # William Contreras
                (4,  4.36,  3.87,  0.87,  0.59,  0.13,  0.01,  0.13,  0.53,  0.47,  0.44,  1.13,  0.08,  0.02, .224, .312, .364),   # Jake Bauers
                (5,  4.26,  3.82,  1.06,  0.67,  0.23,  0.01,  0.15,  0.62,  0.51,  0.41,  0.65,  0.01,  0.00, .277, .351, .456),   # Andrew Vaughn
                (6,  4.15,  3.73,  0.89,  0.67,  0.12,  0.01,  0.09,  0.43,  0.44,  0.37,  0.98,  0.11,  0.02, .239, .317, .353),   # Christian Yelich
                (7,  4.04,  3.66,  0.94,  0.63,  0.20,  0.02,  0.09,  0.45,  0.46,  0.37,  0.66,  0.11,  0.04, .258, .329, .398),   # Joey Ortiz
                (8,  3.94,  3.49,  0.94,  0.68,  0.18,  0.02,  0.06,  0.43,  0.46,  0.42,  0.67,  0.14,  0.04, .270, .353, .386),   # Luis Lara
                (9,  3.82,  3.40,  0.83,  0.57,  0.16,  0.02,  0.08,  0.45,  0.44,  0.40,  0.67,  0.13,  0.03, .243, .326, .371),   # Cooper Pratt
            ],
            "bullpen_proj": {
                "visitante": [   # Atlanta Braves
                    #  nombre        rol     W     L     SV    HLD   IP    Outs   BF     H     HR    BB    K     R     ER    ERA
                    ("Martín Pérez", "SP",  0.35,  0.33,  0.00,  0.00,  5.39,  16.16,  24.25,  5.73,  0.62,  2.62,  4.17,  3.00,  2.76,  4.61),
                    ("Victor Mederos", "LR",  0.03,  0.04,  0.00,  0.25,  0.79,   2.37,   3.50,  0.80,  0.10,  0.36,  0.62,  0.39,  0.36,  4.08),
                    ("Brent Suter",  "MR",  0.01,  0.02,  0.01,  0.14,  0.48,   1.45,   2.10,  0.50,  0.05,  0.18,  0.38,  0.23,  0.21,  3.96),
                    ("Ray Kerr",     "MR",  0.01,  0.01,  0.01,  0.14,  0.47,   1.41,   2.04,  0.43,  0.05,  0.22,  0.51,  0.21,  0.20,  3.79),
                    ("Dylan Dodd",   "MR",  0.01,  0.01,  0.01,  0.14,  0.47,   1.40,   2.00,  0.46,  0.05,  0.17,  0.42,  0.21,  0.19,  3.69),
                    ("Dylan Lee",    "SU",  0.02,  0.02,  0.00,  0.11,  0.33,   0.98,   1.36,  0.28,  0.04,  0.13,  0.37,  0.13,  0.12,  3.28),
                    ("Didier Fuentes", "SU",  0.02,  0.02,  0.00,  0.12,  0.32,   0.97,   1.36,  0.27,  0.04,  0.12,  0.36,  0.12,  0.11,  3.13),
                    ("Raisel Iglesias", "CL",  0.04,  0.07,  0.24,  0.00,  0.41,   1.24,   1.72,  0.36,  0.05,  0.14,  0.44,  0.16,  0.14,  3.13),
                ],
                "local": [   # Milwaukee Brewers
                    #  nombre        rol     W     L     SV    HLD   IP    Outs   BF     H     HR    BB    K     R     ER    ERA
                    ("Logan Henderson", "SP",  0.36,  0.30,  0.00,  0.00,  5.70,  17.10,  24.00,  5.21,  1.07,  1.82,  5.90,  2.83,  2.60,  4.11),
                    ("Bryse Wilson", "LR",  0.02,  0.02,  0.00,  0.21,  0.60,   1.79,   2.59,  0.64,  0.11,  0.18,  0.47,  0.30,  0.28,  4.20),
                    ("Antonio Senzatela", "MR",  0.02,  0.01,  0.00,  0.13,  0.58,   1.74,   2.53,  0.61,  0.09,  0.21,  0.45,  0.31,  0.28,  4.38),
                    ("DL Hall",      "MR",  0.02,  0.01,  0.00,  0.13,  0.59,   1.76,   2.55,  0.53,  0.07,  0.27,  0.60,  0.26,  0.24,  3.64),
                    ("Grant Anderson", "MR",  0.02,  0.01,  0.00,  0.13,  0.61,   1.82,   2.67,  0.59,  0.10,  0.29,  0.56,  0.33,  0.30,  4.47),
                    ("Aaron Ashby",  "SU",  0.02,  0.02,  0.00,  0.12,  0.32,   0.95,   1.34,  0.26,  0.02,  0.13,  0.37,  0.12,  0.11,  3.01),
                    ("Chad Patrick", "SU",  0.02,  0.02,  0.00,  0.12,  0.32,   0.97,   1.38,  0.30,  0.05,  0.12,  0.31,  0.16,  0.14,  4.02),
                    ("Trevor Megill", "CL",  0.04,  0.07,  0.27,  0.00,  0.43,   1.30,   1.83,  0.36,  0.06,  0.17,  0.51,  0.19,  0.17,  3.55),
                ],
            },
        },
    }
    main_line = {
        'open_over': 1.866,
        'curr_over': 1.848,
        'open_under': 2.063,
        'curr_under': 2.087,
        'public_over': 51.0,
        'public_under': 49.0,
        'cash_over_visitante': 0.0,
        'cash_under_visitante': 0.0,
        'linea': 7.5,
    }

    return equipo_visitante, equipo_local, stats_partido, main_line


def main():
    equipo_visitante, equipo_local, mercado, totales = cargar_datos_partido()
    r = mlb.evaluar(mercado, totales, equipo_visitante, equipo_local)
    mlb.render(equipo_visitante, equipo_local, mercado, totales, r)


if __name__ == "__main__":
    main()
