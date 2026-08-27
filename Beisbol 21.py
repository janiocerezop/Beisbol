import os
import types
_mpath = os.path.join(os.path.dirname(os.path.abspath(__file__)), "mlb2.py")
mlb = types.ModuleType("mlb2")
mlb.__file__ = _mpath
with open(_mpath, "r", encoding="utf-8") as _mf:
    exec(compile(_mf.read(), _mpath, "exec"), mlb.__dict__)


def cargar_datos_partido():
    fecha_partido = "23/08/2026"
    equipo_visitante = "Washington Nationals"
    equipo_local = "Miami Marlins"
    stats_partido = {
        # CF: 2+0+6+0+3 = 11   CC: 3+2+0+5+4 = 14
        "cf_cc_visitante": (11, 14),
        # CF: 3+1+4+5+7 = 20   CC: 2+4+6+6+1 = 19
        "cf_cc_local": (20, 19),
        "racha_visitante": ["P", "P", "G", "P", "P"],
        "racha_local": ["G", "P", "P", "P", "G"],
        "resultados_visitante": [(2, 3), (0, 2), (6, 0), (0, 5), (3, 4)],
        "resultados_local":     [(3, 2), (1, 4), (4, 6), (5, 6), (7, 1)],
        "visitante_all_cash": 50.0,
        "visitante_all_public": 15.0,
        "visitante_ratio": 0.9,
        "local_all_cash": 50.0,
        "local_all_public": 85.0,
        "local_ratio": 1.11,
        "visitante_spread_open":    1.742,
        "visitante_spread_current": 1.731,
        "visitante_spread_public":  28.0,
        "visitante_spread_cash":    50.0,
        "local_spread_open":        2.24,
        "local_spread_current":     2.259,
        "local_spread_public":      72.0,
        "local_spread_cash":        50.0,
        "proyeccion": {
            "visitante": {"r": 3.60, "k_of": 10.21, "bb_of": 2.93,
                          "ip_staff": 8.56, "h_ac": 8.84, "bb_ac": 3.37,
                          "r_ac": 4.59, "er_ac": 4.22},
            "local":     {"r": 4.67, "k_of": 7.28, "bb_of": 3.37,
                          "ip_staff": 9.15, "h_ac": 7.87, "bb_ac": 2.93,
                          "r_ac": 3.52, "er_ac": 3.24},
        },
        "fundamentales": {
            "lanzadores": {
                "visitante": {"nombre": "Jackson Kent", "mano": "L", "efe": 8.0,
                              "limite_pitches": 0,
                              "ultimas9": [
                                  (4.2, 3, 4, 3, 0, 8.03,  2,  6),   # 1 · 23/8 @ Marlins  L 2-6
                                  (3.2, 5, 8, 3, 1, 9.39,  0,  5),   # 2 · 18/8 @ Rangers  L 0-5
                                  (4.0, 3, 3, 5, 0, 6.75,  6, 12),   # 3 · 12/8 vs Cubs    L 12-6
                                  (4.1, 4, 5, 4, 0, 8.70,  3,  5),   # 4 · SIN FECHA NI RIVAL — no verificable
                                  (4.1, 4, 5, 4, 0, 8.70,  4,  3),   # 5 · SIN FECHA NI RIVAL — no verificable
                              ],
                              "whip": 2.110, "fip": 4.58, "ip": 12.1, "g": 3,
                              "qs": 0, "k": 14, "baa": .300,
                              "estado": "", "ultimo_juego": "23/8/26"},
                "local":     {"nombre": "Janson Junk", "mano": "R", "efe": 4.2,
                              "limite_pitches": 0,
                              "ultimas9": [
                                  (1.0, 0,  0, 0, 0, 4.21,  4,  0),   # 1 · 26/8 vs Red Sox    W 0-4
                                  (4.2, 1,  2, 0, 0, 4.25,  6,  2),   # 2 · 23/8 vs Nationals  W 2-6
                                  (5.0, 2,  8, 2, 0, 4.37,  5,  6),   # 3 · 17/8 @ Phillies    L 5-6
                                  (6.0, 2,  4, 1, 0, 4.41,  8,  2),   # 4 · 12/8 vs Pirates    W 2-8
                                  (3.0, 2,  5, 1, 1, 4.63,  3, 11),   # 5 ·  6/8 @ Braves      L 3-11
                                  (5.0, 1,  3, 2, 0, 4.58,  5,  2),   # 6 · 31/7 @ Mets        W 5-2
                                  (4.2, 1,  7, 0, 0, 4.89,  3,  5),   # 7 · 26/7 vs Padres     L 5-3
                                  (4.0, 6,  5, 3, 2, 5.09,  5,  8),   # 8 · 20/7 @ Astros      L 5-8
                              ],
                              "whip": 1.300, "fip": 4.21, "ip": 98.1, "g": 20,
                              "qs": 3, "k": 68, "baa": .270,
                              "estado": "", "ultimo_juego": "26/8/26"},
            },
            "bullpen": {
                "visitante": [
                    ("Alvarez", 3.60, "80.0", 71, 36, 74),
                    ("Beeter", 3.63, "39.2", 27, 28, 40),
                    ("Bird", 5.80, "35.2", 41, 13, 38),
                    ("Cavalli", 3.22, "142.2", 132, 42, 162),
                    ("Cosgrove", 5.40, "13.1", 15, 3, 11),
                    ("Dion", 2.84, "31.2", 26, 7, 38),
                    ("Kent, J", 9.39, "7.2", 11, 8, 9),
                    ("Kranick", 6.39, "12.2", 17, 6, 7),
                    ("Lord", 3.88, "65.0", 53, 26, 58),
                    ("Ribalta", 3.20, "39.1", 30, 15, 37),
                    ("Tolman", 0.0, "0.0", 0, 0, 0),
                    ("Williams", 1.84, "14.2", 13, 3, 19),
                ],
                "local": [
                    ("Alcantara, S", 3.46, "176.2", 161, 47, 131),
                    ("Ekness", 1.32, "13.2", 10, 7, 9),
                    ("Fairbanks", 5.95, "39.1", 34, 17, 56),
                    ("Faucher", 4.05, "53.1", 44, 31, 61),
                    ("Gibson, C", 5.40, "36.2", 38, 17, 32),
                    ("Gusto", 4.37, "57.2", 62, 15, 51),
                    ("Junk", 4.37, "92.2", 100, 26, 66),
                    ("King, Jo", 3.99, "49.2", 33, 17, 33),
                    ("Petersen", 3.61, "52.1", 36, 22, 62),
                    ("Phillips", 3.67, "100.2", 96, 42, 79),
                    ("Vodnik", 5.02, "43.0", 46, 24, 31),
                    ("Zuber", 3.42, "26.1", 29, 6, 30),
                ],
            },

            # ================================================================
            # DATOS PROYECTADOS POR PARTIDO (modelo externo)
            # Generado por construir_ejecutor.py desde proy_D4.txt.
            # Ver el bloque [3c-bis] de mlb2.py. Conviven con las claves crudas
            # de arriba, no las sustituyen. Todo es POR PARTIDO.
            # La MANO del bateador no viene en la proyeccion: se sigue leyendo
            # de 'alineacion_*', que es lo unico que la alimenta.
            # ================================================================
            "alineacion_proj_visitante": [   # Washington Nationals
                # ord  pa    ab    h     1B    2B    3B    HR    RBI   R     BB    K     SB    CS    AVG   OBP   SLG
                (1,  4.80,  4.47,  1.32,  0.82,  0.25,  0.12,  0.13,  0.58,  0.67,  0.28,  0.68,  0.14,  0.05, .295, .344, .493),   # Daylen Lile
                (2,  4.69,  4.28,  1.09,  0.62,  0.23,  0.02,  0.22,  0.66,  0.59,  0.36,  0.87,  0.02,  0.01, .254, .319, .471),   # Abimelac Ortiz
                (3,  4.58,  4.29,  1.04,  0.70,  0.20,  0.01,  0.13,  0.50,  0.47,  0.22,  0.92,  0.12,  0.04, .243, .290, .384),   # Dylan Crews
                (4,  4.47,  4.20,  1.13,  0.75,  0.24,  0.01,  0.13,  0.54,  0.48,  0.23,  0.42,  0.05,  0.01, .268, .313, .419),   # Keibert Ruiz
                (5,  4.36,  4.01,  1.09,  0.71,  0.22,  0.05,  0.11,  0.47,  0.49,  0.32,  0.95,  0.11,  0.04, .271, .329, .429),   # José Tena
                (6,  4.25,  3.79,  0.96,  0.68,  0.19,  0.03,  0.07,  0.41,  0.44,  0.40,  0.51,  0.06,  0.02, .254, .335, .373),   # Jorbit Vivas
                (7,  4.14,  3.87,  0.92,  0.58,  0.19,  0.00,  0.14,  0.52,  0.44,  0.23,  0.84,  0.02,  0.00, .237, .288, .401),   # Andrés Chaparro
                (8,  4.02,  3.61,  0.87,  0.67,  0.11,  0.05,  0.04,  0.34,  0.43,  0.39,  0.72,  0.30,  0.08, .242, .319, .332),   # Nasim Nuñez
                (9,  3.91,  3.65,  0.98,  0.74,  0.16,  0.02,  0.05,  0.41,  0.44,  0.21,  0.61,  0.17,  0.05, .269, .319, .368),   # Jacob Young
            ],
            "alineacion_proj_local": [   # Miami Marlins
                # ord  pa    ab    h     1B    2B    3B    HR    RBI   R     BB    K     SB    CS    AVG   OBP   SLG
                (1,  4.61,  4.27,  1.25,  0.88,  0.25,  0.03,  0.09,  0.39,  0.61,  0.32,  0.53,  0.19,  0.06, .292, .344, .425),   # Otto Lopez
                (2,  4.50,  4.05,  1.03,  0.62,  0.26,  0.01,  0.15,  0.50,  0.59,  0.42,  0.80,  0.14,  0.04, .255, .329, .434),   # Agustín Ramírez
                (3,  4.39,  3.87,  0.96,  0.56,  0.20,  0.01,  0.18,  0.59,  0.57,  0.49,  1.01,  0.09,  0.03, .247, .336, .447),   # Heriberto Hernández
                (4,  4.28,  3.80,  1.15,  0.91,  0.17,  0.03,  0.04,  0.47,  0.50,  0.47,  0.50,  0.18,  0.05, .301, .379, .392),   # Xavier Edwards
                (5,  4.19,  3.76,  0.92,  0.59,  0.21,  0.02,  0.10,  0.53,  0.51,  0.38,  0.92,  0.34,  0.09, .245, .323, .393),   # Esteury Ruiz
                (6,  4.09,  3.81,  1.06,  0.71,  0.26,  0.02,  0.07,  0.58,  0.43,  0.27,  0.33,  0.11,  0.04, .280, .329, .413),   # Javier Sanoja
                (7,  3.98,  3.72,  0.96,  0.63,  0.18,  0.01,  0.14,  0.56,  0.44,  0.23,  0.75,  0.09,  0.03, .258, .305, .422),   # Deyvison De Los Santos
                (8,  3.86,  3.46,  0.81,  0.56,  0.13,  0.01,  0.12,  0.45,  0.41,  0.35,  1.10,  0.03,  0.01, .235, .315, .382),   # Griffin Conine
                (9,  3.74,  3.49,  0.76,  0.52,  0.16,  0.01,  0.08,  0.35,  0.36,  0.22,  0.78,  0.04,  0.01, .219, .272, .336),   # Brian Navarreto
            ],
            "bullpen_proj": {
                "visitante": [   # Washington Nationals
                    #  nombre        rol     W     L     SV    HLD   IP    Outs   BF     H     HR    BB    K     R     ER    ERA
                    ("Jackson Kent", "SP",  0.36,  0.32,  0.00,  0.00,  5.57,  16.71,  24.41,  5.92,  0.64,  2.07,  4.12,  2.95,  2.71,  4.38),
                    ("Trevor Williams", "LR",  0.02,  0.03,  0.00,  0.23,  0.68,   2.03,   2.74,  0.63,  0.08,  0.12,  0.55,  0.24,  0.22,  2.93),
                    ("Jake Bird",    "MR",  0.01,  0.01,  0.00,  0.10,  0.35,   1.05,   1.50,  0.34,  0.03,  0.12,  0.31,  0.16,  0.14,  3.70),
                    ("Max Kranick",  "MR",  0.01,  0.01,  0.01,  0.10,  0.34,   1.01,   1.42,  0.34,  0.04,  0.08,  0.24,  0.15,  0.14,  3.73),
                    ("Tom Cosgrove", "MR",  0.01,  0.01,  0.00,  0.10,  0.33,   1.00,   1.47,  0.33,  0.04,  0.16,  0.25,  0.18,  0.17,  4.53),
                    ("Erik Tolman",  "MR",  0.01,  0.01,  0.00,  0.09,  0.32,   0.97,   1.44,  0.32,  0.03,  0.17,  0.26,  0.17,  0.16,  4.36),
                    ("Orlando Ribalta", "SU",  0.01,  0.03,  0.00,  0.12,  0.32,   0.96,   1.39,  0.31,  0.04,  0.13,  0.26,  0.16,  0.15,  4.08),
                    ("Will Dion",    "SU",  0.02,  0.03,  0.01,  0.12,  0.33,   0.99,   1.40,  0.34,  0.04,  0.10,  0.27,  0.16,  0.14,  3.92),
                    ("Clayton Beeter", "CL",  0.04,  0.08,  0.25,  0.01,  0.43,   1.30,   1.85,  0.37,  0.04,  0.19,  0.44,  0.16,  0.15,  3.14),
                ],
                "local": [   # Miami Marlins
                    #  nombre        rol     W     L     SV    HLD   IP    Outs   BF     H     HR    BB    K     R     ER    ERA
                    ("Janson Junk",  "SP",  0.35,  0.31,  0.00,  0.00,  5.85,  17.54,  25.02,  6.35,  0.71,  1.31,  3.64,  2.94,  2.70,  4.16),
                    ("Jack Ralston", "LR",  0.02,  0.02,  0.00,  0.17,  0.53,   1.59,   2.31,  0.49,  0.05,  0.27,  0.44,  0.23,  0.21,  3.52),
                    ("Michael Petersen", "MR",  0.02,  0.01,  0.00,  0.09,  0.42,   1.25,   1.76,  0.37,  0.05,  0.15,  0.38,  0.18,  0.16,  3.55),
                    ("Victor Vodnik", "MR",  0.02,  0.01,  0.00,  0.09,  0.42,   1.27,   1.85,  0.40,  0.03,  0.19,  0.37,  0.19,  0.17,  3.62),
                    ("Josh Ekness",  "MR",  0.02,  0.01,  0.00,  0.09,  0.42,   1.26,   1.83,  0.40,  0.04,  0.18,  0.34,  0.20,  0.18,  3.95),
                    ("Cade Gibson",  "MR",  0.02,  0.01,  0.00,  0.09,  0.43,   1.29,   1.86,  0.43,  0.03,  0.15,  0.31,  0.18,  0.17,  3.49),
                    ("Calvin Faucher", "SU",  0.02,  0.02,  0.00,  0.12,  0.33,   0.98,   1.40,  0.30,  0.03,  0.14,  0.30,  0.14,  0.13,  3.55),
                    ("Tyler Zuber",  "SU",  0.03,  0.02,  0.00,  0.12,  0.32,   0.97,   1.36,  0.29,  0.04,  0.12,  0.28,  0.14,  0.13,  3.58),
                    ("Pete Fairbanks", "CL",  0.04,  0.06,  0.27,  0.00,  0.44,   1.33,   1.84,  0.36,  0.04,  0.15,  0.47,  0.17,  0.16,  3.18),
                ],
            },
        },
    }
    main_line = {
        'open_over': 1.9,
        'curr_over': 2.041,
        'open_under': 2.024,
        'curr_under': 1.885,
        'public_over': 76.0,
        'public_under': 24.0,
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
