import os
import types
_mpath = os.path.join(os.path.dirname(os.path.abspath(__file__)), "mlb2.py")
mlb = types.ModuleType("mlb2")
mlb.__file__ = _mpath
with open(_mpath, "r", encoding="utf-8") as _mf:
    exec(compile(_mf.read(), _mpath, "exec"), mlb.__dict__)


def cargar_datos_partido():
    fecha_partido = "22/08/2026"
    equipo_visitante = "Washington Nationals"
    equipo_local = "Texas Rangers"
    stats_partido = {
        # CF: 0+5+2+5+3 = 15   CC: 6+0+5+3+8 = 22
        "cf_cc_visitante": (15, 22),
        # CF: 6+0+3+4+1 = 14   CC: 0+5+4+5+4 = 18
        "cf_cc_local": (14, 18),
        "racha_visitante": ["P", "G", "P", "G", "P"],
        "racha_local": ["G", "P", "P", "P", "P"],
        "resultados_visitante": [(0, 6), (5, 0), (2, 5), (5, 3), (3, 8)],
        "resultados_local":     [(6, 0), (0, 5), (3, 4), (4, 5), (1, 4)],
        "visitante_open": 2.273,
        "visitante_current": 2.529,
        "visitante_all_cash": 51.0,
        "visitante_all_public": 30.0,
        "visitante_ratio": 1.03,
        "local_open": 1.722,
        "local_current": 1.6,
        "local_all_cash": 49.0,
        "local_all_public": 70.0,
        "local_ratio": 0.97,
        "visitante_spread_current": 1.701,
        "visitante_spread_public":  42.0,
        "visitante_spread_cash":    53.0,
        "local_spread_current":     2.312,
        "local_spread_public":      58.0,
        "local_spread_cash":        47.0,
        "proyeccion": {
            "visitante": {"r": 3.40, "k_of": 10.07, "bb_of": 2.04,
                          "ip_staff": 8.61, "h_ac": 8.01, "bb_ac": 3.83,
                          "r_ac": 4.03, "er_ac": 3.71},
            "local":     {"r": 4.12, "k_of": 7.21, "bb_of": 3.83,
                          "ip_staff": 9.16, "h_ac": 7.68, "bb_ac": 2.04,
                          "r_ac": 3.31, "er_ac": 3.05},
        },
        "fundamentales": {
            "lanzadores": {
                "visitante": {"nombre": "Alvarez", "mano": "L", "efe": 3.7,
                              "limite_pitches": 0,
                              "ultimas9": [
                                  (5.2, 2, 2, 1, 1, 3.72, 1, 4),   # 1 · 14/8 @ Mets       L 1-4
                                  (5.1, 1, 3, 1, 0, 3.76, 2, 8),   # 2 ·  8/8 vs Reds       W 2-8
                                  (6.1, 2, 3, 3, 0, 3.94, 3, 6),   # 3 ·  3/8 @ Phillies   L 3-6
                                  (4.1, 1, 4, 3, 0, 4.06, 2, 3),   # 4 · 27/7 vs Blue Jays  L 3-2
                                  (4.1, 3, 6, 3, 0, 4.22, 7, 3),   # 5 · 20/7 @ Rockies    W 7-3
                                  (2.0, 3, 4, 1, 0, 4.04, 3, 5),   # 6 · 12/7 vs Yankees   L 5-3
                                  (5.2, 5, 4, 5, 0, 3.64, 3, 6),   # 7 ·  7/7 vs Astros    L 6-3
                                  (4.2, 0, 2, 1, 0, 3.05, 10, 2),  # 8 ·  1/7 @ Red Sox    W 10-2
                                  (4.1, 2, 6, 3, 0, 3.44, 1, 3),   # 9 · 26/6 @ Orioles    L 1-3
                              ],
                              "whip": 1.330, "fip": 3.24, "ip": 75, "g": 18,
                              "qs": 1, "k": 69, "baa": .240,
                              "estado": "", "ultimo_juego": "14/8/26"},
                "local":     {"nombre": "deGrom", "mano": "R", "efe": 4.0,
                              "limite_pitches": 0,
                              "ultimas9": [
                                  (2.0, 2, 6, 1, 0, 3.95, 0, 7),   # 1 · 13/8 @ Angels       L 0-7
                                  (5.0, 1, 3, 1, 1, 3.87, 5, 1),   # 2 ·  8/8 vs Orioles      W 1-5
                                  (3.1, 5, 7, 4, 0, 3.96, 4, 5),   # 3 ·  1/8 @ Astros       L 4-5
                                  (5.0, 1, 7, 0, 0, 3.67, 4, 6),   # 4 · 26/7 vs Mariners    L 6-4
                                  (4.2, 5, 7, 2, 0, 3.76, 3, 10),  # 5 · 20/7 vs White Sox   L 10-3
                                  (5.0, 2, 5, 2, 0, 3.49, 8, 3),   # 6 ·  7/7 vs Angels      W 3-8
                                  (7.0, 2, 4, 0, 1, 3.48, 4, 2),   # 7 · 30/6 @ Guardians   W 4-2
                                  (6.0, 2, 4, 2, 0, 3.55, 2, 4),   # 8 · 24/6 @ Marlins     L 2-4
                                  (6.0, 6, 6, 2, 2, 3.59, 7, 9),   # 9 · 19/6 vs Padres      W 7-9
                              ],
                              "whip": 1.170, "fip": 3.21, "ip": 120.2, "g": 23,
                              "qs": 8, "k": 147, "baa": .240,
                              "estado": "", "ultimo_juego": "13/8/26"},
            },
            "bullpen": {
                "visitante": [
                    ("Beeter", 3.55, "38.0", 24, 24, 39),
                    ("Bird", 5.80, "35.2", 41, 13, 38),
                    ("Cavalli", 3.22, "142.2", 132, 42, 162),
                    ("Cosgrove", 3.75, "12.0", 12, 3, 10),
                    ("Dion", 3.14, "28.2", 25, 5, 34),
                    ("Irvin, J", 5.80, "71.1", 66, 31, 72),
                    ("Kent, J", 9.39, "7.2", 11, 8, 9),
                    ("Kranick", 6.39, "12.2", 17, 6, 7),
                    ("Lord", 4.04, "62.1", 53, 25, 57),
                    ("Ribalta", 3.41, "37.0", 29, 14, 33),
                    ("Tolman", 0.0, "0.0", 0, 0, 0),
                    ("Williams", 1.84, "14.2", 13, 3, 19),
                ],
                "local": [
                    ("Ahlstrom", 4.82, "28.0", 27, 8, 26),
                    ("Alexander, T", 3.29, "54.2", 55, 16, 47),
                    ("Bradford", 2.93, "15.1", 18, 4, 10),
                    ("Gore", 4.45, "139.2", 125, 51, 154),
                    ("Gray", 3.83, "49.1", 47, 16, 50),
                    ("Junis", 2.98, "42.1", 38, 7, 32),
                    ("Latz", 1.77, "56.0", 26, 15, 58),
                    ("Montgomer...", 7.88, "8.0", 13, 1, 6),
                    ("Quantrill", 3.13, "77.2", 67, 22, 54),
                    ("Rocker", 4.46, "121.0", 121, 48, 109),
                    ("Silseth", 2.83, "47.2", 40, 28, 55),
                    ("Winn, C", 5.93, "44.0", 50, 15, 42),
                ],
            },

            # ================================================================
            # DATOS PROYECTADOS POR PARTIDO (modelo externo)
            # Generado por construir_ejecutor.py desde proy_K3.txt.
            # Ver el bloque [3c-bis] de mlb2.py. Conviven con las claves crudas
            # de arriba, no las sustituyen. Todo es POR PARTIDO.
            # La MANO del bateador no viene en la proyeccion: se sigue leyendo
            # de 'alineacion_*', que es lo unico que la alimenta.
            # ================================================================
            "alineacion_proj_visitante": [   # Washington Nationals
                # ord  pa    ab    h     1B    2B    3B    HR    RBI   R     BB    K     SB    CS    AVG   OBP   SLG
                (1,  4.53,  4.26,  1.04,  0.65,  0.20,  0.07,  0.12,  0.40,  0.48,  0.23,  0.99,  0.13,  0.05, .244, .289, .408),   # Daylen Lile
                (2,  4.43,  4.09,  0.90,  0.50,  0.19,  0.01,  0.21,  0.50,  0.47,  0.30,  1.22,  0.02,  0.01, .221, .280, .425),   # Abimlelec Ortiz
                (3,  4.32,  4.04,  0.84,  0.48,  0.18,  0.00,  0.17,  0.44,  0.39,  0.24,  1.23,  0.02,  0.01, .208, .259, .383),   # Andrés Chaparro
                (4,  4.22,  3.93,  0.91,  0.60,  0.19,  0.03,  0.10,  0.36,  0.37,  0.26,  1.30,  0.10,  0.04, .231, .283, .369),   # José Tena
                (5,  4.11,  3.95,  0.86,  0.56,  0.16,  0.01,  0.13,  0.39,  0.35,  0.14,  1.33,  0.03,  0.01, .218, .249, .361),   # Brady House
                (6,  3.99,  3.80,  0.89,  0.59,  0.19,  0.00,  0.12,  0.37,  0.35,  0.18,  0.57,  0.03,  0.01, .236, .274, .381),   # Keibert Ruiz
                (7,  3.88,  3.64,  0.74,  0.47,  0.15,  0.01,  0.11,  0.34,  0.33,  0.20,  1.10,  0.10,  0.03, .204, .253, .344),   # Dylan Crews
                (8,  3.76,  3.42,  0.70,  0.54,  0.09,  0.03,  0.04,  0.23,  0.31,  0.33,  0.95,  0.27,  0.06, .203, .275, .278),   # Nasim Núñez
                (9,  3.65,  3.45,  0.72,  0.51,  0.11,  0.01,  0.09,  0.34,  0.32,  0.16,  1.32,  0.10,  0.03, .210, .253, .331),   # Andrew Pinckney
            ],
            "alineacion_proj_local": [   # Texas Rangers
                # ord  pa    ab    h     1B    2B    3B    HR    RBI   R     BB    K     SB    CS    AVG   OBP   SLG
                (1,  4.59,  3.90,  0.99,  0.61,  0.21,  0.01,  0.16,  0.49,  0.64,  0.66,  0.86,  0.17,  0.05, .254, .366, .437),   # Wyatt Langford
                (2,  4.47,  3.94,  0.95,  0.65,  0.14,  0.00,  0.15,  0.50,  0.52,  0.48,  0.90,  0.02,  0.01, .240, .331, .389),   # Corey Seager
                (3,  4.37,  3.97,  0.99,  0.60,  0.21,  0.00,  0.18,  0.58,  0.49,  0.37,  0.90,  0.01,  0.01, .250, .320, .442),   # Jake Burger
                (4,  4.27,  3.78,  0.97,  0.71,  0.15,  0.02,  0.10,  0.46,  0.45,  0.41,  0.85,  0.05,  0.02, .257, .342, .381),   # Brandon Nimmo
                (5,  4.16,  3.82,  0.97,  0.64,  0.22,  0.01,  0.09,  0.48,  0.44,  0.32,  0.84,  0.09,  0.03, .254, .315, .393),   # Ezequiel Duran
                (6,  4.06,  3.61,  0.85,  0.52,  0.21,  0.01,  0.11,  0.48,  0.43,  0.42,  0.69,  0.03,  0.01, .235, .320, .392),   # Justin Foscue
                (7,  3.95,  3.40,  0.72,  0.43,  0.16,  0.01,  0.12,  0.43,  0.41,  0.52,  0.80,  0.02,  0.01, .212, .323, .371),   # Danny Jansen
                (8,  3.84,  3.57,  0.90,  0.61,  0.19,  0.01,  0.09,  0.43,  0.40,  0.25,  0.50,  0.04,  0.02, .251, .304, .385),   # Cody Freeman
                (9,  3.71,  3.22,  0.71,  0.51,  0.12,  0.02,  0.07,  0.34,  0.40,  0.42,  0.84,  0.13,  0.04, .221, .324, .333),   # Evan Carter
            ],
            "bullpen_proj": {
                "visitante": [   # Washington Nationals
                    #  nombre        rol     W     L     SV    HLD   IP    Outs   BF     H     HR    BB    K     R     ER    ERA
                    ("Andrew Alvarez", "SP",  0.27,  0.38,  0.00,  0.00,  5.51,  16.54,  24.21,  5.24,  0.61,  2.58,  4.44,  2.68,  2.46,  4.02),
                    ("Trevor Williams", "LR",  0.02,  0.04,  0.00,  0.16,  0.70,   2.10,   2.88,  0.64,  0.11,  0.17,  0.59,  0.29,  0.27,  3.42),
                    ("Jake Bird",    "MR",  0.01,  0.01,  0.00,  0.08,  0.32,   0.97,   1.39,  0.29,  0.04,  0.14,  0.31,  0.15,  0.14,  3.91),
                    ("Max Kranick",  "MR",  0.01,  0.01,  0.00,  0.08,  0.31,   0.93,   1.33,  0.30,  0.05,  0.11,  0.22,  0.16,  0.14,  4.18),
                    ("Tom Cosgrove", "MR",  0.01,  0.01,  0.00,  0.08,  0.32,   0.97,   1.43,  0.30,  0.05,  0.16,  0.27,  0.17,  0.16,  4.37),
                    ("Erik Tolman",  "MR",  0.01,  0.01,  0.00,  0.07,  0.32,   0.96,   1.43,  0.30,  0.04,  0.18,  0.28,  0.16,  0.15,  4.14),
                    ("Orlando Ribalta", "SU",  0.02,  0.03,  0.00,  0.11,  0.34,   1.02,   1.49,  0.32,  0.06,  0.17,  0.30,  0.18,  0.17,  4.47),
                    ("Will Dion",    "SU",  0.01,  0.03,  0.00,  0.11,  0.35,   1.04,   1.44,  0.31,  0.05,  0.11,  0.31,  0.15,  0.14,  3.55),
                    ("Clayton Beeter", "CL",  0.04,  0.08,  0.23,  0.00,  0.42,   1.27,   1.84,  0.35,  0.05,  0.23,  0.45,  0.17,  0.16,  3.41),
                ],
                "local": [   # Texas Rangers
                    #  nombre        rol     W     L     SV    HLD   IP    Outs   BF     H     HR    BB    K     R     ER    ERA
                    ("Jacob deGrom", "SP",  0.42,  0.23,  0.00,  0.00,  6.07,  18.22,  24.04,  4.83,  0.75,  1.13,  7.13,  2.08,  1.92,  2.84),
                    ("Jordan Montgomery", "LR",  0.02,  0.02,  0.00,  0.19,  0.39,   1.16,   1.59,  0.37,  0.04,  0.08,  0.31,  0.13,  0.12,  2.78),
                    ("Tyler Alexander", "MR",  0.02,  0.01,  0.00,  0.10,  0.39,   1.16,   1.60,  0.37,  0.05,  0.09,  0.31,  0.16,  0.15,  3.41),
                    ("Cole Winn",    "MR",  0.02,  0.01,  0.00,  0.10,  0.38,   1.15,   1.63,  0.35,  0.05,  0.14,  0.36,  0.16,  0.15,  3.54),
                    ("Peyton Gray",  "MR",  0.02,  0.01,  0.00,  0.11,  0.39,   1.16,   1.60,  0.34,  0.05,  0.11,  0.39,  0.15,  0.14,  3.18),
                    ("Robby Ahlstrom", "MR",  0.01,  0.01,  0.00,  0.11,  0.39,   1.16,   1.63,  0.35,  0.04,  0.14,  0.34,  0.15,  0.14,  3.30),
                    ("Jakob Junis",  "SU",  0.03,  0.03,  0.00,  0.14,  0.34,   1.03,   1.43,  0.33,  0.05,  0.08,  0.30,  0.15,  0.14,  3.66),
                    ("Chase Silseth", "SU",  0.02,  0.02,  0.00,  0.13,  0.32,   0.97,   1.35,  0.27,  0.04,  0.12,  0.33,  0.12,  0.11,  3.14),
                    ("Jacob Latz",   "CL",  0.05,  0.07,  0.31,  0.00,  0.49,   1.47,   2.02,  0.40,  0.05,  0.16,  0.52,  0.18,  0.16,  2.98),
                ],
            },
        },
    }
    main_line = {
        'open_over': 1.81,
        'curr_over': 2.01,
        'open_under': 1.98,
        'curr_under': 1.78,
        'public_over': 62.0,
        'public_under': 38.0,
        'cash_over_visitante': 48.0,
        'cash_under_visitante': 52.0,
        'linea': 7.5,
    }

    return equipo_visitante, equipo_local, stats_partido, main_line


def main():
    equipo_visitante, equipo_local, mercado, totales = cargar_datos_partido()
    r = mlb.evaluar(mercado, totales, equipo_visitante, equipo_local)
    mlb.render(equipo_visitante, equipo_local, mercado, totales, r)


if __name__ == "__main__":
    main()
