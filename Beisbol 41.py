import os
import types
_mpath = os.path.join(os.path.dirname(os.path.abspath(__file__)), "mlb2.py")
mlb = types.ModuleType("mlb2")
mlb.__file__ = _mpath
with open(_mpath, "r", encoding="utf-8") as _mf:
    exec(compile(_mf.read(), _mpath, "exec"), mlb.__dict__)


def cargar_datos_partido():
    fecha_partido = "21/08/2026"
    equipo_visitante = "St Louis Cardinals"
    equipo_local = "Philadelphia Phillies"
    stats_partido = {
        # CF: 10+4+3+5+2 = 24   CC: 9+5+0+6+1 = 21
        "cf_cc_visitante": (24, 21),
        # CF: 4+6+6+7+9 = 32   CC: 1+4+5+5+1 = 16
        "cf_cc_local": (32, 16),
        "racha_visitante": ["G", "P", "G", "P", "G"],
        "racha_local": ["G", "G", "G", "G", "G"],
        "resultados_visitante": [(10, 9), (4, 5), (3, 0), (5, 6), (2, 1)],
        "resultados_local":     [(4, 1), (6, 4), (6, 5), (7, 5), (9, 1)],
        "visitante_all_cash": 44.0,
        "visitante_all_public": 9.0,
        "visitante_ratio": 0.67,
        "local_all_cash": 56.0,
        "local_all_public": 91.0,
        "local_ratio": 1.49,
        "visitante_spread_open":    1.862,
        "visitante_spread_current": 1.992,
        "visitante_spread_public":  21.0,
        "visitante_spread_cash":    44.0,
        "local_spread_open":        2.069,
        "local_spread_current":     1.929,
        "local_spread_public":      79.0,
        "local_spread_cash":        56.0,
        "proyeccion": {
            "visitante": {"r": 3.88, "k_of": 9.63, "bb_of": 3.19,
                          "ip_staff": 8.49, "h_ac": 9.99, "bb_ac": 3.85,
                          "r_ac": 5.41, "er_ac": 4.98},
            "local":     {"r": 5.49, "k_of": 5.93, "bb_of": 3.85,
                          "ip_staff": 9.14, "h_ac": 8.11, "bb_ac": 3.19,
                          "r_ac": 3.82, "er_ac": 3.51},
        },
        "fundamentales": {
            "lanzadores": {
                "visitante": {"nombre": "Dobbins", "mano": "R", "efe": 3.4,
                              "limite_pitches": 0,
                              "ultimas9": [
                                  (5.0, 2, 2, 4, 1, 3.42, 11, 4), # 1 · 16/8 @ Cubs        W 11-4
                                  (5.0, 1, 4, 3, 0, 3.40, 5, 6),  # 2 · 10/8 vs Phillies    L 6-5
                                  (6.1, 2, 4, 3, 2, 3.60, 0, 2),  # 3 · 4/8 @ Yankees       L 0-2
                                  (5.1, 4, 6, 1, 1, 3.74, 3, 7),  # 4 · 27/7 vs Cubs        L 7-3
                                  (6.0, 0, 6, 0, 0, 3.18, 1, 0),  # 5 · 22/7 @ Angels       W 1-0
                                  (5.0, 3, 4, 3, 0, 4.03, 2, 10), # 6 · 7/7 vs Brewers      L 10-2
                                  (4.1, 3, 7, 0, 2, 3.64, 4, 5),  # 7 · 11/6 @ Mets         L 4-5
                                  (5.0, 0, 4, 2, 0, 2.77, 3, 10), # 8 · 5/6 vs Reds         W 3-10
                                  (3.2, 1, 4, 0, 1, 4.50, 1, 5),  # 9 · 31/5 vs Cubs        W 1-5
                              ],
                              "whip": 1.300, "fip": 4.37, "ip": 50.0, "g": 10,
                              "qs": 2, "k": 49, "baa": .230,
                              "estado": "", "ultimo_juego": "16/8/26"},
                "local":     {"nombre": "Luzardo", "mano": "L", "efe": 3.2,
                              "limite_pitches": 0,
                              "ultimas9": [
                                  (6.2, 1, 7, 2, 0, 3.23, 9, 1),  # 1 · 15/8 @ Twins        W 9-1
                                  (7.0, 2, 4, 1, 0, 3.32, 6, 7),  # 2 · 9/8 vs Blue Jays    W 6-7
                                  (8.0, 0, 4, 2, 0, 3.36, 5, 0),  # 3 · 4/8 vs Nationals    W 0-5
                                  (6.1, 6, 6, 3, 1, 3.57, 6, 8),  # 4 · 29/7 @ Marlins      L 6-8
                                  (7.0, 1, 3, 1, 1, 3.31, 0, 1),  # 5 · 24/7 vs Yankees     L 1-0
                                  (5.0, 1, 2, 2, 1, 3.43, 6, 1),  # 6 · 18/7 vs Mets        W 1-6
                                  (7.0, 0, 2, 2, 0, 3.51, 1, 0),  # 7 · 9/7 @ Reds          W 1-0
                                  (6.0, 1, 4, 0, 0, 3.75, 6, 1),  # 8 · 4/7 @ Royals        W 6-1
                                  (5.0, 1, 4, 3, 0, 3.88, 5, 4),  # 9 · 28/6 @ Mets         W 5-4
                              ],
                              "whip": 1.150, "fip": 2.80, "ip": 150.1, "g": 25,
                              "qs": 14, "k": 185, "baa": .230,
                              "estado": "", "ultimo_juego": "15/8/26"},
            },
            "bullpen": {
                "visitante": [
                    ("Bruihl", 3.26, "60.2", 59, 22, 41),
                    ("Dobbins", 3.42, "50.0", 44, 21, 49),
                    ("Ferguson, C", 4.08, "28.2", 30, 17, 26),
                    ("Gastelum, L", 5.79, "18.2", 17, 6, 20),
                    ("Graceffo", 3.16, "62.2", 40, 29, 38),
                    ("Leahy", 3.24, "122.1", 125, 35, 111),
                    ("McGreevy", 3.48, "132.0", 127, 34, 91),
                    ("O'Brien", 2.96, "51.2", 35, 20, 53),
                    ("Pallante", 3.57, "136.0", 128, 41, 97),
                    ("Soriano, G", 3.58, "55.1", 44, 23, 55),
                    ("Stanek", 4.38, "49.1", 44, 27, 50),
                    ("Strzelecki", 3.86, "11.2", 9, 4, 6),
                ],
                "local": [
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
            },

            # ================================================================
            # DATOS PROYECTADOS POR PARTIDO (modelo externo)
            # Generado por construir_ejecutor.py desde proy_N3.txt.
            # Ver el bloque [3c-bis] de mlb2.py. Conviven con las claves crudas
            # de arriba, no las sustituyen. Todo es POR PARTIDO.
            # La MANO del bateador no viene en la proyeccion: se sigue leyendo
            # de 'alineacion_*', que es lo unico que la alimenta.
            # ================================================================
            "alineacion_proj_visitante": [   # St. Louis Cardinals
                # ord  pa    ab    h     1B    2B    3B    HR    RBI   R     BB    K     SB    CS    AVG   OBP   SLG
                (1,  4.71,  4.21,  0.90,  0.69,  0.12,  0.00,  0.09,  0.33,  0.48,  0.37,  1.08,  0.11,  0.03, .215, .297, .311),   # JJ Wetherholt
                (2,  4.60,  3.95,  0.99,  0.66,  0.19,  0.01,  0.14,  0.43,  0.55,  0.57,  0.97,  0.06,  0.02, .251, .356, .406),   # Iván Herrera
                (3,  4.50,  4.09,  1.02,  0.63,  0.22,  0.00,  0.17,  0.56,  0.50,  0.39,  1.24,  0.11,  0.04, .251, .319, .433),   # Jordan Walker
                (4,  4.40,  4.05,  0.92,  0.52,  0.19,  0.01,  0.20,  0.60,  0.49,  0.30,  1.48,  0.14,  0.05, .226, .286, .424),   # Joshua Báez
                (5,  4.29,  4.05,  1.00,  0.65,  0.21,  0.02,  0.12,  0.49,  0.42,  0.22,  0.71,  0.03,  0.01, .247, .290, .397),   # Blaze Jordan
                (6,  4.17,  3.69,  0.89,  0.60,  0.21,  0.00,  0.08,  0.38,  0.40,  0.45,  0.61,  0.11,  0.04, .242, .331, .369),   # José Fermín
                (7,  4.07,  3.75,  0.80,  0.49,  0.15,  0.01,  0.15,  0.45,  0.39,  0.29,  1.48,  0.05,  0.02, .213, .276, .380),   # Everson Pereira
                (8,  3.95,  3.58,  0.80,  0.64,  0.10,  0.02,  0.03,  0.28,  0.32,  0.34,  1.02,  0.10,  0.03, .222, .296, .289),   # Bryan Torres
                (9,  3.84,  3.57,  0.78,  0.52,  0.16,  0.00,  0.10,  0.38,  0.35,  0.24,  1.14,  0.02,  0.01, .217, .272, .346),   # Pedro Pagés
            ],
            "alineacion_proj_local": [   # Philadelphia Phillies
                # ord  pa    ab    h     1B    2B    3B    HR    RBI   R     BB    K     SB    CS    AVG   OBP   SLG
                (1,  4.77,  3.85,  0.96,  0.48,  0.14,  0.01,  0.33,  0.74,  0.88,  0.87,  1.12,  0.05,  0.01, .250, .395, .550),   # Kyle Schwarber
                (2,  4.67,  4.36,  1.24,  0.90,  0.20,  0.01,  0.13,  0.54,  0.67,  0.26,  0.73,  0.18,  0.03, .285, .332, .425),   # Trea Turner
                (3,  4.54,  3.76,  1.13,  0.64,  0.24,  0.02,  0.23,  0.74,  0.74,  0.74,  0.72,  0.07,  0.03, .301, .421, .561),   # Bryce Harper
                (4,  4.44,  4.10,  1.37,  1.04,  0.22,  0.05,  0.06,  0.64,  0.57,  0.30,  0.15,  0.07,  0.02, .334, .385, .459),   # Luis Arraez
                (5,  4.33,  4.02,  1.15,  0.83,  0.20,  0.01,  0.11,  0.65,  0.52,  0.26,  0.53,  0.02,  0.01, .286, .338, .421),   # Alec Bohm
                (6,  4.22,  3.73,  1.05,  0.71,  0.18,  0.05,  0.11,  0.57,  0.57,  0.47,  0.52,  0.16,  0.04, .281, .364, .443),   # Bryson Stott
                (7,  4.11,  3.64,  1.05,  0.69,  0.20,  0.03,  0.14,  0.61,  0.55,  0.45,  0.83,  0.10,  0.03, .288, .370, .472),   # Brandon Marsh
                (8,  4.01,  3.68,  0.93,  0.66,  0.17,  0.01,  0.10,  0.53,  0.46,  0.25,  0.76,  0.04,  0.01, .254, .316, .387),   # J.T. Realmuto
                (9,  3.89,  3.56,  1.04,  0.77,  0.18,  0.05,  0.05,  0.47,  0.51,  0.30,  0.57,  0.18,  0.05, .293, .352, .413),   # Justin Crawford
            ],
            "bullpen_proj": {
                "visitante": [   # St. Louis Cardinals
                    #  nombre        rol     W     L     SV    HLD   IP    Outs   BF     H     HR    BB    K     R     ER    ERA
                    ("Hunter Dobbins", "SP",  0.22,  0.47,  0.00,  0.00,  5.25,  15.76,  24.34,  6.41,  0.83,  2.33,  3.35,  3.58,  3.29,  5.64),
                    ("Peter Strzelecki", "LR",  0.02,  0.04,  0.00,  0.15,  0.90,   2.70,   4.13,  1.04,  0.15,  0.41,  0.63,  0.56,  0.51,  5.11),
                    ("Caleb Ferguson", "MR",  0.01,  0.01,  0.00,  0.06,  0.28,   0.84,   1.23,  0.27,  0.03,  0.12,  0.25,  0.12,  0.11,  3.67),
                    ("Justin Bruihl", "MR",  0.00,  0.01,  0.00,  0.05,  0.27,   0.81,   1.21,  0.30,  0.02,  0.10,  0.20,  0.14,  0.13,  4.21),
                    ("Ryan Fernandez", "MR",  0.01,  0.01,  0.00,  0.05,  0.29,   0.86,   1.30,  0.30,  0.04,  0.16,  0.25,  0.17,  0.16,  4.93),
                    ("Gordon Graceffo", "MR",  0.01,  0.01,  0.00,  0.05,  0.28,   0.85,   1.32,  0.34,  0.04,  0.13,  0.19,  0.19,  0.17,  5.45),
                    ("Luis Gastelum", "MR",  0.00,  0.01,  0.00,  0.05,  0.27,   0.82,   1.23,  0.30,  0.03,  0.12,  0.23,  0.15,  0.14,  4.65),
                    ("Ryne Stanek",  "SU",  0.01,  0.03,  0.00,  0.08,  0.29,   0.88,   1.33,  0.29,  0.04,  0.16,  0.27,  0.17,  0.15,  4.72),
                    ("George Soriano", "SU",  0.01,  0.03,  0.00,  0.08,  0.31,   0.93,   1.40,  0.33,  0.04,  0.16,  0.26,  0.18,  0.17,  4.89),
                    ("Riley O'Brien", "CL",  0.03,  0.08,  0.17,  0.00,  0.33,   0.98,   1.50,  0.34,  0.04,  0.18,  0.30,  0.16,  0.15,  4.01),
                ],
                "local": [   # Philadelphia Phillies
                    #  nombre        rol     W     L     SV    HLD   IP    Outs   BF     H     HR    BB    K     R     ER    ERA
                    ("Jesús Luzardo", "SP",  0.49,  0.18,  0.00,  0.00,  5.70,  17.11,  23.88,  4.97,  0.69,  1.89,  6.29,  2.37,  2.18,  3.44),
                    ("Chase Shugart", "LR",  0.03,  0.02,  0.00,  0.32,  0.58,   1.75,   2.47,  0.54,  0.07,  0.20,  0.54,  0.23,  0.21,  3.22),
                    ("Brooks Raley", "MR",  0.02,  0.01,  0.00,  0.15,  0.46,   1.37,   1.99,  0.45,  0.06,  0.19,  0.43,  0.23,  0.21,  4.22),
                    ("José Alvarado", "MR",  0.02,  0.01,  0.00,  0.14,  0.44,   1.32,   1.89,  0.37,  0.06,  0.21,  0.48,  0.19,  0.18,  3.59),
                    ("Tim Mayza",    "MR",  0.02,  0.01,  0.00,  0.14,  0.43,   1.29,   1.89,  0.45,  0.06,  0.17,  0.37,  0.22,  0.20,  4.26),
                    ("Alex McFarlane", "MR",  0.02,  0.01,  0.00,  0.14,  0.44,   1.33,   1.95,  0.42,  0.05,  0.20,  0.40,  0.21,  0.19,  3.93),
                    ("Jonathan Bowlan", "SU",  0.02,  0.02,  0.00,  0.15,  0.31,   0.92,   1.26,  0.27,  0.03,  0.08,  0.31,  0.11,  0.10,  3.05),
                    ("Orion Kerkering", "SU",  0.02,  0.02,  0.00,  0.14,  0.31,   0.94,   1.33,  0.27,  0.04,  0.12,  0.34,  0.13,  0.12,  3.57),
                    ("Jhoan Duran",  "CL",  0.04,  0.05,  0.31,  0.00,  0.46,   1.38,   1.86,  0.36,  0.03,  0.11,  0.57,  0.13,  0.12,  2.40),
                ],
            },
        },
    }
    main_line = {
        'open_over': 2.104,
        'curr_over': 2.104,
        'open_under': 1.834,
        'curr_under': 1.834,
        'public_over': 67.0,
        'public_under': 33.0,
        'cash_over_visitante': 0.0,
        'cash_under_visitante': 0.0,
        'linea': 8.5,
    }

    return equipo_visitante, equipo_local, stats_partido, main_line


def main():
    equipo_visitante, equipo_local, mercado, totales = cargar_datos_partido()
    r = mlb.evaluar(mercado, totales, equipo_visitante, equipo_local)
    mlb.render(equipo_visitante, equipo_local, mercado, totales, r)


if __name__ == "__main__":
    main()