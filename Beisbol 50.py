import os
import types
_mpath = os.path.join(os.path.dirname(os.path.abspath(__file__)), "mlb2.py")
mlb = types.ModuleType("mlb2")
mlb.__file__ = _mpath
with open(_mpath, "r", encoding="utf-8") as _mf:
    exec(compile(_mf.read(), _mpath, "exec"), mlb.__dict__)


def cargar_datos_partido():
    fecha_partido = "22/08/2026"
    equipo_visitante = "Los Angeles Angels"
    equipo_local = "Texas Rangers"
    stats_partido = {
        # CF: 18+2+3+0+1 = 24   CC: 3+3+1+3+0 = 10
        "cf_cc_visitante": (24, 10),
        # CF: 2+0+5+2+5 = 14   CC: 0+6+0+5+3 = 14
        "cf_cc_local": (14, 14),
        "racha_visitante": ["G", "P", "G", "P", "G"],
        "racha_local": ["G", "P", "G", "P", "G"],
        "resultados_visitante": [(18, 3), (2, 3), (3, 1), (0, 3), (1, 0)],
        "resultados_local":     [(2, 0), (0, 6), (5, 0), (2, 5), (5, 3)],
        "visitante_all_cash": 55.0,
        "visitante_all_public": 19.0,
        "visitante_ratio": 1.18,
        "local_all_cash": 45.0,
        "local_all_public": 81.0,
        "local_ratio": 0.84,
        "visitante_spread_open":    1.628,
        "visitante_spread_current": 1.576,
        "visitante_spread_public":  54.0,
        "visitante_spread_cash":    55.0,
        "local_spread_open":        2.461,
        "local_spread_current":     2.592,
        "local_spread_public":      46.0,
        "local_spread_cash":        45.0,
        "proyeccion": {
            "visitante": {"r": 3.59, "k_of": 11.01, "bb_of": 3.35,
                          "ip_staff": 8.67, "h_ac": 7.43, "bb_ac": 3.35,
                          "r_ac": 3.70, "er_ac": 3.41},
            "local":     {"r": 3.79, "k_of": 9.06, "bb_of": 3.18,
                          "ip_staff": 9.17, "h_ac": 7.53, "bb_ac": 3.18,
                          "r_ac": 3.51, "er_ac": 3.23},
        },
        "fundamentales": {
            "lanzadores": {
                "visitante": {"nombre": "Detmers", "mano": "L", "efe": 3.8,
                              "limite_pitches": 0,
                              "ultimas9": [
                                  (8.0, 0, 2, 0, 0, 3.78, 1, 0),    # 1 · 15/8 vs Royals        W 0-1
                                  (6.0, 1, 3, 4, 0, 4.00, 1, 4),    # 2 · 10/8 vs Rangers       L 4-1
                                  (4.0, 3, 4, 1, 2, 4.12, 2, 5),    # 3 · 5/8 @ Orioles         L 2-5
                                  (5.0, 2, 4, 1, 2, 4.03, 2, 3),    # 4 · 28/7 vs Astros        L 3-2
                                  (5.1, 1, 2, 2, 1, 4.05, 0, 1),    # 5 · 22/7 vs Cardinals     L 1-0
                                  (6.0, 0, 4, 0, 0, 4.16, 1, 2),    # 6 · 17/7 vs Tigers        L 2-1
                                  (4.0, 5, 7, 1, 3, 4.39, 6, 7),    # 7 · 9/7 @ Rangers         L 6-7
                                  (5.0, 5, 7, 3, 1, 4.13, 2, 5),    # 8 · 3/7 vs Red Sox        L 5-2
                                  (5.2, 2, 4, 3, 1, 3.88, 5, 2),    # 9 · 27/6 vs Athletics     W 2-5
                              ],
                              "whip": 1.060, "fip": 3.32, "ip": 143.0, "g": 25,
                              "qs": 10, "k": 167, "baa": .210,
                              "estado": "", "ultimo_juego": "15/8/26"},
                "local":     {"nombre": "Gore", "mano": "L", "efe": 4.5,
                              "limite_pitches": 0,
                              "ultimas9": [
                                  (5.2, 3, 8, 2, 1, 4.45, 5, 3),    # 1 · 15/8 @ Athletics     W 5-3
                                  (5.1, 1, 4, 2, 1, 4.43, 4, 1),    # 2 · 10/8 @ Angels        W 4-1
                                  (6.0, 0, 3, 3, 0, 4.55, 4, 0),    # 3 · 4/8 vs Giants        W 4-5
                                  (7.0, 3, 3, 0, 2, 4.77, 0, 3),    # 4 · 29/7 @ Rays          L 0-3
                                  (5.0, 3, 7, 2, 0, 4.82, 4, 5),    # 5 · 24/7 vs Mariners     W 4-5
                                  (5.2, 5, 6, 1, 2, 4.80, 7, 6),    # 6 · 18/7 @ Braves        W 7-6
                                  (4.0, 1, 2, 1, 1, 4.63, 5, 6),    # 7 · 12/7 vs Astros       W 5-6
                                  (5.0, 7, 9, 1, 2, 4.72, 13, 1),   # 8 · 8/7 vs Angels        L 13-1
                                  (5.0, 5, 7, 1, 1, 4.31, 4, 9),    # 9 · 1/7 @ Guardians      L 4-9
                              ],
                              "whip": 1.260, "fip": 3.82, "ip": 139.2, "g": 26,
                              "qs": 8, "k": 154, "baa": .230,
                              "estado": "", "ultimo_juego": "15/8/26"},
            },
            "bullpen": {
                "visitante": [
                    ("Detmers", 3.78, "143.0", 108, 43, 167),
                    ("Fermin", 3.24, "41.2", 34, 20, 49),
                    ("Fulmer", 0.00, "2.2", 2, 1, 4),
                    ("Johnson, R", 6.41, "60.1", 64, 29, 47),
                    ("Joyce", 0.00, "6.0", 1, 1, 8),
                    ("Klassen", 3.74, "21.2", 17, 18, 21),
                    ("Murphy", 2.08, "8.2", 4, 6, 6),
                    ("Peralta, S", 7.94, "5.2", 7, 3, 9),
                    ("Saucedo", 5.79, "9.1", 11, 2, 12),
                    ("Ureña", 2.80, "112.2", 81, 59, 109),
                    ("Watson, R", 4.27, "59.0", 56, 19, 47),
                    ("Weiman", 0.00, "5.0", 8, 0, 5),
                ],
                "local": [
                    ("Ahlstrom", 4.94, "27.1", 25, 8, 24),
                    ("Alexander, T", 3.42, "52.2", 54, 14, 46),
                    ("Gore", 4.45, "139.2", 125, 51, 154),
                    ("Gray", 3.19, "48.0", 43, 14, 50),
                    ("Junis", 2.63, "41.0", 36, 7, 30),
                    ("Latz", 1.77, "56.0", 26, 15, 58),
                    ("Montgomery", 10.50, "6.0", 12, 1, 4),
                    ("Quantrill", 3.44, "70.2", 63, 22, 49),
                    ("Rocker", 4.50, "116.0", 115, 47, 106),
                    ("Silseth", 2.89, "46.2", 40, 27, 55),
                    ("Winn, C", 5.95, "42.1", 48, 15, 42),
                    ("deGrom", 3.95, "120.2", 110, 31, 147),
                ],
            },

            # ================================================================
            # DATOS PROYECTADOS POR PARTIDO (modelo externo)
            # Generado por construir_ejecutor.py desde proy_W3.txt.
            # Ver el bloque [3c-bis] de mlb2.py. Conviven con las claves crudas
            # de arriba, no las sustituyen. Todo es POR PARTIDO.
            # La MANO del bateador no viene en la proyeccion: se sigue leyendo
            # de 'alineacion_*', que es lo unico que la alimenta.
            # ================================================================
            "alineacion_proj_visitante": [   # Los Angeles Angels
                # ord  pa    ab    h     1B    2B    3B    HR    RBI   R     BB    K     SB    CS    AVG   OBP   SLG
                (1,  4.65,  4.16,  0.95,  0.53,  0.22,  0.01,  0.18,  0.45,  0.57,  0.44,  1.33,  0.20,  0.07, .229, .310, .420),   # Zach Neto
                (2,  4.54,  3.63,  0.83,  0.47,  0.16,  0.00,  0.19,  0.46,  0.54,  0.89,  1.30,  0.07,  0.02, .228, .384, .428),   # Mike Trout
                (3,  4.45,  4.07,  0.89,  0.66,  0.14,  0.01,  0.08,  0.37,  0.34,  0.35,  1.05,  0.02,  0.01, .219, .286, .316),   # Moisés Ballesteros
                (4,  4.35,  3.99,  0.95,  0.64,  0.21,  0.00,  0.10,  0.45,  0.37,  0.33,  0.90,  0.04,  0.01, .237, .300, .365),   # Vaughn Grissom
                (5,  4.24,  3.91,  0.78,  0.45,  0.17,  0.01,  0.15,  0.46,  0.39,  0.31,  1.58,  0.09,  0.03, .198, .261, .363),   # Jose Siri
                (6,  4.13,  3.83,  0.83,  0.52,  0.19,  0.01,  0.13,  0.41,  0.36,  0.29,  1.20,  0.07,  0.02, .218, .276, .370),   # Denzer Guzman
                (7,  4.02,  3.72,  0.74,  0.51,  0.13,  0.01,  0.08,  0.31,  0.32,  0.27,  1.39,  0.12,  0.03, .197, .256, .302),   # Josh Lowe
                (8,  3.90,  3.59,  0.73,  0.45,  0.17,  0.00,  0.12,  0.36,  0.35,  0.28,  1.16,  0.01,  0.00, .204, .267, .348),   # Travis d'Arnaud
                (9,  3.77,  3.49,  0.72,  0.48,  0.13,  0.01,  0.10,  0.31,  0.36,  0.25,  1.11,  0.12,  0.04, .205, .264, .333),   # Oswald Peraza
            ],
            "alineacion_proj_local": [   # Texas Rangers
                # ord  pa    ab    h     1B    2B    3B    HR    RBI   R     BB    K     SB    CS    AVG   OBP   SLG
                (1,  4.50,  4.03,  0.92,  0.53,  0.23,  0.01,  0.16,  0.42,  0.52,  0.44,  0.96,  0.04,  0.01, .228, .308, .405),   # Justin Foscue
                (2,  4.38,  3.91,  0.88,  0.58,  0.14,  0.00,  0.17,  0.44,  0.49,  0.42,  1.17,  0.02,  0.01, .227, .311, .390),   # Corey Seager
                (3,  4.29,  3.70,  0.90,  0.51,  0.19,  0.01,  0.18,  0.50,  0.52,  0.56,  1.06,  0.12,  0.04, .242, .345, .447),   # Wyatt Langford
                (4,  4.19,  3.75,  0.87,  0.61,  0.14,  0.02,  0.10,  0.44,  0.41,  0.36,  1.11,  0.05,  0.02, .232, .312, .358),   # Brandon Nimmo
                (5,  4.09,  3.79,  0.90,  0.57,  0.21,  0.01,  0.11,  0.46,  0.41,  0.28,  1.09,  0.09,  0.03, .239, .295, .390),   # Ezequiel Duran
                (6,  3.98,  3.65,  0.85,  0.48,  0.17,  0.00,  0.20,  0.54,  0.42,  0.30,  1.05,  0.01,  0.00, .234, .297, .442),   # Jake Burger
                (7,  3.86,  3.59,  0.85,  0.54,  0.19,  0.00,  0.11,  0.40,  0.34,  0.25,  0.65,  0.05,  0.02, .236, .290, .383),   # Cody Freeman
                (8,  3.74,  3.45,  0.74,  0.48,  0.15,  0.00,  0.10,  0.35,  0.33,  0.26,  0.92,  0.01,  0.00, .214, .274, .351),   # Elias Díaz
                (9,  3.60,  3.16,  0.64,  0.45,  0.10,  0.02,  0.06,  0.26,  0.35,  0.37,  1.03,  0.13,  0.04, .202, .300, .307),   # Evan Carter
            ],
            "bullpen_proj": {
                "visitante": [   # Los Angeles Angels
                    #  nombre        rol     W     L     SV    HLD   IP    Outs   BF     H     HR    BB    K     R     ER    ERA
                    ("Reid Detmers", "SP",  0.33,  0.33,  0.00,  0.00,  5.69,  17.08,  23.85,  4.83,  0.80,  2.02,  6.29,  2.42,  2.23,  3.52),
                    ("Sammy Peralta", "LR",  0.02,  0.03,  0.00,  0.19,  0.58,   1.73,   2.44,  0.56,  0.07,  0.18,  0.45,  0.23,  0.21,  3.35),
                    ("Michael Fulmer", "MR",  0.01,  0.01,  0.00,  0.09,  0.32,   0.95,   1.37,  0.29,  0.05,  0.14,  0.31,  0.15,  0.14,  3.98),
                    ("Tayler Saucedo", "MR",  0.01,  0.01,  0.00,  0.09,  0.31,   0.94,   1.37,  0.29,  0.03,  0.15,  0.27,  0.14,  0.13,  3.67),
                    ("Blake Weiman", "MR",  0.01,  0.01,  0.00,  0.09,  0.31,   0.94,   1.32,  0.29,  0.04,  0.11,  0.25,  0.14,  0.12,  3.58),
                    ("Luke Murphy",  "MR",  0.01,  0.01,  0.00,  0.09,  0.31,   0.92,   1.33,  0.30,  0.05,  0.12,  0.25,  0.15,  0.14,  4.16),
                    ("Ryan Watson",  "SU",  0.02,  0.03,  0.01,  0.12,  0.35,   1.05,   1.50,  0.33,  0.05,  0.13,  0.30,  0.17,  0.15,  3.93),
                    ("José Fermin",  "SU",  0.02,  0.03,  0.01,  0.12,  0.34,   1.02,   1.49,  0.31,  0.05,  0.17,  0.37,  0.16,  0.15,  3.95),
                    ("Ben Joyce",    "CL",  0.04,  0.07,  0.26,  0.00,  0.46,   1.39,   1.96,  0.36,  0.05,  0.22,  0.54,  0.16,  0.15,  2.84),
                ],
                "local": [   # Texas Rangers
                    #  nombre        rol     W     L     SV    HLD   IP    Outs   BF     H     HR    BB    K     R     ER    ERA
                    ("MacKenzie Gore", "SP",  0.35,  0.28,  0.00,  0.00,  5.64,  16.91,  23.36,  4.40,  0.68,  2.21,  7.19,  2.13,  1.96,  3.13),
                    ("Jordan Montgomery", "LR",  0.03,  0.03,  0.00,  0.22,  0.61,   1.82,   2.45,  0.53,  0.07,  0.15,  0.60,  0.20,  0.19,  2.80),
                    ("Tyler Alexander", "MR",  0.02,  0.01,  0.00,  0.10,  0.43,   1.29,   1.81,  0.40,  0.06,  0.14,  0.41,  0.19,  0.18,  3.74),
                    ("Cole Winn",    "MR",  0.02,  0.01,  0.00,  0.10,  0.43,   1.30,   1.81,  0.36,  0.05,  0.15,  0.46,  0.16,  0.15,  3.11),
                    ("Peyton Gray",  "MR",  0.02,  0.01,  0.00,  0.09,  0.44,   1.31,   1.79,  0.37,  0.05,  0.12,  0.49,  0.17,  0.15,  3.13),
                    ("Robby Ahlstrom", "MR",  0.02,  0.01,  0.00,  0.10,  0.44,   1.31,   1.86,  0.37,  0.06,  0.20,  0.44,  0.19,  0.17,  3.53),
                    ("Jakob Junis",  "SU",  0.02,  0.02,  0.00,  0.13,  0.35,   1.05,   1.44,  0.31,  0.04,  0.08,  0.36,  0.14,  0.13,  3.21),
                    ("Chase Silseth", "SU",  0.03,  0.02,  0.00,  0.14,  0.36,   1.08,   1.50,  0.28,  0.04,  0.14,  0.43,  0.12,  0.11,  2.85),
                    ("Jacob Latz",   "CL",  0.04,  0.07,  0.29,  0.00,  0.49,   1.46,   2.04,  0.39,  0.06,  0.21,  0.61,  0.20,  0.18,  3.33),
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