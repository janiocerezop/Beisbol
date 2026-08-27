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
        # CF: 2+4+1+2+5 = 14   CC: 0+6+4+4+3 = 17
        "cf_cc_visitante": (14, 17),
        # CF: 7+5+22+6+4 = 44   CC: 4+7+0+2+1 = 14
        "cf_cc_local": (44, 14),
        "racha_visitante": ["G", "P", "P", "P", "G"],
        "racha_local": ["G", "P", "G", "G", "G"],
        "resultados_visitante": [(2, 0), (4, 6), (1, 4), (2, 4), (5, 3)],
        "resultados_local":     [(7, 4), (5, 7), (22, 0), (6, 2), (4, 1)],
        "visitante_all_cash": 55.0,
        "visitante_all_public": 26.0,
        "visitante_ratio": 1.22,
        "local_all_cash": 45.0,
        "local_all_public": 74.0,
        "local_ratio": 0.82,
        "visitante_spread_open":    1.581,
        "visitante_spread_current": 1.526,
        "visitante_spread_public":  51.0,
        "visitante_spread_cash":    55.0,
        "local_spread_open":        2.578,
        "local_spread_current":     2.74,
        "local_spread_public":      49.0,
        "local_spread_cash":        45.0,
        "proyeccion": {
            "visitante": {"r": 4.13, "k_of": 10.59, "bb_of": 3.72,
                          "ip_staff": 8.74, "h_ac": 7.44, "bb_ac": 3.09,
                          "r_ac": 3.46, "er_ac": 3.18},
            "local":     {"r": 3.54, "k_of": 9.76, "bb_of": 3.09,
                          "ip_staff": 9.17, "h_ac": 7.74, "bb_ac": 3.72,
                          "r_ac": 4.05, "er_ac": 3.72},
        },
        "fundamentales": {
            "lanzadores": {
                "visitante": {"nombre": "Chris Sale", "mano": "L", "efe": 2.2,
                              "limite_pitches": 0,
                              "ultimas9": [
                                  (6.0, 2, 8, 0, 0, 2.20,  1,  2),   # 1 · 21/8 @ Brewers       L 1-2
                                  (6.0, 1, 5, 0, 0, 2.16,  0,  2),   # 2 · 14/8 vs Diamondbacks L 2-0
                                  (6.0, 3, 5, 2, 0, 2.20,  4,  5),   # 3 ·  8/8 @ Yankees       L 4-5
                                  (6.0, 0, 2, 0, 0, 2.08,  1,  0),   # 4 · 29/7 @ Mets          W 1-0
                                  (6.0, 3, 5, 1, 0, 2.19,  6,  5),   # 5 · 23/7 vs Padres       W 5-6
                                  (7.0, 0, 2, 0, 0, 2.06, 15,  1),   # 6 · 17/7 vs Rangers      W 1-15
                                  (3.0, 0, 2, 1, 0, 2.20,  1,  2),   # 7 · 10/7 @ Cardinals     L 1-2
                                  (5.0, 3, 7, 2, 2, 2.27, 14,  3),   # 8 ·  4/7 vs Mets         W 3-14
                                  (6.0, 1, 8, 1, 0, 2.10,  2,  3),   # 9 · 28/6 @ Giants        L 2-3
                              ],
                              "whip": 1.030, "fip": 2.28, "ip": 135.0, "g": 23,
                              "qs": 16, "k": 166, "baa": .220,
                              "estado": "", "ultimo_juego": "21/8/26"},
                "local":     {"nombre": "Misiorowski", "mano": "R", "efe": 1.8,
                              "limite_pitches": 0,
                              "ultimas9": [
                                  (6.0, 1, 5, 1, 0, 1.75, 4, 1),   # 1 · 15/8 @ Dodgers        W 4-1
                                  (6.0, 3, 4, 1, 2, 1.76, 4, 3),   # 2 ·  9/8 vs Twins         W 3-4
                                  (7.0, 2, 2, 1, 1, 1.63, 0, 3),   # 3 ·  2/8 @ Angels        L 0-3
                                  (5.0, 1, 1, 0, 1, 1.58, 11, 2),  # 4 · 26/7 vs Rockies       W 2-11
                                  (4.0, 0, 4, 1, 0, 1.57, 8, 3),   # 5 · 20/7 vs Mets          W 3-8
                                  (7.0, 3, 3, 0, 2, 1.62, 4, 3),   # 6 ·  7/7 @ Cardinals      W 4-3
                                  (5.0, 1, 5, 0, 2, 1.47, 2, 7),   # 7 ·  2/7 vs Reds          L 7-2
                                  (6.0, 1, 2, 4, 1, 1.46, 6, 2),   # 8 · 26/6 vs Cubs          W 2-6
                                  (6.0, 2, 5, 1, 0, 1.45, 2, 3),   # 9 · 19/6 @ Braves         L 2-3
                              ],
                              "whip": 0.750, "fip": 2.18, "ip": 139.0, "g": 23,
                              "qs": 15, "k": 210, "baa": .150,
                              "estado": "", "ultimo_juego": "15/8/26"},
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
            # Generado por construir_ejecutor.py desde proy_M3.txt.
            # Ver el bloque [3c-bis] de mlb2.py. Conviven con las claves crudas
            # de arriba, no las sustituyen. Todo es POR PARTIDO.
            # La MANO del bateador no viene en la proyeccion: se sigue leyendo
            # de 'alineacion_*', que es lo unico que la alimenta.
            # ================================================================
            "alineacion_proj_visitante": [   # Atlanta Braves
                # ord  pa    ab    h     1B    2B    3B    HR    RBI   R     BB    K     SB    CS    AVG   OBP   SLG
                (1,  4.76,  4.13,  0.95,  0.61,  0.15,  0.01,  0.17,  0.46,  0.59,  0.56,  1.41,  0.21,  0.06, .229, .332, .395),   # Ronald Acuña Jr.
                (2,  4.65,  4.07,  0.93,  0.58,  0.14,  0.01,  0.19,  0.52,  0.55,  0.54,  1.18,  0.03,  0.01, .228, .325, .408),   # Drake Baldwin
                (3,  4.54,  3.86,  0.85,  0.44,  0.18,  0.01,  0.22,  0.58,  0.54,  0.65,  1.47,  0.02,  0.01, .221, .339, .443),   # Matt Olson
                (4,  4.44,  4.17,  1.01,  0.62,  0.19,  0.03,  0.17,  0.58,  0.47,  0.23,  1.15,  0.09,  0.03, .243, .288, .428),   # Michael Harris II
                (5,  4.33,  3.87,  0.85,  0.54,  0.17,  0.01,  0.13,  0.46,  0.42,  0.41,  0.92,  0.06,  0.02, .219, .302, .368),   # Ozzie Albies
                (6,  4.22,  3.99,  0.91,  0.67,  0.17,  0.01,  0.06,  0.36,  0.34,  0.20,  0.79,  0.04,  0.01, .229, .272, .324),   # Mauricio Dubón
                (7,  4.10,  3.67,  0.80,  0.54,  0.12,  0.02,  0.11,  0.39,  0.40,  0.38,  1.04,  0.02,  0.01, .218, .301, .354),   # Dominic Smith
                (8,  3.99,  3.65,  0.78,  0.49,  0.14,  0.01,  0.14,  0.42,  0.41,  0.28,  1.48,  0.03,  0.01, .214, .282, .371),   # Austin Riley
                (9,  3.88,  3.35,  0.68,  0.39,  0.14,  0.02,  0.13,  0.39,  0.43,  0.48,  1.17,  0.03,  0.01, .204, .312, .377),   # Mike Yastrzemski
            ],
            "alineacion_proj_local": [   # Milwaukee Brewers
                # ord  pa    ab    h     1B    2B    3B    HR    RBI   R     BB    K     SB    CS    AVG   OBP   SLG
                (1,  4.49,  4.12,  1.04,  0.62,  0.23,  0.01,  0.18,  0.51,  0.53,  0.36,  1.20,  0.16,  0.05, .253, .316, .446),   # Jackson Chourio
                (2,  4.38,  4.07,  0.82,  0.63,  0.12,  0.01,  0.05,  0.30,  0.36,  0.28,  1.42,  0.14,  0.04, .200, .256, .276),   # Brice Turang
                (3,  4.28,  3.75,  0.94,  0.60,  0.19,  0.01,  0.14,  0.46,  0.44,  0.50,  0.92,  0.03,  0.01, .252, .344, .418),   # William Contreras
                (4,  4.18,  3.82,  0.91,  0.57,  0.21,  0.01,  0.13,  0.47,  0.39,  0.33,  0.94,  0.00,  0.00, .239, .305, .397),   # Andrew Vaughn
                (5,  4.08,  3.67,  0.66,  0.45,  0.10,  0.01,  0.10,  0.35,  0.36,  0.34,  1.54,  0.07,  0.02, .181, .262, .296),   # Jake Bauers
                (6,  3.97,  3.53,  0.75,  0.43,  0.13,  0.01,  0.17,  0.45,  0.41,  0.38,  1.17,  0.01,  0.00, .211, .297, .402),   # Gary Sánchez
                (7,  3.85,  3.56,  0.83,  0.54,  0.18,  0.02,  0.08,  0.35,  0.35,  0.27,  0.86,  0.09,  0.03, .232, .290, .363),   # Joey Ortiz
                (8,  3.73,  3.38,  0.73,  0.51,  0.14,  0.02,  0.07,  0.33,  0.36,  0.32,  0.88,  0.11,  0.03, .217, .290, .332),   # Cooper Pratt
                (9,  3.61,  3.27,  0.79,  0.56,  0.16,  0.01,  0.05,  0.32,  0.35,  0.30,  0.83,  0.12,  0.04, .242, .312, .348),   # Luis Lara
            ],
            "bullpen_proj": {
                "visitante": [   # Atlanta Braves
                    #  nombre        rol     W     L     SV    HLD   IP    Outs   BF     H     HR    BB    K     R     ER    ERA
                    ("Chris Sale",   "SP",  0.40,  0.25,  0.00,  0.00,  5.76,  17.27,  23.74,  4.70,  0.60,  1.85,  6.85,  2.13,  1.96,  3.07),
                    ("Victor Mederos", "LR",  0.03,  0.03,  0.00,  0.24,  0.54,   1.61,   2.34,  0.52,  0.07,  0.23,  0.44,  0.24,  0.22,  3.68),
                    ("Brent Suter",  "MR",  0.01,  0.02,  0.01,  0.15,  0.43,   1.29,   1.89,  0.45,  0.06,  0.18,  0.33,  0.23,  0.21,  4.34),
                    ("Ray Kerr",     "MR",  0.01,  0.02,  0.01,  0.15,  0.44,   1.32,   1.93,  0.41,  0.05,  0.22,  0.47,  0.21,  0.19,  3.99),
                    ("Dylan Dodd",   "MR",  0.01,  0.02,  0.00,  0.15,  0.42,   1.26,   1.81,  0.41,  0.06,  0.16,  0.37,  0.20,  0.19,  3.97),
                    ("Dylan Lee",    "SU",  0.02,  0.03,  0.00,  0.14,  0.34,   1.01,   1.43,  0.29,  0.05,  0.14,  0.39,  0.14,  0.13,  3.51),
                    ("Didier Fuentes", "SU",  0.02,  0.02,  0.00,  0.13,  0.34,   1.02,   1.41,  0.27,  0.04,  0.12,  0.40,  0.13,  0.12,  3.11),
                    ("Raisel Iglesias", "CL",  0.04,  0.08,  0.29,  0.01,  0.48,   1.45,   2.02,  0.42,  0.06,  0.17,  0.52,  0.19,  0.17,  3.18),
                ],
                "local": [   # Milwaukee Brewers
                    #  nombre        rol     W     L     SV    HLD   IP    Outs   BF     H     HR    BB    K     R     ER    ERA
                    ("Jacob Misiorowski", "SP",  0.27,  0.33,  0.00,  0.00,  5.56,  16.67,  23.36,  4.35,  0.77,  2.30,  7.14,  2.35,  2.16,  3.50),
                    ("Bryse Wilson", "LR",  0.03,  0.03,  0.00,  0.17,  0.65,   1.96,   2.83,  0.70,  0.11,  0.20,  0.51,  0.32,  0.30,  4.07),
                    ("Antonio Senzatela", "MR",  0.02,  0.01,  0.00,  0.10,  0.61,   1.82,   2.64,  0.63,  0.10,  0.21,  0.49,  0.31,  0.29,  4.29),
                    ("DL Hall",      "MR",  0.03,  0.01,  0.00,  0.10,  0.60,   1.80,   2.59,  0.52,  0.07,  0.29,  0.62,  0.26,  0.24,  3.59),
                    ("Grant Anderson", "MR",  0.02,  0.02,  0.00,  0.10,  0.60,   1.81,   2.68,  0.59,  0.11,  0.30,  0.58,  0.34,  0.32,  4.71),
                    ("Aaron Ashby",  "SU",  0.02,  0.02,  0.00,  0.12,  0.35,   1.05,   1.48,  0.29,  0.03,  0.15,  0.40,  0.13,  0.12,  2.96),
                    ("Chad Patrick", "SU",  0.02,  0.03,  0.00,  0.11,  0.35,   1.04,   1.46,  0.31,  0.06,  0.11,  0.34,  0.16,  0.15,  3.82),
                    ("Trevor Megill", "CL",  0.05,  0.08,  0.25,  0.00,  0.45,   1.34,   1.89,  0.38,  0.07,  0.17,  0.53,  0.20,  0.18,  3.61),
                ],
            },
        },
    }
    main_line = {
        'open_over': 1.66,
        'curr_over': 1.866,
        'open_under': 2.14,
        'curr_under': 2.063,
        'public_over': 56.0,
        'public_under': 44.0,
        'cash_over_visitante': 0.0,
        'cash_under_visitante': 0.0,
        'linea': 5.5,
    }

    return equipo_visitante, equipo_local, stats_partido, main_line



def main():
    equipo_visitante, equipo_local, mercado, totales = cargar_datos_partido()
    r = mlb.evaluar(mercado, totales, equipo_visitante, equipo_local)
    mlb.render(equipo_visitante, equipo_local, mercado, totales, r)


if __name__ == "__main__":
    main()