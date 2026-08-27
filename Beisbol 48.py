import os
import types
_mpath = os.path.join(os.path.dirname(os.path.abspath(__file__)), "mlb2.py")
mlb = types.ModuleType("mlb2")
mlb.__file__ = _mpath
with open(_mpath, "r", encoding="utf-8") as _mf:
    exec(compile(_mf.read(), _mpath, "exec"), mlb.__dict__)

def cargar_datos_partido():
    fecha_partido = "22/08/2026"
    equipo_visitante = "Detroit Tigers"
    equipo_local = "Kansas City Royals"
    stats_partido = {
        "racha_visitante": ["P", "P", "G", "P", "P"],
        "racha_local": ["G", "G", "G", "G", "G"],
        "resultados_visitante": [(3, 4), (1, 4), (8, 5), (5, 7), (3, 4)],
        "resultados_local":     [(6, 2), (9, 7), (4, 3), (9, 5), (3, 0)],
        "visitante_all_cash": 40.0,
        "visitante_all_public": 79.0,
        "visitante_ratio": 0.79,
        "local_all_cash": 60.0,
        "local_all_public": 21.0,
        "local_ratio": 1.27,
        "visitante_spread_open":    2.312,
        "visitante_spread_current": 1.42,
        "visitante_spread_public":  51.0,
        "visitante_spread_cash":    40.0,
        "local_spread_open":        1.701,
        "local_spread_current":     2.69,
        "local_spread_public":      49.0,
        "local_spread_cash":        60.0,
        "fundamentales": {
            "lanzadores": {
                "visitante": {"nombre": "Melton", "mano": "R", "efe": 1.5,
                              "limite_pitches": 0,
                              "ultimas9": [
                                  (4.1, 3, 9, 1, 0, 1.71, 3, 4),    # 1 · 15/8 vs White Sox      L 4-3
                                  (6.0, 0, 4, 1, 0, 1.46, 3, 1),    # 2 ·  9/8 @ Giants         W 3-1
                                  (7.0, 0, 3, 2, 0, 1.58, 8, 0),    # 3 ·  4/8 @ Mariners       W 8-0
                                  (7.0, 0, 3, 2, 0, 1.75, 14, 0),   # 4 · 28/7 vs Orioles       W 0-14
                                  (5.0, 2, 5, 4, 1, 1.95, 3, 4),    # 5 · 23/7 vs Royals        W 3-4
                                  (5.2, 1, 4, 4, 0, 1.80, 2, 1),    # 6 · 17/7 @ Angels         W 2-1
                                  (5.1, 0, 4, 1, 0, 1.82, 6, 1),    # 7 ·  8/7 vs Athletics     W 1-6
                                  (6.1, 0, 2, 1, 0, 2.05, 6, 2),    # 8 ·  1/7 @ Yankees        W 6-2
                                  (6.0, 1, 2, 0, 1, 2.39, 1, 2),    # 9 · 25/6 vs Astros        L 2-1
                              ],
                              "whip": 0.960, "fip": 3.59, "ip": 84.1, "g": 14,
                              "qs": 8, "k": 73, "baa": .190,
                              "estado": "", "ultimo_juego": "15/8/26"},
                "local":     {"nombre": "Cameron", "mano": "L", "efe": 4.2,
                              "limite_pitches": 0,
                              "ultimas9": [
                                  (9.0, 0, 1, 1, 0, 4.16, 3, 0),    # 1 · 16/8 @ Angels         W 3-0
                                  (5.2, 4, 6, 2, 0, 4.45, 5, 6),    # 2 · 10/8 @ Dodgers        L 5-6
                                  (8.0, 1, 2, 1, 0, 4.37, 2, 1),    # 3 ·  5/8 vs Twins         W 1-2
                                  (8.0, 0, 1, 2, 0, 4.59, 3, 4),    # 4 · 30/7 @ Twins          L 3-4
                                  (7.0, 0, 2, 3, 0, 4.93, 1, 2),    # 5 · 24/7 @ Tigers         L 1-2
                                  (5.0, 7, 9, 2, 1, 5.28, 2, 19),   # 6 · 19/7 vs Padres        L 19-2
                                  (7.0, 5, 5, 2, 3, 4.89, 1, 6),    # 7 · 11/7 @ Orioles       L 1-6
                                  (5.0, 1, 6, 5, 0, 4.77, 15, 1),   # 8 ·  6/7 vs Phillies      W 1-15
                                  (3.2, 6, 9, 3, 2, 4.95, 4, 10),   # 9 · 30/6 vs Rays          L 10-4
                              ],
                              "whip": 1.220, "fip": 3.60, "ip": 138.1, "g": 24,
                              "qs": 8, "k": 126, "baa": .240,
                              "estado": "", "ultimo_juego": "16/8/26"},
            },

            # ================================================================
            # DATOS PROYECTADOS POR PARTIDO (modelo externo)
            # Generado por construir_ejecutor.py desde proy_U3.txt.
            # Ver el bloque [3c-bis] de mlb2.py. Conviven con las claves crudas
            # de arriba, no las sustituyen. Todo es POR PARTIDO.
            # La MANO del bateador no viene en la proyeccion: se sigue leyendo
            # de 'alineacion_*', que es lo unico que la alimenta.
            # ================================================================
            "alineacion_proj_visitante": [   # Detroit Tigers
                # ord  pa    ab    h     1B    2B    3B    HR    RBI   R     BB    K     SB    CS    AVG   OBP   SLG
                (1,  4.95,  4.30,  1.22,  0.82,  0.25,  0.00,  0.14,  0.52,  0.71,  0.63,  0.72,  0.03,  0.01, .285, .379, .446),   # Gleyber Torres
                (2,  4.84,  4.46,  1.22,  0.79,  0.27,  0.03,  0.13,  0.54,  0.62,  0.34,  0.91,  0.08,  0.02, .274, .330, .437),   # Hao-Yu Lee
                (3,  4.72,  4.13,  1.17,  0.82,  0.21,  0.04,  0.10,  0.54,  0.60,  0.56,  0.67,  0.09,  0.03, .283, .373, .425),   # Kevin McGonigle
                (4,  4.62,  4.28,  1.20,  0.71,  0.27,  0.02,  0.20,  0.78,  0.61,  0.30,  0.94,  0.00,  0.00, .281, .335, .492),   # Dillon Dingler
                (5,  4.51,  4.18,  1.16,  0.69,  0.24,  0.01,  0.22,  0.73,  0.60,  0.30,  0.91,  0.01,  0.00, .277, .330, .497),   # Eduardo Valencia
                (6,  4.40,  3.86,  0.98,  0.52,  0.25,  0.01,  0.19,  0.59,  0.58,  0.50,  1.04,  0.01,  0.00, .252, .343, .471),   # Spencer Torkelson
                (7,  4.29,  3.92,  1.03,  0.63,  0.25,  0.03,  0.12,  0.49,  0.51,  0.34,  1.00,  0.05,  0.02, .262, .326, .431),   # Ben Malgeri
                (8,  4.18,  3.75,  0.98,  0.69,  0.16,  0.06,  0.07,  0.47,  0.49,  0.38,  0.77,  0.08,  0.03, .262, .337, .394),   # Max Clark
                (9,  4.07,  3.87,  1.03,  0.70,  0.21,  0.01,  0.10,  0.51,  0.47,  0.15,  0.76,  0.06,  0.02, .266, .302, .407),   # Javier Báez
            ],
            "alineacion_proj_local": [   # Kansas City Royals
                # ord  pa    ab    h     1B    2B    3B    HR    RBI   R     BB    K     SB    CS    AVG   OBP   SLG
                (1,  4.71,  4.16,  1.07,  0.60,  0.26,  0.04,  0.16,  0.56,  0.69,  0.52,  1.09,  0.04,  0.01, .256, .343, .456),   # Carter Jensen
                (2,  4.59,  4.22,  1.27,  0.79,  0.28,  0.02,  0.18,  0.65,  0.68,  0.34,  0.70,  0.25,  0.08, .302, .358, .505),   # Bobby Witt Jr.
                (3,  4.48,  4.10,  1.18,  0.68,  0.25,  0.04,  0.21,  0.73,  0.61,  0.35,  0.91,  0.05,  0.02, .287, .349, .523),   # Jac Caglianone
                (4,  4.37,  4.13,  1.06,  0.68,  0.19,  0.01,  0.18,  0.65,  0.52,  0.18,  0.79,  0.00,  0.00, .257, .299, .439),   # Salvador Perez
                (5,  4.26,  3.77,  1.06,  0.62,  0.23,  0.04,  0.17,  0.58,  0.59,  0.46,  0.55,  0.02,  0.01, .282, .364, .498),   # Vinnie Pasquantino
                (6,  4.15,  3.75,  0.96,  0.64,  0.21,  0.03,  0.08,  0.42,  0.48,  0.36,  0.60,  0.05,  0.02, .256, .328, .394),   # Nick Loftin
                (7,  4.05,  3.81,  1.05,  0.66,  0.25,  0.02,  0.12,  0.54,  0.50,  0.22,  0.62,  0.03,  0.01, .277, .320, .452),   # Michael Massey
                (8,  3.94,  3.35,  0.89,  0.54,  0.21,  0.06,  0.08,  0.45,  0.53,  0.55,  0.74,  0.10,  0.04, .265, .375, .435),   # Isaac Collins
                (9,  3.83,  3.52,  0.94,  0.61,  0.20,  0.07,  0.07,  0.50,  0.47,  0.28,  0.69,  0.07,  0.02, .267, .325, .417),   # Kyle Isbel
            ],
            "bullpen_proj": {
                "visitante": [   # Detroit Tigers
                    #  nombre        rol     W     L     SV    HLD   IP    Outs   BF     H     HR    BB    K     R     ER    ERA
                    ("Troy Melton",  "SP",  0.36,  0.32,  0.00,  0.00,  5.51,  16.52,  24.49,  6.21,  0.85,  1.94,  4.12,  3.34,  3.07,  5.03),
                    ("Ty Madden",    "LR",  0.03,  0.03,  0.00,  0.24,  0.72,   2.17,   3.21,  0.78,  0.11,  0.30,  0.56,  0.40,  0.37,  4.59),
                    ("Jacob Waguespack", "MR",  0.01,  0.01,  0.01,  0.10,  0.35,   1.06,   1.59,  0.39,  0.05,  0.15,  0.28,  0.20,  0.19,  4.76),
                    ("Enmanuel De Jesus", "MR",  0.01,  0.01,  0.00,  0.11,  0.36,   1.08,   1.59,  0.39,  0.04,  0.13,  0.28,  0.18,  0.17,  4.12),
                    ("Tanner Rainey", "MR",  0.01,  0.01,  0.00,  0.11,  0.35,   1.06,   1.60,  0.36,  0.05,  0.20,  0.31,  0.21,  0.20,  5.05),
                    ("Drew Sommers", "MR",  0.01,  0.01,  0.01,  0.11,  0.36,   1.09,   1.58,  0.35,  0.03,  0.15,  0.34,  0.16,  0.14,  3.55),
                    ("Kyle Finnegan", "SU",  0.02,  0.03,  0.00,  0.11,  0.29,   0.87,   1.32,  0.32,  0.04,  0.14,  0.23,  0.18,  0.17,  5.10),
                    ("Tyler Holton", "SU",  0.02,  0.02,  0.00,  0.11,  0.31,   0.93,   1.33,  0.33,  0.03,  0.08,  0.24,  0.14,  0.13,  3.67),
                    ("Kenley Jansen", "CL",  0.03,  0.08,  0.23,  0.01,  0.38,   1.15,   1.69,  0.38,  0.06,  0.17,  0.34,  0.19,  0.18,  4.14),
                ],
                "local": [   # Kansas City Royals
                    #  nombre        rol     W     L     SV    HLD   IP    Outs   BF     H     HR    BB    K     R     ER    ERA
                    ("Noah Cameron", "SP",  0.34,  0.30,  0.00,  0.00,  5.47,  16.41,  24.28,  6.08,  0.80,  2.00,  4.56,  3.13,  2.88,  4.74),
                    ("Mason Black",  "LR",  0.03,  0.03,  0.00,  0.23,  0.75,   2.26,   3.32,  0.83,  0.11,  0.26,  0.59,  0.39,  0.36,  4.30),
                    ("Craig Kimbrel", "MR",  0.02,  0.01,  0.00,  0.10,  0.47,   1.41,   2.07,  0.46,  0.06,  0.21,  0.47,  0.24,  0.22,  4.25),
                    ("Jose Cuas",    "MR",  0.01,  0.01,  0.00,  0.10,  0.48,   1.45,   2.21,  0.54,  0.07,  0.22,  0.40,  0.29,  0.27,  5.03),
                    ("Alex Lange",   "MR",  0.02,  0.01,  0.00,  0.10,  0.48,   1.45,   2.14,  0.47,  0.05,  0.23,  0.50,  0.24,  0.22,  4.10),
                    ("Connor Thomas", "MR",  0.02,  0.01,  0.00,  0.10,  0.47,   1.40,   2.12,  0.57,  0.06,  0.18,  0.30,  0.28,  0.26,  4.95),
                    ("John Schreiber", "SU",  0.04,  0.03,  0.00,  0.23,  0.60,   1.79,   2.63,  0.62,  0.07,  0.23,  0.53,  0.31,  0.28,  4.29),
                    ("Nate Pearson", "CC",  0.02,  0.04,  0.12,  0.00,  0.20,   0.60,   0.90,  0.21,  0.03,  0.09,  0.19,  0.11,  0.10,  4.54),
                    ("Steven Cruz",  "CC",  0.02,  0.04,  0.12,  0.00,  0.21,   0.62,   0.91,  0.21,  0.03,  0.08,  0.21,  0.11,  0.10,  4.47),
                ],
            },
        },
    }
    main_line = {
        'open_over': 1.94,
        'curr_over': 2.087,
        'open_under': 1.98,
        'curr_under': 1.848,
        'public_over': 61.0,
        'public_under': 39.0,
        'linea': 8.5,
    }

    return equipo_visitante, equipo_local, stats_partido, main_line


def main():
    equipo_visitante, equipo_local, mercado, totales = cargar_datos_partido()
    r = mlb.evaluar(mercado, totales, equipo_visitante, equipo_local)
    mlb.render(equipo_visitante, equipo_local, mercado, totales, r)


if __name__ == "__main__":
    main()