import os
import types
_mpath = os.path.join(os.path.dirname(os.path.abspath(__file__)), "mlb2.py")
mlb = types.ModuleType("mlb2")
mlb.__file__ = _mpath
with open(_mpath, "r", encoding="utf-8") as _mf:
    exec(compile(_mf.read(), _mpath, "exec"), mlb.__dict__)


def cargar_datos_partido():
    fecha_partido = "21/08/2026"
    equipo_visitante = "Toronto Blue Jays"
    equipo_local = "New York Yankees"
    stats_partido = {
        # CF: 5+6+10+3+4 = 28   CC: 1+7+5+4+1 = 18
        "cf_cc_visitante": (28, 18),
        # CF: 6+5+3+4+1 = 19   CC: 1+3+1+3+4 = 12
        "cf_cc_local": (19, 12),
        "racha_visitante": ["G", "P", "G", "P", "G"],
        "racha_local": ["G", "G", "G", "G", "P"],
        "resultados_visitante": [(5, 1), (6, 7), (10, 5), (3, 4), (4, 1)],
        "resultados_local":     [(6, 1), (5, 3), (3, 1), (4, 3), (1, 4)],
        "visitante_all_cash": 46.0,
        "visitante_all_public": 12.0,
        "visitante_ratio": 0.72,
        "local_all_cash": 54.0,
        "local_all_public": 88.0,
        "local_ratio": 1.39,
        "visitante_spread_open":    1.96,
        "visitante_spread_current": 1.816,
        "visitante_spread_public":  30.0,
        "visitante_spread_cash":    46.0,
        "local_spread_open":        1.96,
        "local_spread_current":     2.128,
        "local_spread_public":      70.0,
        "local_spread_cash":        54.0,
        "fundamentales": {
            "lanzadores": {
                "visitante": {"nombre": "Fluharty", "mano": "L", "efe": 3.7,
                              "limite_pitches": 0,
                              "ultimas9": [
                                  (1.0, 0, 0, 0, 0, 3.71, 6, 7),    # 1 · 19/8 @ Rays         L 6-7
                                  (0.1, 0, 0, 0, 0, 3.78, 10, 5),   # 2 · 18/8 @ Rays         W 10-5
                                  (1.0, 0, 0, 0, 0, 3.81, 1, 4),    # 3 · 15/8 vs Yankees     W 1-4
                                  (0.2, 0, 0, 0, 0, 3.88, 1, 3),    # 4 · 14/8 vs Yankees     W 1-3
                                  (1.0, 0, 0, 0, 0, 3.94, 4, 6),    # 5 · 12/8 vs Red Sox     W 4-6
                                  (1.0, 0, 0, 0, 0, 4.02, 6, 7),    # 6 ·  9/8 @ Phillies     L 6-7
                                  (0.1, 0, 0, 0, 0, 4.11, 5, 4),    # 7 ·  7/8 @ Phillies     W 5-4
                                  (1.0, 0, 0, 0, 0, 4.14, 5, 4),    # 8 ·  5/8 @ Astros       W 5-4
                                  (1.0, 0, 0, 1, 0, 4.23, 2, 7),    # 9 ·  4/8 @ Astros       L 2-7
                              ],
                              "whip": 1.240, "fip": 3.64, "ip": 51.0, "g": 67,
                              "qs": 0, "k": 56, "baa": .230,
                              "estado": "", "ultimo_juego": "19/8/26"},
                "local":     {"nombre": "Schlittler", "mano": "R", "efe": 2.2,
                              "limite_pitches": 0,
                              "ultimas9": [
                                  (5.1, 1, 4, 3, 0, 2.19, 1, 4),    # 1 · 15/8 @ Blue Jays    L 1-4
                                  (7.0, 1, 3, 0, 1, 2.21, 1, 2),    # 2 ·  9/8 vs Braves      L 2-1
                                  (3.0, 4, 4, 5, 1, 2.26, 7, 13),   # 3 ·  3/8 vs Cardinals   L 13-7
                                  (6.1, 1, 2, 1, 0, 2.04, 5, 6),    # 4 · 29/7 @ White Sox    L 5-6
                                  (7.1, 0, 3, 0, 0, 2.07, 1, 0),    # 5 · 24/7 @ Phillies     W 1-0
                                  (4.1, 3, 6, 0, 0, 2.20, 2, 8),    # 6 · 19/7 vs Dodgers     L 8-2
                                  (6.2, 2, 4, 4, 2, 2.05, 4, 2),    # 7 · 11/7 @ Nationals   W 4-2
                                  (8.0, 1, 4, 0, 0, 2.01, 5, 1),    # 8 ·  6/7 @ Rays         W 5-1
                                  (4.0, 6, 7, 1, 4, 2.08, 3, 9),    # 9 · 30/6 vs Tigers      L 9-3
                              ],
                              "whip": 0.940, "fip": 2.63, "ip": 152.0, "g": 26,
                              "qs": 15, "k": 189, "baa": .200,
                              "estado": "", "ultimo_juego": "15/8/26"},
            },
            "bullpen": {
                "visitante": [
                    ("Bieber", 4.99, "48.2", 52, 24, 37),
                    ("Cease", 2.42, "137.2", 87, 59, 201),
                    ("Cellucci", 0.0, "0.0", 0, 0, 0),
                    ("Fisher", 3.57, "63.0", 44, 34, 57),
                    ("Fluharty", 3.78, "50.0", 43, 20, 55),
                    ("Little, B", 9.37, "16.1", 22, 17, 23),
                    ("Miles", 3.08, "79.0", 68, 20, 73),
                    ("Rogers, Ty", 1.57, "57.1", 46, 20, 29),
                    ("Sewald", 5.98, "40.2", 35, 9, 45),
                    ("Soriano, J", 3.23, "139.1", 114, 62, 136),
                    ("Varland, L", 1.26, "64.1", 45, 17, 79),
                    ("Woods Rich...", 6.00, "63.0", 73, 34, 35),
                ],
                "local": [
                    ("Bednar", 2.44, "55.1", 38, 18, 63),
                    ("Blackburn, P", 1.83, "69.0", 46, 26, 56),
                    ("Cole", 3.22, "86.2", 75, 19, 92),
                    ("Cruz, F", 2.79, "51.2", 37, 31, 63),
                    ("De los Santos", 0.64, "14.0", 11, 5, 11),
                    ("Hanner", 9.00, "1.0", 1, 0, 2),
                    ("Headrick", 1.57, "63.0", 53, 20, 78),
                    ("Hill, T", 4.53, "47.2", 45, 11, 21),
                    ("Rodón", 3.22, "50.1", 34, 28, 56),
                    ("Schlittler", 2.19, "152.0", 109, 34, 189),
                    ("Weathers", 3.56, "134.0", 122, 38, 140),
                    ("Yarbrough", 3.57, "45.1", 38, 19, 32),
                ],
            },

            # ================================================================
            # DATOS PROYECTADOS POR PARTIDO (modelo externo)
            # Generado por construir_ejecutor.py desde proy_O3.txt.
            # Ver el bloque [3c-bis] de mlb2.py. Conviven con las claves crudas
            # de arriba, no las sustituyen. Todo es POR PARTIDO.
            # La MANO del bateador no viene en la proyeccion: se sigue leyendo
            # de 'alineacion_*', que es lo unico que la alimenta.
            # ================================================================
            "alineacion_proj_visitante": [   # Toronto Blue Jays
                # ord  pa    ab    h     1B    2B    3B    HR    RBI   R     BB    K     SB    CS    AVG   OBP   SLG
                (1,  4.67,  4.14,  0.93,  0.73,  0.15,  0.01,  0.04,  0.27,  0.46,  0.50,  1.19,  0.14,  0.04, .225, .313, .299),   # Brett Bateman
                (2,  4.56,  4.18,  1.01,  0.72,  0.19,  0.01,  0.10,  0.41,  0.45,  0.34,  0.81,  0.03,  0.01, .242, .305, .363),   # Nathan Lukes
                (3,  4.46,  4.04,  1.01,  0.72,  0.16,  0.00,  0.13,  0.48,  0.43,  0.38,  0.65,  0.00,  0.00, .250, .320, .385),   # Alejandro Kirk
                (4,  4.35,  3.94,  0.91,  0.55,  0.19,  0.01,  0.17,  0.53,  0.46,  0.37,  1.15,  0.06,  0.02, .231, .304, .410),   # Jesús Sánchez
                (5,  4.25,  4.07,  1.03,  0.75,  0.20,  0.01,  0.08,  0.44,  0.37,  0.15,  0.50,  0.05,  0.02, .253, .285, .362),   # Ernie Clement
                (6,  4.14,  3.80,  0.82,  0.51,  0.15,  0.00,  0.16,  0.47,  0.40,  0.29,  1.16,  0.01,  0.01, .217, .281, .383),   # Kazuma Okamoto
                (7,  4.02,  3.64,  0.74,  0.47,  0.14,  0.01,  0.13,  0.38,  0.36,  0.36,  1.18,  0.02,  0.01, .204, .279, .352),   # Brandon Valenzuela
                (8,  3.91,  3.66,  0.82,  0.56,  0.14,  0.01,  0.12,  0.38,  0.36,  0.22,  1.16,  0.09,  0.03, .226, .276, .363),   # Charles McAdoo
                (9,  3.79,  3.52,  0.79,  0.61,  0.14,  0.01,  0.03,  0.25,  0.31,  0.24,  0.76,  0.12,  0.03, .224, .278, .297),   # Myles Straw
            ],
            "alineacion_proj_local": [   # New York Yankees
                # ord  pa    ab    h     1B    2B    3B    HR    RBI   R     BB    K     SB    CS    AVG   OBP   SLG
                (1,  4.53,  4.07,  0.98,  0.64,  0.18,  0.01,  0.15,  0.41,  0.55,  0.41,  1.14,  0.04,  0.01, .240, .316, .399),   # Paul Goldschmidt
                (2,  4.42,  4.15,  1.01,  0.71,  0.17,  0.01,  0.11,  0.38,  0.45,  0.22,  1.01,  0.06,  0.02, .243, .289, .373),   # Amed Rosario
                (3,  4.31,  3.89,  0.92,  0.58,  0.17,  0.01,  0.16,  0.46,  0.48,  0.35,  1.18,  0.04,  0.01, .237, .312, .409),   # Heliot Ramos
                (4,  4.21,  3.53,  0.86,  0.44,  0.15,  0.02,  0.25,  0.61,  0.57,  0.62,  0.97,  0.03,  0.01, .243, .365, .511),   # Ben Rice
                (5,  4.11,  3.63,  0.76,  0.50,  0.17,  0.01,  0.08,  0.39,  0.40,  0.41,  1.20,  0.09,  0.04, .209, .301, .328),   # George Lombard Jr.
                (6,  4.01,  3.30,  0.75,  0.39,  0.15,  0.01,  0.19,  0.54,  0.52,  0.66,  0.90,  0.06,  0.02, .226, .362, .455),   # Trent Grisham
                (7,  3.90,  3.44,  0.78,  0.40,  0.16,  0.01,  0.21,  0.57,  0.46,  0.41,  1.45,  0.10,  0.03, .227, .318, .462),   # Spencer Jones
                (8,  3.78,  3.35,  0.70,  0.49,  0.13,  0.00,  0.08,  0.35,  0.35,  0.32,  1.05,  0.28,  0.08, .209, .298, .320),   # José Caballero
                (9,  3.65,  3.38,  0.69,  0.50,  0.11,  0.00,  0.08,  0.36,  0.29,  0.23,  1.01,  0.03,  0.01, .204, .264, .305),   # Ali Sánchez
            ],
            "bullpen_proj": {
                "visitante": [   # Toronto Blue Jays
                    #  nombre        rol     W     L     SV    HLD   IP    Outs   BF     H     HR    BB    K     R     ER    ERA
                    ("Mason Fluharty", "OP",  0.16,  0.14,  0.00,  0.00,  1.00,   3.01,   4.50,  1.00,  0.18,  0.53,  0.91,  0.57,  0.52,  4.69),
                    ("Spencer Arrighetti", "PP",  0.16,  0.25,  0.00,  0.17,  5.24,  15.73,  22.36,  4.32,  0.81,  2.21,  6.45,  2.41,  2.21,  3.80),
                    ("Simeon Woods Richardson", "LR",  0.01,  0.02,  0.01,  0.10,  0.38,   1.14,   1.60,  0.35,  0.06,  0.13,  0.37,  0.16,  0.15,  3.51),
                    ("Paul Sewald",  "MR",  0.01,  0.01,  0.00,  0.10,  0.31,   0.94,   1.30,  0.27,  0.06,  0.09,  0.36,  0.14,  0.13,  3.78),
                    ("Brendon Little", "MR",  0.01,  0.01,  0.00,  0.09,  0.32,   0.96,   1.42,  0.28,  0.03,  0.21,  0.38,  0.14,  0.13,  3.55),
                    ("Braydon Fisher", "MR",  0.01,  0.01,  0.00,  0.10,  0.33,   1.00,   1.44,  0.29,  0.05,  0.15,  0.37,  0.16,  0.14,  3.90),
                    ("Tyler Rogers", "SU",  0.01,  0.03,  0.00,  0.10,  0.30,   0.91,   1.30,  0.31,  0.04,  0.09,  0.22,  0.14,  0.13,  3.88),
                    ("Spencer Miles", "SU",  0.01,  0.02,  0.00,  0.10,  0.30,   0.89,   1.26,  0.27,  0.04,  0.10,  0.32,  0.12,  0.11,  3.38),
                    ("Louis Varland", "CL",  0.04,  0.07,  0.24,  0.00,  0.43,   1.28,   1.75,  0.36,  0.05,  0.12,  0.52,  0.14,  0.13,  2.80),
                ],
                "local": [   # New York Yankees
                    #  nombre        rol     W     L     SV    HLD   IP    Outs   BF     H     HR    BB    K     R     ER    ERA
                    ("Cam Schlittler", "SP",  0.40,  0.24,  0.00,  0.00,  5.89,  17.66,  24.24,  5.01,  0.60,  1.70,  5.78,  2.17,  2.00,  3.05),
                    ("Ryan Yarbrough", "LR",  0.02,  0.03,  0.00,  0.21,  0.48,   1.43,   2.01,  0.46,  0.06,  0.15,  0.36,  0.18,  0.17,  3.16),
                    ("Paul Blackburn", "MR",  0.02,  0.01,  0.00,  0.10,  0.41,   1.22,   1.70,  0.39,  0.04,  0.12,  0.33,  0.16,  0.15,  3.33),
                    ("Tim Hill",     "MR",  0.01,  0.01,  0.00,  0.10,  0.40,   1.20,   1.81,  0.49,  0.04,  0.14,  0.20,  0.22,  0.20,  4.62),
                    ("Yerry De Los Santos", "MR",  0.01,  0.01,  0.00,  0.11,  0.41,   1.24,   1.78,  0.41,  0.04,  0.15,  0.31,  0.18,  0.17,  3.68),
                    ("Bradley Hanner", "MR",  0.02,  0.01,  0.00,  0.11,  0.41,   1.23,   1.75,  0.37,  0.05,  0.17,  0.34,  0.17,  0.16,  3.48),
                    ("Fernando Cruz", "SU",  0.02,  0.02,  0.00,  0.14,  0.34,   1.02,   1.42,  0.25,  0.03,  0.16,  0.38,  0.13,  0.12,  3.05),
                    ("Brent Headrick", "SU",  0.02,  0.02,  0.00,  0.14,  0.34,   1.03,   1.42,  0.29,  0.04,  0.12,  0.34,  0.12,  0.11,  3.01),
                    ("David Bednar", "CL",  0.04,  0.07,  0.30,  0.00,  0.49,   1.47,   2.02,  0.40,  0.05,  0.16,  0.52,  0.18,  0.16,  2.98),
                ],
            },
        },
    }
    main_line = {
        'open_over': 1.96,
        'curr_over': 2.176,
        'open_under': 1.96,
        'curr_under': 1.783,
        'public_over': 60.0,
        'public_under': 40.0,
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