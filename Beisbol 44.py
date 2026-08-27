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
    equipo_local = "Miami Marlins"
    stats_partido = {
        # CF: 0+6+0+3+4 = 13   CC: 2+0+5+4+5 = 16
        "cf_cc_visitante": (13, 16),
        # CF: 1+4+5+7+8 = 25   CC: 4+6+6+1+4 = 21
        "cf_cc_local": (25, 21),
        "racha_visitante": ["P", "G", "P", "P", "P"],
        "racha_local": ["P", "P", "P", "G", "G"],
        "resultados_visitante": [(0, 2), (6, 0), (0, 5), (3, 4), (4, 5)],
        "resultados_local":     [(1, 4), (4, 6), (5, 6), (7, 1), (8, 4)],
        "visitante_all_cash": 55.0,
        "visitante_all_public": 37.0,
        "visitante_ratio": 1.15,
        "local_all_cash": 45.0,
        "local_all_public": 63.0,
        "local_ratio": 0.87,
        "visitante_spread_open":    1.668,
        "visitante_spread_current": 1.617,
        "visitante_spread_public":  65.0,
        "visitante_spread_cash":    55.0,
        "local_spread_open":        2.376,
        "local_spread_current":     2.488,
        "local_spread_public":      35.0,
        "local_spread_cash":        45.0,
        "proyeccion": {
            "visitante": {"r": 4.48, "k_of": 7.04, "bb_of": 2.92,
                          "ip_staff": 8.70, "h_ac": 8.30, "bb_ac": 3.27,
                          "r_ac": 3.97, "er_ac": 3.65},
            "local":     {"r": 4.05, "k_of": 8.29, "bb_of": 3.27,
                          "ip_staff": 9.15, "h_ac": 9.23, "bb_ac": 2.92,
                          "r_ac": 4.40, "er_ac": 4.05},
        },
        "fundamentales": {
            "lanzadores": {
                "visitante": {"nombre": "Lord", "mano": "R", "efe": 4.0,
                              "limite_pitches": 0,
                              "ultimas9": [
                                  (0.2, 2, 1, 4, 0, 4.04, 4, 5),    # 1 · 15/8 @ Mets        L 4-5
                                  (2.2, 1, 2, 0, 0, 3.80, 7, 1),    # 2 ·  9/8 vs Reds        W 1-7
                                  (1.0, 0, 0, 0, 0, 3.81, 10, 4),   # 3 ·  5/8 @ Phillies    W 10-4
                                  (1.1, 5, 4, 1, 1, 3.88, 5, 11),   # 4 ·  5/7 vs Pirates     L 11-5
                                  (2.1, 0, 2, 2, 0, 3.18, 10, 2),   # 5 ·  1/7 @ Red Sox     W 10-2
                                  (2.2, 1, 2, 3, 0, 3.31, 1, 3),    # 6 · 26/6 @ Orioles     L 1-3
                                  (0.2, 6, 5, 1, 2, 3.31, 9, 14),   # 7 · 23/6 vs Phillies   L 14-9
                                  (3.0, 0, 2, 0, 0, 2.29, 4, 3),    # 8 · 20/6 @ Rays        W 4-3
                                  (3.0, 2, 2, 1, 0, 2.44, 7, 3),    # 9 · 15/6 vs Royals     W 3-7
                              ],
                              "whip": 1.250, "fip": 4.15, "ip": 62.1, "g": 30,
                              "qs": 0, "k": 57, "baa": .230,
                              "estado": "", "ultimo_juego": "15/08/26"},
                "local":     {"nombre": "Gusto", "mano": "R", "efe": 4.7,
                              "limite_pitches": 0,
                              "ultimas9": [
                                  (4.2, 2, 6, 0, 2, 4.70, 8, 4),    # 1 · 15/8 @ Reds        W 8-4
                                  (4.0, 2, 3, 1, 1, 4.78, 12, 3),   # 2 ·  9/8 vs Angels     W 3-12
                                  (6.0, 1, 5, 0, 1, 4.80, 2, 4),    # 3 ·  4/8 @ Braves      L 2-4
                                  (5.0, 6, 9, 2, 1, 5.31, 8, 6),    # 4 · 29/7 vs Phillies   W 6-8
                                  (3.1, 1, 2, 1, 0, 4.50, 2, 4),    # 5 · 24/7 vs Padres     L 4-2
                                  (2.0, 0, 0, 0, 0, 4.70, 3, 5),    # 6 · 21/7 @ Astros      L 3-5
                                  (2.1, 1, 3, 0, 0, 5.02, 6, 8),    # 7 · 18/7 @ Brewers     L 6-8
                                  (2.0, 0, 0, 0, 0, 5.13, 2, 3),    # 8 · 10/7 vs Guardians  L 3-2
                                  (3.0, 3, 4, 2, 1, 5.55, 4, 14),   # 9 ·  2/7 @ Rockies     L 4-14
                              ],
                              "whip": 1.320, "fip": 4.13, "ip": 53.2, "g": 16,
                              "qs": 1, "k": 49, "baa": .260,
                              "estado": "", "ultimo_juego": "15/08/26"},
            },
            "bullpen": {
                "visitante": [
                    ("Alvarez", 3.72, "75.0", 67, 33, 69),
                    ("Beeter", 3.55, "38.0", 24, 24, 39),
                    ("Bird", 6.15, "33.2", 40, 13, 35),
                    ("Cavalli", 3.36, "136.2", 129, 41, 151),
                    ("Cosgrove", 3.75, "12.0", 12, 3, 10),
                    ("Cruz, Y", 6.48, "8.1", 11, 6, 10),
                    ("Dion", 3.25, "27.2", 25, 5, 33),
                    ("Kent, J", 6.75, "4.0", 3, 5, 6),
                    ("Kranick", 7.59, "10.2", 15, 6, 6),
                    ("Lord", 4.04, "62.1", 53, 25, 57),
                    ("Ribalta", 3.41, "37.0", 29, 14, 33),
                    ("Williams", 2.38, "11.1", 11, 2, 14),
                ],
                "local": [
                    ("Ekness", 1.42, "12.2", 9, 7, 9),
                    ("Fairbanks", 5.87, "38.1", 33, 16, 54),
                    ("Faucher", 4.10, "52.2", 44, 31, 61),
                    ("Gibson, C", 5.66, "35.0", 38, 17, 30),
                    ("Gusto", 4.70, "53.2", 57, 14, 49),
                    ("Junk", 4.37, "92.2", 100, 26, 66),
                    ("King, Jo", 3.88, "48.2", 31, 17, 33),
                    ("Pérez, Eu", 3.23, "122.2", 87, 49, 133),
                    ("Petersen", 3.61, "52.1", 36, 22, 62),
                    ("Phillips", 3.67, "100.2", 96, 42, 79),
                    ("Vodnik", 5.14, "42.0", 46, 24, 31),
                    ("Zuber", 3.16, "25.2", 27, 5, 30),
                ],
            },

            # ================================================================
            # DATOS PROYECTADOS POR PARTIDO (modelo externo)
            # Generado por construir_ejecutor.py desde proy_Q3.txt.
            # Ver el bloque [3c-bis] de mlb2.py. Conviven con las claves crudas
            # de arriba, no las sustituyen. Todo es POR PARTIDO.
            # La MANO del bateador no viene en la proyeccion: se sigue leyendo
            # de 'alineacion_*', que es lo unico que la alimenta.
            # ================================================================
            "alineacion_proj_visitante": [   # Washington Nationals
                # ord  pa    ab    h     1B    2B    3B    HR    RBI   R     BB    K     SB    CS    AVG   OBP   SLG
                (1,  4.79,  4.42,  1.26,  0.79,  0.24,  0.11,  0.12,  0.55,  0.62,  0.32,  0.76,  0.14,  0.05, .285, .340, .474),   # Daylen Lile
                (2,  4.67,  4.09,  1.03,  0.73,  0.20,  0.03,  0.07,  0.44,  0.51,  0.50,  0.59,  0.07,  0.03, .252, .344, .367),   # Jorbit Vivas
                (3,  4.56,  4.20,  1.01,  0.62,  0.23,  0.00,  0.16,  0.59,  0.49,  0.30,  0.99,  0.02,  0.01, .241, .301, .414),   # Andrés Chaparro
                (4,  4.45,  4.02,  0.98,  0.55,  0.21,  0.02,  0.20,  0.63,  0.52,  0.38,  0.92,  0.02,  0.01, .244, .316, .455),   # Abimelec Ortiz
                (5,  4.34,  4.13,  1.02,  0.71,  0.18,  0.01,  0.12,  0.47,  0.42,  0.17,  1.10,  0.04,  0.01, .247, .283, .384),   # Brady House
                (6,  4.23,  3.94,  1.05,  0.70,  0.23,  0.01,  0.12,  0.46,  0.44,  0.25,  0.42,  0.04,  0.01, .267, .317, .420),   # Keibert Ruiz
                (7,  4.12,  3.82,  0.89,  0.59,  0.17,  0.01,  0.11,  0.41,  0.43,  0.24,  0.89,  0.12,  0.03, .233, .290, .373),   # Dylan Crews
                (8,  4.01,  3.56,  0.84,  0.66,  0.10,  0.04,  0.04,  0.31,  0.43,  0.43,  0.78,  0.32,  0.08, .236, .322, .318),   # Nasim Nuñez
                (9,  3.91,  3.61,  0.92,  0.68,  0.16,  0.02,  0.05,  0.41,  0.41,  0.24,  0.65,  0.16,  0.05, .254, .310, .354),   # Jacob Young
            ],
            "alineacion_proj_local": [   # Miami Marlins
                # ord  pa    ab    h     1B    2B    3B    HR    RBI   R     BB    K     SB    CS    AVG   OBP   SLG
                (1,  4.58,  3.98,  0.89,  0.62,  0.14,  0.04,  0.09,  0.33,  0.56,  0.52,  0.98,  0.26,  0.08, .225, .326, .347),   # Jakob Marsee
                (2,  4.47,  4.04,  0.90,  0.58,  0.18,  0.01,  0.13,  0.45,  0.49,  0.38,  1.49,  0.07,  0.02, .223, .297, .373),   # Owen Caissie
                (3,  4.36,  3.93,  0.92,  0.61,  0.15,  0.01,  0.15,  0.49,  0.48,  0.39,  1.26,  0.02,  0.01, .234, .311, .395),   # Griffin Conine
                (4,  4.26,  3.81,  1.11,  0.87,  0.17,  0.04,  0.04,  0.40,  0.47,  0.44,  0.53,  0.16,  0.05, .291, .367, .383),   # Xavier Edwards
                (5,  4.16,  3.88,  1.13,  0.80,  0.22,  0.02,  0.08,  0.53,  0.46,  0.27,  0.52,  0.14,  0.04, .290, .338, .422),   # Otto Lopez
                (6,  4.06,  3.62,  0.87,  0.50,  0.19,  0.01,  0.17,  0.59,  0.46,  0.41,  1.03,  0.08,  0.03, .241, .322, .439),   # Heriberto Hernández
                (7,  3.94,  3.65,  0.80,  0.54,  0.13,  0.01,  0.12,  0.46,  0.37,  0.25,  1.06,  0.02,  0.01, .218, .276, .358),   # Joe Mack
                (8,  3.82,  3.49,  0.85,  0.50,  0.21,  0.01,  0.13,  0.43,  0.40,  0.31,  0.74,  0.11,  0.03, .243, .307, .417),   # Agustín Ramírez
                (9,  3.69,  3.35,  0.82,  0.55,  0.18,  0.01,  0.08,  0.35,  0.35,  0.29,  0.70,  0.02,  0.01, .244, .315, .371),   # Leo Jiménez
            ],
            "bullpen_proj": {
                "visitante": [   # Washington Nationals
                    #  nombre        rol     W     L     SV    HLD   IP    Outs   BF     H     HR    BB    K     R     ER    ERA
                    ("Brad Lord",    "OP",  0.22,  0.13,  0.00,  0.00,  1.01,   3.04,   4.63,  1.09,  0.14,  0.53,  0.86,  0.62,  0.57,  5.06),
                    ("Will Dion",    "PP",  0.19,  0.19,  0.01,  0.22,  5.49,  16.48,  23.12,  5.09,  0.57,  1.71,  5.41,  2.29,  2.11,  3.45),
                    ("Trevor Williams", "LR",  0.01,  0.02,  0.01,  0.10,  0.30,   0.91,   1.29,  0.31,  0.04,  0.08,  0.27,  0.14,  0.12,  3.70),
                    ("Jake Bird",    "MR",  0.01,  0.01,  0.00,  0.09,  0.24,   0.71,   1.04,  0.22,  0.03,  0.11,  0.24,  0.11,  0.10,  3.99),
                    ("Max Kranick",  "MR",  0.00,  0.01,  0.00,  0.08,  0.22,   0.67,   0.98,  0.23,  0.04,  0.08,  0.17,  0.12,  0.11,  4.44),
                    ("Tom Cosgrove", "MR",  0.00,  0.01,  0.00,  0.09,  0.24,   0.71,   1.05,  0.24,  0.03,  0.11,  0.20,  0.12,  0.11,  4.17),
                    ("Erik Tolman",  "MR",  0.00,  0.01,  0.00,  0.08,  0.23,   0.70,   1.02,  0.21,  0.02,  0.12,  0.23,  0.10,  0.09,  3.51),
                    ("Orlando Ribalta", "SU",  0.02,  0.05,  0.00,  0.21,  0.53,   1.59,   2.34,  0.52,  0.07,  0.27,  0.47,  0.27,  0.25,  4.28),
                    ("Clayton Beeter", "CL",  0.03,  0.08,  0.25,  0.01,  0.42,   1.27,   1.88,  0.38,  0.05,  0.25,  0.47,  0.18,  0.17,  3.60),
                ],
                "local": [   # Miami Marlins
                    #  nombre        rol     W     L     SV    HLD   IP    Outs   BF     H     HR    BB    K     R     ER    ERA
                    ("Ryan Gusto",   "SP",  0.32,  0.33,  0.00,  0.00,  5.79,  17.37,  24.74,  5.84,  0.71,  1.67,  4.26,  2.79,  2.57,  3.99),
                    ("Josh Ekness",  "LR",  0.02,  0.02,  0.00,  0.16,  0.55,   1.64,   2.34,  0.51,  0.05,  0.21,  0.44,  0.21,  0.20,  3.26),
                    ("Michael Petersen", "MR",  0.02,  0.01,  0.00,  0.09,  0.43,   1.29,   1.78,  0.36,  0.04,  0.14,  0.40,  0.16,  0.15,  3.06),
                    ("John King",    "MR",  0.02,  0.01,  0.00,  0.09,  0.42,   1.26,   1.81,  0.46,  0.03,  0.11,  0.26,  0.18,  0.17,  3.63),
                    ("Victor Vodnik", "MR",  0.02,  0.01,  0.00,  0.08,  0.43,   1.30,   1.87,  0.41,  0.03,  0.18,  0.37,  0.19,  0.17,  3.55),
                    ("Cade Gibson",  "MR",  0.02,  0.01,  0.00,  0.08,  0.44,   1.32,   1.93,  0.46,  0.03,  0.16,  0.30,  0.20,  0.19,  3.87),
                    ("Calvin Faucher", "SU",  0.02,  0.02,  0.00,  0.11,  0.33,   0.98,   1.38,  0.28,  0.03,  0.12,  0.31,  0.13,  0.12,  3.30),
                    ("Tyler Zuber",  "SU",  0.03,  0.02,  0.00,  0.12,  0.34,   1.01,   1.42,  0.31,  0.04,  0.11,  0.30,  0.14,  0.13,  3.55),
                    ("Pete Fairbanks", "CL",  0.05,  0.06,  0.26,  0.00,  0.44,   1.31,   1.81,  0.37,  0.04,  0.13,  0.44,  0.16,  0.15,  3.09),
                ],
            },
        },
    }
    main_line = {
        'open_over': 1.71,
        'curr_over': 1.929,
        'open_under': 2.06,
        'curr_under': 1.992,
        'public_over': 81.0,
        'public_under': 19.0,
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
