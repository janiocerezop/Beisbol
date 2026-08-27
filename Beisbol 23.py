import os
import types
_mpath = os.path.join(os.path.dirname(os.path.abspath(__file__)), "mlb2.py")
mlb = types.ModuleType("mlb2")
mlb.__file__ = _mpath
with open(_mpath, "r", encoding="utf-8") as _mf:
    exec(compile(_mf.read(), _mpath, "exec"), mlb.__dict__)

def cargar_datos_partido():
    fecha_partido = "23/08/2026"
    equipo_visitante = "St Louis Cardinals"
    equipo_local = "Philadelphia Phillies"
    stats_partido = {
        # CF: 6+10+4+3+5 = 28   CC: 7+9+5+0+6 = 27
        "cf_cc_visitante": (28, 27),
        # CF: 7+4+6+6+7 = 30   CC: 6+1+4+5+5 = 21
        "cf_cc_local": (30, 21),
        "racha_visitante": ["P", "G", "P", "G", "P"],
        "racha_local": ["G", "G", "G", "G", "G"],
        "resultados_visitante": [(6, 7), (10, 9), (4, 5), (3, 0), (5, 6)],
        "resultados_local":     [(7, 6), (4, 1), (6, 4), (6, 5), (7, 5)],
        "visitante_all_cash": 53.0,
        "visitante_all_public": 34.0,
        "visitante_ratio": 1.08,
        "local_all_cash": 47.0,
        "local_all_public": 66.0,
        "local_ratio": 0.92,
        "visitante_spread_open":    1.567,
        "visitante_spread_current": 1.701,
        "visitante_spread_public":  62.0,
        "visitante_spread_cash":    53.0,
        "local_spread_open":        2.615,
        "local_spread_current":     2.312,
        "local_spread_public":      38.0,
        "local_spread_cash":        47.0,
        "proyeccion": {
            "visitante": {"r": 4.67, "k_of": 7.29, "bb_of": 3.13,
                          "ip_staff": 8.66, "h_ac": 9.24, "bb_ac": 3.13,
                          "r_ac": 4.52, "er_ac": 4.16},
            "local":     {"r": 4.60, "k_of": 7.51, "bb_of": 4.14,
                          "ip_staff": 9.14, "h_ac": 8.74, "bb_ac": 4.14,
                          "r_ac": 4.60, "er_ac": 4.23},
        },
        "fundamentales": {
            "lanzadores": {
                "visitante": {"nombre": "Kyle Leahy", "mano": "R", "efe": 3.1,
                              "limite_pitches": 0,
                              "ultimas9": [
                                  (4.0, 0, 2, 2, 0, 3.14,  4,  6),   # 1 · 23/8 @ Phillies    L 4-6
                                  (5.0, 0, 3, 0, 0, 3.24,  3,  0),   # 2 · 18/8 @ Reds        W 3-0
                                  (5.0, 1, 6, 0, 0, 3.38,  7,  1),   # 3 · 12/8 vs Phillies   W 1-7
                                  (5.0, 2, 8, 0, 0, 3.45,  3,  2),   # 4 ·  7/8 vs Rockies    W 2-3
                                  (6.0, 1, 6, 1, 0, 3.44,  1,  3),   # 5 · 31/7 @ Blue Jays   L 1-3
                                  (6.0, 2, 6, 1, 2, 3.55,  3,  5),   # 6 · 26/7 vs Reds       L 5-3
                                  (6.0, 1, 3, 0, 1, 3.59,  2,  3),   # 7 · 20/7 @ Angels      L 2-3
                                  (3.0, 0, 1, 0, 0, 3.73,  2,  1),   # 8 · 10/7 vs Braves     W 1-2
                                  (5.0, 0, 3, 2, 0, 3.86,  3,  0),   # 9 ·  4/7 @ Cubs        W 3-0
                              ],
                              "whip": 1.300, "fip": 3.53, "ip": 126.1, "g": 25,
                              "qs": 6, "k": 115, "baa": .260,
                              "estado": "", "ultimo_juego": "23/8/26"},
                "local":     {"nombre": "Cristopher Sánchez", "mano": "L", "efe": 2.6,
                              "limite_pitches": 0,
                              "ultimas9": [
                                  (6.2, 4, 9, 0, 1, 2.62,  6,  4),   # 1 · 23/8 vs Cardinals  W 4-6
                                  (6.0, 1, 8, 3, 0, 2.51,  6,  5),   # 2 · 17/8 vs Marlins    W 5-6
                                  (6.0, 0, 4, 0, 0, 2.54,  0,  2),   # 3 · 11/8 @ Cardinals   L 0-2
                                  (5.0, 2, 6, 2, 1, 2.65,  7,  3),   # 4 ·  6/8 vs Nationals  W 3-7
                                  (6.0, 0, 2, 5, 0, 2.61,  5,  0),   # 5 ·  1/8 @ Orioles     W 5-0
                                  (6.0, 3, 6, 3, 0, 2.73, 11,  4),   # 6 · 26/7 vs Yankees    W 4-11
                                  (5.1, 3, 7, 0, 0, 2.71, 10,  7),   # 7 · 20/7 vs Dodgers    W 7-10
                              ],
                              "whip": 1.220, "fip": 2.66, "ip": 168.1, "g": 27,
                              "qs": 18, "k": 194, "baa": .260,
                              "estado": "", "ultimo_juego": "23/8/26"},
            },
            "bullpen": {
                "visitante": [
                    ("Bruihl", 3.39, "63.2", 63, 24, 42),
                    ("Ferguson, C", 4.50, "30.0", 32, 18, 27),
                    ("Fernandez", 2.70, "13.1", 11, 7, 20),
                    ("Gastelum, L", 5.66, "20.2", 19, 6, 24),
                    ("Graceffo", 3.13, "63.1", 41, 30, 38),
                    ("Leahy", 3.24, "122.1", 125, 35, 111),
                    ("Liberatore", 5.04, "125.0", 136, 44, 125),
                    ("McGreevy", 3.54, "137.1", 130, 36, 95),
                    ("O'Brien", 2.94, "52.0", 36, 22, 53),
                    ("Soriano, G", 4.18, "56.0", 45, 26, 57),
                    ("Stanek", 4.68, "50.0", 46, 27, 52),
                    ("Strzelecki", 3.29, "13.2", 9, 5, 7),
                ],
                "local": [
                    ("Alvarado", 6.00, "45.0", 49, 22, 56),
                    ("Bowlan", 2.89, "46.2", 35, 13, 58),
                    ("Duran, J", 1.75, "46.1", 40, 8, 65),
                    ("Kerkering", 3.53, "51.0", 37, 26, 55),
                    ("Luzardo", 3.35, "156.0", 133, 47, 194),
                    ("Mayza", 3.47, "57.0", 48, 14, 57),
                    ("McFarlane", 1.69, "5.1", 5, 3, 4),
                    ("Nola, A", 5.12, "137.0", 148, 46, 146),
                    ("Raley, B", 2.23, "48.1", 36, 16, 48),
                    ("Sánchez, C", 2.51, "161.2", 159, 38, 187),
                    ("Shugart", 4.61, "41.0", 37, 17, 49),
                    ("Wheeler", 2.92, "120.1", 88, 33, 144),
                ],
            },

            # ================================================================
            # DATOS PROYECTADOS POR PARTIDO (modelo externo)
            # Generado por construir_ejecutor.py desde proy_E4.txt.
            # Ver el bloque [3c-bis] de mlb2.py. Conviven con las claves crudas
            # de arriba, no las sustituyen. Todo es POR PARTIDO.
            # La MANO del bateador no viene en la proyeccion: se sigue leyendo
            # de 'alineacion_*', que es lo unico que la alimenta.
            # ================================================================
            "alineacion_proj_visitante": [   # St. Louis Cardinals
                # ord  pa    ab    h     1B    2B    3B    HR    RBI   R     BB    K     SB    CS    AVG   OBP   SLG
                (1,  4.71,  4.21,  0.98,  0.77,  0.13,  0.01,  0.08,  0.33,  0.49,  0.37,  0.98,  0.11,  0.03, .233, .314, .324),   # JJ Wetherholt
                (2,  4.60,  4.05,  1.05,  0.76,  0.19,  0.01,  0.10,  0.40,  0.49,  0.48,  0.92,  0.06,  0.02, .260, .347, .385),   # Iván Herrera
                (3,  4.49,  4.16,  1.06,  0.70,  0.22,  0.00,  0.14,  0.50,  0.44,  0.31,  1.18,  0.10,  0.04, .255, .310, .408),   # Jordan Walker
                (4,  4.39,  4.09,  1.00,  0.77,  0.14,  0.01,  0.08,  0.45,  0.39,  0.24,  0.87,  0.03,  0.01, .244, .295, .342),   # Alec Burleson
                (5,  4.28,  4.00,  0.89,  0.56,  0.17,  0.01,  0.15,  0.51,  0.44,  0.25,  1.37,  0.15,  0.05, .223, .275, .386),   # Joshua Báez
                (6,  4.17,  3.97,  1.03,  0.70,  0.21,  0.02,  0.10,  0.42,  0.39,  0.18,  0.65,  0.03,  0.01, .258, .293, .392),   # Blaze Jordan
                (7,  4.06,  3.66,  0.90,  0.64,  0.19,  0.00,  0.07,  0.35,  0.37,  0.36,  0.57,  0.11,  0.03, .245, .318, .353),   # José Fermín
                (8,  3.94,  3.66,  0.89,  0.63,  0.18,  0.01,  0.08,  0.38,  0.35,  0.25,  0.96,  0.03,  0.01, .243, .298, .360),   # Ramón Urías
                (9,  3.83,  3.59,  0.79,  0.56,  0.15,  0.00,  0.08,  0.35,  0.33,  0.22,  1.10,  0.02,  0.01, .220, .268, .330),   # Pedro Pagés
            ],
            "alineacion_proj_local": [   # Philadelphia Phillies
                # ord  pa    ab    h     1B    2B    3B    HR    RBI   R     BB    K     SB    CS    AVG   OBP   SLG
                (1,  4.66,  3.78,  0.90,  0.46,  0.14,  0.01,  0.29,  0.60,  0.79,  0.83,  1.20,  0.05,  0.01, .237, .380, .511),   # Kyle Schwarber
                (2,  4.55,  4.25,  1.19,  0.85,  0.21,  0.02,  0.11,  0.44,  0.61,  0.26,  0.80,  0.17,  0.04, .279, .327, .416),   # Trea Turner
                (3,  4.43,  3.71,  1.08,  0.62,  0.23,  0.02,  0.21,  0.65,  0.68,  0.70,  0.78,  0.06,  0.02, .293, .409, .534),   # Bryce Harper
                (4,  4.34,  3.86,  1.06,  0.73,  0.19,  0.05,  0.09,  0.59,  0.54,  0.45,  0.60,  0.16,  0.04, .275, .354, .420),   # Bryson Stott
                (5,  4.24,  3.78,  1.06,  0.70,  0.20,  0.03,  0.12,  0.65,  0.54,  0.44,  0.95,  0.10,  0.03, .280, .357, .447),   # Brandon Marsh
                (6,  4.13,  3.81,  0.95,  0.66,  0.18,  0.01,  0.10,  0.53,  0.43,  0.25,  0.85,  0.04,  0.01, .249, .308, .379),   # J.T. Realmuto
                (7,  4.02,  3.69,  1.10,  0.81,  0.19,  0.05,  0.05,  0.46,  0.46,  0.30,  0.64,  0.19,  0.05, .297, .354, .416),   # Justin Crawford
                (8,  3.90,  3.68,  0.95,  0.67,  0.16,  0.02,  0.09,  0.50,  0.41,  0.14,  0.75,  0.05,  0.01, .257, .299, .389),   # Edmundo Sosa
                (9,  3.78,  3.53,  0.88,  0.61,  0.16,  0.00,  0.11,  0.46,  0.43,  0.22,  0.85,  0.02,  0.01, .248, .297, .386),   # Bryan De La Cruz
            ],
            "bullpen_proj": {
                "visitante": [   # St. Louis Cardinals
                    #  nombre        rol     W     L     SV    HLD   IP    Outs   BF     H     HR    BB    K     R     ER    ERA
                    ("Kyle Leahy",   "SP",  0.24,  0.43,  0.00,  0.00,  5.39,  16.16,  24.09,  5.90,  0.78,  2.19,  4.60,  3.15,  2.90,  4.85),
                    ("Peter Strzelecki", "LR",  0.02,  0.04,  0.00,  0.15,  0.79,   2.37,   3.54,  0.88,  0.12,  0.31,  0.61,  0.45,  0.41,  4.68),
                    ("Caleb Ferguson", "MR",  0.01,  0.01,  0.00,  0.06,  0.26,   0.79,   1.15,  0.26,  0.02,  0.11,  0.25,  0.12,  0.11,  3.74),
                    ("Justin Bruihl", "MR",  0.00,  0.01,  0.00,  0.06,  0.28,   0.84,   1.22,  0.28,  0.02,  0.11,  0.23,  0.12,  0.11,  3.56),
                    ("Ryan Fernandez", "MR",  0.01,  0.01,  0.00,  0.05,  0.27,   0.80,   1.20,  0.27,  0.04,  0.14,  0.27,  0.14,  0.13,  4.49),
                    ("Gordon Graceffo", "MR",  0.01,  0.01,  0.00,  0.05,  0.27,   0.80,   1.22,  0.31,  0.04,  0.12,  0.20,  0.17,  0.16,  5.32),
                    ("Luis Gastelum", "MR",  0.00,  0.01,  0.00,  0.06,  0.27,   0.82,   1.20,  0.27,  0.04,  0.11,  0.26,  0.14,  0.12,  4.08),
                    ("Ryne Stanek",  "SU",  0.01,  0.03,  0.00,  0.09,  0.32,   0.96,   1.43,  0.31,  0.05,  0.17,  0.33,  0.18,  0.16,  4.58),
                    ("George Soriano", "SU",  0.01,  0.03,  0.01,  0.09,  0.32,   0.96,   1.44,  0.33,  0.04,  0.15,  0.30,  0.18,  0.17,  4.75),
                    ("Riley O'Brien", "CL",  0.03,  0.08,  0.19,  0.00,  0.35,   1.04,   1.56,  0.34,  0.03,  0.17,  0.36,  0.15,  0.14,  3.55),
                ],
                "local": [   # Philadelphia Phillies
                    #  nombre        rol     W     L     SV    HLD   IP    Outs   BF     H     HR    BB    K     R     ER    ERA
                    ("Cristopher Sánchez", "SP",  0.47,  0.20,  0.00,  0.00,  5.84,  17.53,  24.41,  5.51,  0.51,  1.50,  5.46,  2.23,  2.05,  3.16),
                    ("Chase Shugart", "LR",  0.03,  0.02,  0.00,  0.28,  0.51,   1.53,   2.16,  0.49,  0.07,  0.16,  0.43,  0.22,  0.20,  3.52),
                    ("Brooks Raley", "MR",  0.02,  0.01,  0.00,  0.13,  0.41,   1.23,   1.80,  0.41,  0.05,  0.16,  0.36,  0.20,  0.19,  4.08),
                    ("José Alvarado", "MR",  0.01,  0.01,  0.00,  0.12,  0.41,   1.22,   1.75,  0.36,  0.04,  0.19,  0.42,  0.17,  0.15,  3.39),
                    ("Tim Mayza",    "MR",  0.02,  0.01,  0.00,  0.13,  0.42,   1.26,   1.84,  0.45,  0.05,  0.16,  0.35,  0.21,  0.19,  4.08),
                    ("Alex McFarlane", "MR",  0.02,  0.01,  0.00,  0.13,  0.43,   1.29,   1.89,  0.42,  0.05,  0.18,  0.36,  0.20,  0.19,  3.91),
                    ("Jonathan Bowlan", "SU",  0.03,  0.02,  0.00,  0.15,  0.32,   0.96,   1.32,  0.28,  0.03,  0.08,  0.32,  0.12,  0.11,  3.07),
                    ("Orion Kerkering", "SU",  0.03,  0.02,  0.00,  0.15,  0.32,   0.96,   1.36,  0.28,  0.04,  0.11,  0.33,  0.13,  0.12,  3.40),
                    ("Jhoan Duran",  "CL",  0.05,  0.05,  0.32,  0.00,  0.48,   1.43,   1.94,  0.38,  0.03,  0.12,  0.56,  0.15,  0.14,  2.55),
                ],
            },
        },
    }
    main_line = {
        'open_over': 1.848,
        'curr_over': 1.834,
        'open_under': 2.087,
        'curr_under': 2.104,
        'public_over': 68.0,
        'public_under': 32.0,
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
