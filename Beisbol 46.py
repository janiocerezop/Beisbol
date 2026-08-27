import os
import types
_mpath = os.path.join(os.path.dirname(os.path.abspath(__file__)), "mlb2.py")
mlb = types.ModuleType("mlb2")
mlb.__file__ = _mpath
with open(_mpath, "r", encoding="utf-8") as _mf:
    exec(compile(_mf.read(), _mpath, "exec"), mlb.__dict__)


def cargar_datos_partido():
    fecha_partido = "22/08/2026"
    equipo_visitante = "New York Mets"
    equipo_local = "Chicago White Sox"
    stats_partido = {
        # CF: 4+2+2+4+5 = 17   CC: 2+5+1+3+4 = 15
        "cf_cc_visitante": (17, 15),
        # CF: 0+3+3+5+7 = 18   CC: 2+0+4+7+5 = 18
        "cf_cc_local":     (18, 18),
        "racha_visitante": ["G", "P", "G", "G", "G"],
        "racha_local":     ["P", "G", "P", "P", "G"],
        "resultados_visitante": [(4, 2), (2, 5), (2, 1), (4, 3), (5, 4)],
        "resultados_local":     [(0, 2), (3, 0), (3, 4), (5, 7), (7, 5)],
        "visitante_all_cash": 54.0,
        "visitante_all_public": 23.0,
        "visitante_ratio": 1.11,
        "local_all_cash": 46.0,
        "local_all_public": 77.0,
        "local_ratio": 0.9,
        "visitante_spread_open":    1.628,
        "visitante_spread_current": 1.576,
        "visitante_spread_public":  55.0,
        "visitante_spread_cash":    54.0,
        "local_spread_open":        2.462,
        "local_spread_current":     2.592,
        "local_spread_public":      45.0,
        "local_spread_cash":        46.0,
        "proyeccion": {
            "visitante": {"r": 4.67, "k_of": 9.17, "bb_of": 3.64,
                          "ip_staff": 8.73, "h_ac": 7.57, "bb_ac": 3.68,
                          "r_ac": 3.93, "er_ac": 3.61},
            "local":     {"r": 4.00, "k_of": 9.21, "bb_of": 3.68,
                          "ip_staff": 9.16, "h_ac": 8.63, "bb_ac": 3.64,
                          "r_ac": 4.59, "er_ac": 4.22},
        },
        "fundamentales": {
            "lanzadores": {
                "visitante": {"nombre": "Manaea", "mano": "L", "efe": 4.2,
                              "limite_pitches": 0,
                              "ultimas9": [
                                  (6.1, 4, 6, 2, 2, 4.22, 5, 4),   # 1 · 15/8 vs Nationals    W 4-5
                                  (7.0, 1, 3, 0, 1, 4.13, 11, 1),  # 2 ·  9/8 @ Pirates      W 11-1
                                  (6.0, 2, 7, 5, 0, 4.33, 6, 2),   # 3 ·  4/8 @ Guardians    W 6-2
                                  (6.0, 2, 5, 2, 1, 4.42, 2, 3),   # 4 · 29/7 vs Braves       W 2-3
                                  (6.0, 1, 6, 2, 0, 4.52, 2, 4),   # 5 · 24/7 vs Dodgers      L 4-2
                                  (4.2, 4, 7, 2, 2, 4.75, 1, 6),   # 6 · 18/7 @ Phillies     L 1-6
                                  (7.0, 2, 6, 1, 2, 4.56, 7, 3),   # 7 ·  9/7 vs Royals       W 3-7
                                  (5.0, 6, 6, 1, 2, 5.16, 3, 14),  # 8 ·  4/7 @ Braves       L 3-14
                                  (5.2, 2, 3, 2, 0, 4.71, 1, 2),   # 9 · 29/6 @ Blue Jays    L 1-2
                              ],
                              "whip": 1.320, "fip": 4.31, "ip": 111.0, "g": 26,
                              "qs": 6, "k": 113, "baa": .260,
                              "estado": "", "ultimo_juego": "15/08/26"},
                "local":     {"nombre": "Burke, S", "mano": "R", "efe": 3.2,
                              "limite_pitches": 0,
                              "ultimas9": [
                                  (4.1, 4, 5, 3, 1, 3.15, 7, 5),   # 1 · 16/8 @ Tigers       W 7-5
                                  (7.0, 1, 3, 0, 1, 2.99, 4, 5),   # 2 · 11/8 vs Reds        L 5-4
                                  (4.1, 2, 5, 2, 1, 3.08, 0, 4),   # 3 ·  5/8 @ Red Sox      L 0-4
                                  (6.0, 0, 3, 2, 0, 3.04, 2, 1),   # 4 · 30/7 vs Yankees     W 1-2
                                  (6.0, 2, 4, 1, 0, 3.19, 1, 4),   # 5 · 25/7 vs Astros      L 4-1
                                  (6.2, 0, 2, 1, 0, 3.21, 3, 0),   # 6 · 19/7 @ Blue Jays    W 3-0
                                  (7.0, 1, 4, 0, 1, 3.41, 14, 1),  # 7 · 10/7 vs Athletics   W 1-14
                                  (6.0, 1, 7, 0, 1, 3.56, 3, 1),   # 8 ·  4/7 @ Guardians    W 3-1
                                  (5.1, 2, 4, 3, 0, 3.69, 8, 2),   # 9 · 29/6 @ Orioles      W 8-2
                              ],
                              "whip": 1.110, "fip": 3.48, "ip": 140.0, "g": 25,
                              "qs": 10, "k": 154, "baa": .220,
                              "estado": "", "ultimo_juego": "16/08/26"},
            },
            "bullpen": {
                "visitante": [
                    ("Duarte", 0.89, "20.1", 8, 5, 17),
                    ("Lavender", 0.00, "5.1", 1, 2, 6),
                    ("Manaea", 4.22, "111.0", 109, 37, 113),
                    ("McDermott", 6.35, "5.2", 5, 2, 4),
                    ("McLean", 3.34, "142.2", 111, 54, 162),
                    ("Núñez, D", 10.13, "5.1", 12, 0, 5),
                    ("Pintaro", 3.86, "18.2", 10, 9, 18),
                    ("Scott", 3.51, "84.2", 74, 35, 105),
                    ("Senga", 7.79, "49.2", 48, 34, 60),
                    ("Thornton", 3.04, "50.1", 43, 14, 36),
                    ("Warren, A", 4.63, "35.0", 34, 18, 37),
                    ("Yan", 1.59, "5.2", 5, 5, 7),
                ],
                "local": [
                    ("Brazobán", 2.87, "59.2", 38, 24, 52),
                    ("Burke, S", 3.15, "140.0", 113, 42, 154),
                    ("Castillo, L", 4.99, "115.1", 122, 36, 102),
                    ("Fedde", 4.51, "109.2", 115, 40, 77),
                    ("Hicks, J", 3.32, "38.0", 31, 25, 45),
                    ("Kay", 4.01, "121.1", 119, 44, 98),
                    ("Newcomb, S", 2.51, "68.0", 50, 25, 64),
                    ("Richards, T", 3.18, "56.2", 44, 18, 53),
                    ("Schweitzer", 2.59, "24.1", 22, 10, 13),
                    ("Smith, H", 1.93, "4.2", 1, 6, 7),
                    ("Taylor, G", 2.11, "64.0", 45, 20, 81),
                    ("Urquidy", 8.10, "10.0", 20, 2, 9),
                ],
            },

            # ================================================================
            # DATOS PROYECTADOS POR PARTIDO (modelo externo)
            # Generado por construir_ejecutor.py desde proy_S3.txt.
            # Ver el bloque [3c-bis] de mlb2.py. Conviven con las claves crudas
            # de arriba, no las sustituyen. Todo es POR PARTIDO.
            # La MANO del bateador no viene en la proyeccion: se sigue leyendo
            # de 'alineacion_*', que es lo unico que la alimenta.
            # ================================================================
            "alineacion_proj_visitante": [   # New York Mets
                # ord  pa    ab    h     1B    2B    3B    HR    RBI   R     BB    K     SB    CS    AVG   OBP   SLG
                (1,  4.83,  4.28,  1.08,  0.75,  0.19,  0.03,  0.11,  0.37,  0.63,  0.51,  1.19,  0.27,  0.08, .251, .335, .383),   # A.J. Ewing
                (2,  4.72,  4.11,  1.04,  0.63,  0.17,  0.02,  0.21,  0.59,  0.64,  0.54,  0.91,  0.13,  0.04, .252, .348, .461),   # Francisco Lindor
                (3,  4.60,  4.28,  1.15,  0.81,  0.20,  0.01,  0.14,  0.56,  0.49,  0.30,  0.84,  0.02,  0.01, .269, .320, .414),   # Bo Bichette
                (4,  4.49,  4.03,  1.03,  0.68,  0.16,  0.03,  0.17,  0.59,  0.53,  0.41,  0.98,  0.12,  0.04, .256, .333, .433),   # Carson Benge
                (5,  4.38,  3.88,  0.94,  0.57,  0.15,  0.02,  0.19,  0.61,  0.52,  0.44,  0.99,  0.05,  0.02, .243, .330, .444),   # Jared Young
                (6,  4.28,  3.92,  0.89,  0.57,  0.15,  0.00,  0.17,  0.51,  0.46,  0.32,  1.25,  0.15,  0.05, .227, .291, .395),   # Luis Robert Jr.
                (7,  4.17,  3.73,  0.88,  0.57,  0.13,  0.01,  0.17,  0.49,  0.47,  0.41,  1.09,  0.05,  0.02, .236, .317, .411),   # Brett Baty
                (8,  4.06,  3.70,  0.82,  0.54,  0.13,  0.01,  0.14,  0.44,  0.44,  0.34,  0.79,  0.07,  0.02, .223, .293, .380),   # Marcus Semien
                (9,  3.94,  3.54,  0.81,  0.49,  0.13,  0.00,  0.19,  0.50,  0.48,  0.36,  1.08,  0.01,  0.00, .229, .307, .431),   # Francisco Alvarez
            ],
            "alineacion_proj_local": [   # Chicago White Sox
                # ord  pa    ab    h     1B    2B    3B    HR    RBI   R     BB    K     SB    CS    AVG   OBP   SLG
                (1,  4.58,  3.96,  1.03,  0.73,  0.19,  0.00,  0.11,  0.38,  0.57,  0.57,  0.84,  0.08,  0.03, .259, .359, .392),   # Chase Meidroth
                (2,  4.46,  3.77,  0.72,  0.42,  0.08,  0.00,  0.21,  0.50,  0.55,  0.63,  1.60,  0.04,  0.02, .191, .316, .385),   # Munetaka Murakami
                (3,  4.36,  3.69,  0.93,  0.50,  0.22,  0.01,  0.21,  0.59,  0.56,  0.62,  0.75,  0.07,  0.02, .252, .366, .485),   # Miguel Vargas
                (4,  4.26,  3.93,  1.01,  0.56,  0.23,  0.01,  0.20,  0.65,  0.47,  0.29,  0.88,  0.01,  0.00, .255, .312, .474),   # Randal Grichuk
                (5,  4.16,  3.72,  0.72,  0.44,  0.11,  0.01,  0.17,  0.47,  0.41,  0.32,  1.37,  0.02,  0.01, .195, .279, .363),   # Colson Montgomery
                (6,  4.05,  3.72,  0.84,  0.52,  0.17,  0.01,  0.14,  0.41,  0.42,  0.32,  1.11,  0.16,  0.04, .226, .289, .388),   # Brenton Doyle
                (7,  3.93,  3.67,  0.94,  0.70,  0.17,  0.01,  0.06,  0.34,  0.36,  0.24,  0.70,  0.25,  0.08, .255, .305, .355),   # Luisangel Acuña
                (8,  3.81,  3.36,  0.69,  0.40,  0.13,  0.01,  0.14,  0.42,  0.39,  0.42,  1.08,  0.03,  0.01, .204, .298, .374),   # Jake Rogers
                (9,  3.69,  3.32,  0.70,  0.50,  0.12,  0.01,  0.06,  0.31,  0.34,  0.31,  0.84,  0.06,  0.02, .212, .291, .313),   # Tristan Peters
            ],
            "bullpen_proj": {
                "visitante": [   # New York Mets
                    #  nombre        rol     W     L     SV    HLD   IP    Outs   BF     H     HR    BB    K     R     ER    ERA
                    ("Sean Manaea",  "SP",  0.41,  0.28,  0.00,  0.00,  5.60,  16.81,  23.98,  5.00,  0.90,  2.21,  5.72,  2.71,  2.49,  4.00),
                    ("Chayce McDermott", "LR",  0.03,  0.03,  0.00,  0.27,  0.65,   1.95,   2.77,  0.51,  0.08,  0.34,  0.74,  0.25,  0.23,  3.23),
                    ("Jefry Yan",    "MR",  0.01,  0.01,  0.00,  0.11,  0.35,   1.04,   1.53,  0.28,  0.04,  0.23,  0.41,  0.16,  0.15,  3.84),
                    ("Dedniel Núñez", "MR",  0.01,  0.01,  0.00,  0.12,  0.35,   1.04,   1.47,  0.30,  0.05,  0.15,  0.36,  0.15,  0.13,  3.47),
                    ("Austin Warren", "MR",  0.01,  0.01,  0.00,  0.11,  0.33,   0.99,   1.42,  0.30,  0.05,  0.14,  0.33,  0.15,  0.14,  3.85),
                    ("Jonathan Pintaro", "MR",  0.01,  0.01,  0.01,  0.12,  0.35,   1.05,   1.51,  0.31,  0.05,  0.17,  0.36,  0.16,  0.15,  3.83),
                    ("Daniel Duarte", "SU",  0.02,  0.02,  0.01,  0.13,  0.32,   0.97,   1.36,  0.28,  0.04,  0.13,  0.32,  0.14,  0.13,  3.55),
                    ("Nate Lavender", "SU",  0.02,  0.02,  0.00,  0.13,  0.33,   0.99,   1.38,  0.25,  0.04,  0.15,  0.40,  0.13,  0.12,  3.26),
                    ("Kodai Senga",  "CL",  0.04,  0.07,  0.27,  0.00,  0.44,   1.33,   1.86,  0.35,  0.06,  0.19,  0.53,  0.15,  0.14,  2.88),
                ],
                "local": [   # Chicago White Sox
                    #  nombre        rol     W     L     SV    HLD   IP    Outs   BF     H     HR    BB    K     R     ER    ERA
                    ("Sean Burke",   "SP",  0.30,  0.36,  0.00,  0.00,  5.53,  16.59,  23.87,  5.24,  0.97,  2.16,  5.56,  2.89,  2.66,  4.33),
                    ("Erick Fedde",  "LR",  0.03,  0.03,  0.00,  0.19,  0.72,   2.15,   3.07,  0.74,  0.13,  0.23,  0.62,  0.35,  0.32,  4.06),
                    ("Huascar Brazobán", "MR",  0.02,  0.01,  0.00,  0.08,  0.48,   1.43,   2.07,  0.44,  0.06,  0.21,  0.45,  0.22,  0.21,  3.90),
                    ("Trevor Richards", "MR",  0.02,  0.01,  0.00,  0.09,  0.46,   1.39,   2.00,  0.44,  0.09,  0.19,  0.46,  0.24,  0.22,  4.27),
                    ("Hagen Smith",  "MR",  0.02,  0.01,  0.00,  0.08,  0.47,   1.40,   2.02,  0.37,  0.06,  0.26,  0.58,  0.20,  0.18,  3.47),
                    ("Tyler Schweitzer", "MR",  0.02,  0.01,  0.00,  0.08,  0.45,   1.36,   1.99,  0.49,  0.07,  0.16,  0.33,  0.23,  0.21,  4.20),
                    ("Sean Newcomb", "CC",  0.02,  0.02,  0.05,  0.01,  0.27,   0.80,   1.14,  0.24,  0.03,  0.11,  0.27,  0.11,  0.10,  3.56),
                    ("Bryan Hudson", "CC",  0.02,  0.03,  0.05,  0.01,  0.25,   0.75,   1.07,  0.22,  0.03,  0.10,  0.25,  0.11,  0.10,  3.62),
                    ("Jordan Hicks", "CC",  0.02,  0.03,  0.05,  0.01,  0.26,   0.78,   1.16,  0.26,  0.03,  0.12,  0.27,  0.13,  0.12,  4.21),
                    ("Grant Taylor", "CC",  0.02,  0.02,  0.06,  0.01,  0.27,   0.80,   1.09,  0.21,  0.03,  0.09,  0.33,  0.08,  0.08,  2.60),
                ],
            },
        },
    }
    main_line = {
        'open_over': 1.857,
        'curr_over': 1.857,
        'open_under': 2.063,
        'curr_under': 2.075,
        'public_over': 71.0,
        'public_under': 29.0,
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