import os
import types
_mpath = os.path.join(os.path.dirname(os.path.abspath(__file__)), "mlb2.py")
mlb = types.ModuleType("mlb2")
mlb.__file__ = _mpath
with open(_mpath, "r", encoding="utf-8") as _mf:
    exec(compile(_mf.read(), _mpath, "exec"), mlb.__dict__)


def cargar_datos_partido():
    fecha_partido = "21/08/2026"
    equipo_visitante = "San Francisco Giants"
    equipo_local = "Boston Red Sox"
    stats_partido = {
        # CF: 2+1+1+7+7 = 18   CC: 5+0+8+13+1 = 27
        "cf_cc_visitante": (18, 27),
        # CF: 6+9+11+3+4 = 33   CC: 7+4+1+8+0 = 20
        "cf_cc_local": (33, 20),
        "racha_visitante": ["P", "G", "P", "P", "G"],
        "racha_local": ["P", "G", "G", "P", "G"],
        "resultados_visitante": [(2, 5), (1, 0), (1, 8), (7, 13), (7, 1)],
        "resultados_local":     [(6, 7), (9, 4), (11, 1), (3, 8), (4, 0)],
        "visitante_all_cash": 49.0,
        "visitante_all_public": 8.0,
        "visitante_ratio": 0.83,
        "local_all_cash": 51.0,
        "local_all_public": 92.0,
        "local_ratio": 1.2,
        "visitante_spread_open":    1.722,
        "visitante_spread_current": 1.712,
        "visitante_spread_public":  15.0,
        "visitante_spread_cash":    49.0,
        "local_spread_open":        2.273,
        "local_spread_current":     2.293,
        "local_spread_public":      85.0,
        "local_spread_cash":        51.0,
        "proyeccion": {
            "visitante": {"r": 4.23, "k_of": 8.85, "bb_of": 2.90,
                          "ip_staff": 8.60, "h_ac": 9.43, "bb_ac": 3.14,
                          "r_ac": 4.53, "er_ac": 4.17},
            "local":     {"r": 4.61, "k_of": 6.72, "bb_of": 3.14,
                          "ip_staff": 9.14, "h_ac": 9.18, "bb_ac": 2.90,
                          "r_ac": 4.17, "er_ac": 3.83},
        },
        "fundamentales": {
            "lanzadores": {
                "visitante": {"nombre": "Webb, L", "mano": "R", "efe": 3.5,
                              "limite_pitches": 0,
                              "ultimas9": [
                                  (6.0, 1, 4, 0, 0, 3.50, 7, 1),   # 1 · 15/8 vs Rockies          W 1-7
                                  (8.0, 1, 4, 1, 0, 3.59, 1, 3),   # 2 ·  9/8 vs Tigers           L 3-1
                                  (6.0, 0, 5, 1, 0, 3.74, 5, 1),   # 3 ·  3/8 @ Rangers          W 5-1
                                  (6.0, 2, 5, 1, 0, 3.93, 16, 3),  # 4 · 29/7 vs Brewers          W 3-16
                                  (6.0, 4, 6, 2, 0, 3.98, 7, 6),   # 5 · 24/7 vs Angels           W 6-7
                                  (6.2, 3, 2, 1, 1, 3.87, 3, 4),   # 6 · 18/7 @ Mariners          L 3-4
                                  (7.0, 5, 5, 2, 1, 3.86, 0, 10),  # 7 ·  8/7 vs Blue Jays        L 10-0
                                  (3.0, 7, 11, 2, 2, 3.66, 3, 15), # 8 ·  3/7 @ Rockies           L 3-15
                                  (7.0, 0, 1, 2, 0, 3.09, 5, 0),   # 9 · 27/6 vs Braves           W 0-5
                              ],
                              "whip": 1.060, "fip": 3.20, "ip": 139.0, "g": 22,
                              "qs": 15, "k": 110, "baa": .220,
                              "estado": "", "ultimo_juego": "15/08/26"},
                "local":     {"nombre": "Sonny Gray", "mano": "R", "efe": 2.8,
                              "limite_pitches": 0,
                              "ultimas9": [
                                  (5.0, 2,  7, 1, 0, 2.82,  0,  4),   # 1 · 26/8 @ Marlins     L 0-4
                                  (6.0, 4,  7, 2, 2, 2.79,  6,  4),   # 2 · 21/8 vs Giants     W 4-6
                                  (7.0, 0,  6, 1, 0, 2.65,  4,  0),   # 3 · 15/8 @ Pirates     W 4-0
                                  (6.0, 2,  6, 1, 1, 2.79,  1,  2),   # 4 · 10/8 @ Blue Jays   L 1-2
                                  (6.0, 0,  3, 2, 0, 2.78,  4,  0),   # 5 ·  5/8 vs White Sox  W 0-4
                                  (7.0, 4,  7, 2, 0, 2.93,  5,  4),   # 6 · 30/7 @ Athletics   W 5-4
                                  (5.0, 5, 10, 0, 1, 2.78,  0,  6),   # 7 · 25/7 vs Blue Jays  L 6-0
                                  (6.0, 1,  5, 4, 1, 2.48,  6,  1),   # 8 · 19/7 vs Rays       W 1-6
                                  (6.0, 1,  5, 1, 0, 2.54,  6,  2),   # 9 · 10/7 @ Mets        W 6-2
                              ],
                              "whip": 1.180, "fip": 3.57, "ip": 143.2, "g": 25,
                              "qs": 16, "k": 128, "baa": .240,
                              "estado": "", "ultimo_juego": "26/8/26"},
            },
            "bullpen": {
                "visitante": [
                    ("Brubaker", 3.59, "57.2", 44, 25, 38),
                    ("Foley", 4.66, "9.2", 8, 5, 6),
                    ("Harris", 7.71, "4.2", 6, 3, 10),
                    ("Hentges", 3.07, "29.1", 26, 22, 32),
                    ("Houser", 4.08, "108.0", 108, 34, 73),
                    ("Sanmartin", 7.45, "9.2", 15, 3, 10),
                    ("Seymour, C", 6.23, "13.0", 16, 6, 9),
                    ("Smith, D", 2.73, "26.1", 19, 12, 33),
                    ("Tidwell", 4.33, "27.0", 23, 10, 20),
                    ("Webb, L", 3.50, "139.0", 116, 32, 110),
                    ("Whisenhunt", 7.03, "32.0", 39, 20, 23),
                    ("Wilkinson", 0.00, "2.0", 1, 0, 0),
                ],
                "local": [
                    ("Bello", 4.69, "88.1", 96, 28, 67),
                    ("Bennett", 3.46, "80.2", 69, 17, 61),
                    ("Chapman", 1.99, "40.2", 31, 18, 52),
                    ("Gamboa", 1.47, "18.1", 14, 5, 13),
                    ("Gray, S", 2.65, "132.2", 118, 34, 117),
                    ("Guerrero", 3.03, "32.2", 30, 5, 35),
                    ("Miller, E", 2.31, "39.0", 27, 24, 55),
                    ("Morán", 2.94, "52.0", 30, 22, 58),
                    ("Olds", 0.00, "2.0", 1, 0, 3),
                    ("Sandoval", 4.76, "34.0", 47, 16, 35),
                    ("Suarez", 3.41, "113.1", 101, 33, 113),
                    ("Weissert", 3.80, "47.1", 43, 15, 46),
                ],
            },

            # ================================================================
            # DATOS PROYECTADOS POR PARTIDO (modelo externo)
            # Generado por construir_ejecutor.py desde proy_P3.txt.
            # Ver el bloque [3c-bis] de mlb2.py. Conviven con las claves crudas
            # de arriba, no las sustituyen. Todo es POR PARTIDO.
            # La MANO del bateador no viene en la proyeccion: se sigue leyendo
            # de 'alineacion_*', que es lo unico que la alimenta.
            # ================================================================
            "alineacion_proj_visitante": [   # San Francisco Giants
                # ord  pa    ab    h     1B    2B    3B    HR    RBI   R     BB    K     SB    CS    AVG   OBP   SLG
                (1,  4.82,  4.38,  1.08,  0.70,  0.23,  0.06,  0.09,  0.41,  0.56,  0.37,  0.99,  0.06,  0.02, .246, .315, .389),   # Drew Gilbert
                (2,  4.70,  4.15,  1.06,  0.59,  0.27,  0.02,  0.18,  0.57,  0.60,  0.52,  1.26,  0.01,  0.00, .255, .342, .461),   # Rafael Devers
                (3,  4.59,  4.19,  0.99,  0.62,  0.21,  0.01,  0.15,  0.52,  0.51,  0.37,  1.20,  0.06,  0.02, .237, .304, .400),   # Willy Adames
                (4,  4.48,  4.05,  0.99,  0.60,  0.23,  0.01,  0.15,  0.53,  0.52,  0.41,  1.39,  0.01,  0.00, .245, .319, .416),   # Bryce Eldridge
                (5,  4.38,  4.08,  1.23,  0.82,  0.28,  0.07,  0.06,  0.50,  0.50,  0.25,  0.52,  0.07,  0.03, .302, .349, .453),   # Jung Hoo Lee
                (6,  4.27,  4.05,  1.05,  0.75,  0.22,  0.01,  0.07,  0.46,  0.41,  0.18,  0.75,  0.08,  0.03, .259, .298, .368),   # Osleivis Basabe
                (7,  4.17,  3.82,  1.07,  0.72,  0.23,  0.07,  0.04,  0.46,  0.43,  0.30,  0.62,  0.14,  0.05, .280, .340, .413),   # Turner Hill
                (8,  4.05,  3.64,  0.84,  0.56,  0.20,  0.01,  0.07,  0.43,  0.38,  0.35,  1.24,  0.04,  0.01, .231, .309, .353),   # Drew Cavanaugh
                (9,  3.94,  3.75,  0.95,  0.67,  0.19,  0.01,  0.07,  0.42,  0.38,  0.15,  0.91,  0.08,  0.02, .253, .290, .365),   # Christian Koss
            ],
            "alineacion_proj_local": [   # Boston Red Sox
                # ord  pa    ab    h     1B    2B    3B    HR    RBI   R     BB    K     SB    CS    AVG   OBP   SLG
                (1,  4.69,  4.16,  1.12,  0.81,  0.23,  0.04,  0.05,  0.40,  0.57,  0.51,  0.80,  0.09,  0.03, .271, .353, .379),   # Nick Sogard
                (2,  4.57,  4.37,  1.20,  0.84,  0.24,  0.03,  0.09,  0.50,  0.53,  0.15,  0.86,  0.16,  0.06, .274, .306, .402),   # Ceddanne Rafaela
                (3,  4.45,  3.98,  1.10,  0.66,  0.27,  0.03,  0.14,  0.61,  0.57,  0.46,  0.84,  0.08,  0.03, .276, .352, .465),   # Wilyer Abreu
                (4,  4.34,  3.89,  0.98,  0.66,  0.18,  0.01,  0.13,  0.57,  0.53,  0.34,  1.05,  0.03,  0.01, .253, .332, .406),   # Willson Contreras
                (5,  4.24,  3.74,  1.06,  0.69,  0.24,  0.03,  0.10,  0.54,  0.54,  0.49,  0.55,  0.01,  0.00, .283, .369, .444),   # Adley Rutschman
                (6,  4.14,  3.81,  1.05,  0.75,  0.22,  0.01,  0.07,  0.46,  0.49,  0.24,  0.49,  0.15,  0.04, .276, .334, .394),   # Caleb Durbin
                (7,  4.03,  3.68,  1.03,  0.61,  0.24,  0.09,  0.09,  0.55,  0.51,  0.32,  0.84,  0.15,  0.04, .280, .344, .466),   # Jarren Duran
                (8,  3.92,  3.63,  0.95,  0.69,  0.20,  0.01,  0.05,  0.48,  0.40,  0.25,  0.76,  0.10,  0.03, .263, .317, .365),   # Andruw Monasterio
                (9,  3.80,  3.38,  0.94,  0.63,  0.21,  0.02,  0.08,  0.48,  0.44,  0.38,  0.57,  0.04,  0.01, .277, .357, .418),   # Mickey Gasper
            ],
            "bullpen_proj": {
                "visitante": [   # San Francisco Giants
                    #  nombre        rol     W     L     SV    HLD   IP    Outs   BF     H     HR    BB    K     R     ER    ERA
                    ("Logan Webb",   "SP",  0.34,  0.32,  0.00,  0.00,  5.58,  16.75,  24.53,  6.12,  0.49,  1.77,  4.41,  2.87,  2.64,  4.26),
                    ("Adrian Houser", "LR",  0.02,  0.04,  0.00,  0.21,  0.66,   1.98,   2.90,  0.72,  0.06,  0.23,  0.47,  0.31,  0.29,  3.91),
                    ("Reiver Sanmartin", "MR",  0.01,  0.01,  0.00,  0.09,  0.33,   0.99,   1.50,  0.40,  0.03,  0.13,  0.22,  0.20,  0.18,  5.01),
                    ("Jason Foley",  "MR",  0.01,  0.01,  0.00,  0.10,  0.33,   0.99,   1.49,  0.37,  0.03,  0.14,  0.24,  0.19,  0.17,  4.67),
                    ("Carson Seymour", "MR",  0.01,  0.01,  0.00,  0.09,  0.34,   1.03,   1.56,  0.37,  0.03,  0.16,  0.27,  0.19,  0.18,  4.70),
                    ("Trent Harris", "MR",  0.01,  0.01,  0.00,  0.09,  0.34,   1.02,   1.52,  0.35,  0.03,  0.16,  0.29,  0.17,  0.16,  4.18),
                    ("Sam Hentges",  "SU",  0.01,  0.03,  0.00,  0.11,  0.32,   0.96,   1.45,  0.33,  0.03,  0.17,  0.29,  0.16,  0.15,  4.25),
                    ("JT Brubaker",  "SU",  0.01,  0.04,  0.00,  0.11,  0.32,   0.95,   1.46,  0.35,  0.04,  0.16,  0.22,  0.20,  0.18,  5.21),
                    ("Dylan Smith",  "CL",  0.03,  0.09,  0.22,  0.00,  0.39,   1.18,   1.80,  0.41,  0.04,  0.22,  0.34,  0.20,  0.18,  4.22),
                ],
                "local": [   # Boston Red Sox
                    #  nombre        rol     W     L     SV    HLD   IP    Outs   BF     H     HR    BB    K     R     ER    ERA
                    ("Sonny Gray",   "SP",  0.35,  0.29,  0.00,  0.00,  5.61,  16.84,  24.15,  5.89,  0.60,  1.55,  5.38,  2.73,  2.51,  4.02),
                    ("Brayan Bello", "LR",  0.03,  0.03,  0.00,  0.22,  0.64,   1.92,   2.75,  0.68,  0.06,  0.19,  0.53,  0.27,  0.25,  3.53),
                    ("Jovani Morán", "MR",  0.02,  0.01,  0.00,  0.11,  0.46,   1.37,   1.92,  0.40,  0.03,  0.17,  0.51,  0.16,  0.15,  2.97),
                    ("Greg Weissert", "MR",  0.02,  0.01,  0.00,  0.10,  0.46,   1.37,   2.02,  0.48,  0.05,  0.19,  0.42,  0.24,  0.22,  4.40),
                    ("Wyatt Olds",   "MR",  0.02,  0.01,  0.00,  0.09,  0.44,   1.31,   2.02,  0.45,  0.05,  0.26,  0.39,  0.26,  0.24,  4.87),
                    ("Alec Gamboa",  "MR",  0.02,  0.01,  0.00,  0.10,  0.44,   1.31,   1.89,  0.45,  0.03,  0.14,  0.36,  0.18,  0.17,  3.46),
                    ("Tyron Guerrero", "SU",  0.03,  0.02,  0.00,  0.12,  0.32,   0.97,   1.43,  0.34,  0.03,  0.12,  0.29,  0.17,  0.15,  4.28),
                    ("Erik Miller",  "SU",  0.03,  0.01,  0.00,  0.13,  0.33,   0.99,   1.40,  0.27,  0.02,  0.15,  0.39,  0.12,  0.11,  2.92),
                    ("Aroldis Chapman", "CL",  0.06,  0.04,  0.28,  0.00,  0.45,   1.35,   1.81,  0.31,  0.02,  0.16,  0.62,  0.11,  0.10,  2.08),
                ],
            },
        },
    }
    main_line = {
        'open_over': 1.98,
        'curr_over': 2.116,
        'open_under': 1.94,
        'curr_under': 1.825,
        'public_over': 73.0,
        'public_under': 27.0,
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