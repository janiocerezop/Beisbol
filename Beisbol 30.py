import os
import types
_mpath = os.path.join(os.path.dirname(os.path.abspath(__file__)), "mlb2.py")
mlb = types.ModuleType("mlb2")
mlb.__file__ = _mpath
with open(_mpath, "r", encoding="utf-8") as _mf:
    exec(compile(_mf.read(), _mpath, "exec"), mlb.__dict__)


def cargar_datos_partido():
    fecha_partido = "22/08/2026"
    equipo_visitante = "Seattle Mariners"
    equipo_local = "Milwaukee Brewers"
    stats_partido = {
        # CF: 7+0+3+10+7 = 27   CC: 5+22+2+5+10 = 44
        "cf_cc_visitante": (27, 44),
        # CF: 5+22+6+4+1 = 38   CC: 7+0+2+1+3 = 13
        "cf_cc_local": (38, 13),
        "racha_visitante": ["G", "P", "G", "G", "P"],
        "racha_local": ["P", "G", "G", "G", "P"],
        "resultados_visitante": [(7, 5), (0, 22), (3, 2), (10, 5), (7, 10)],
        "resultados_local":     [(5, 7), (22, 0), (6, 2), (4, 1), (1, 3)],
        "visitante_open": 2.172,
        "visitante_current": 2.188,
        "visitante_all_cash": 57.0,
        "visitante_all_public": 37.0,
        "visitante_ratio": 1.35,
        "local_open": 1.786,
        "local_current": 1.775,
        "local_all_cash": 43.0,
        "local_all_public": 63.0,
        "local_ratio": 0.74,
        "visitante_spread_current": 1.576,
        "visitante_spread_public":  44.0,
        "visitante_spread_cash":    57.0,
        "local_spread_current":     2.592,
        "local_spread_public":      56.0,
        "local_spread_cash":        43.0,
        "proyeccion": {
            "visitante": {"r": 4.22, "k_of": 8.55, "bb_of": 3.08,
                          "ip_staff": 8.71, "h_ac": 8.50, "bb_ac": 3.08,
                          "r_ac": 4.14, "er_ac": 3.81},
            "local":     {"r": 3.96, "k_of": 8.82, "bb_of": 2.91,
                          "ip_staff": 9.17, "h_ac": 7.94, "bb_ac": 2.91,
                          "r_ac": 3.88, "er_ac": 3.57},
        },
        "fundamentales": {
            "lanzadores": {
                "visitante": {"nombre": "Kirby", "mano": "R", "efe": 3.9,
                              "limite_pitches": 0,
                              "ultimas9": [
                                  (4.2, 5, 8, 2, 1, 3.89, 7, 10),  # 1 · 14/8 @ Astros       L 7-10
                                  (5.0, 1, 4, 2, 1, 3.68, 2, 3),   # 2 ·  8/8 vs Rays        L 3-2
                                  (7.0, 0, 5, 1, 0, 3.76, 6, 7),   # 3 ·  2/8 vs Twins       W 6-7
                                  (4.0, 7, 7, 0, 4, 3.98, 3, 7),   # 4 · 27/7 @ Rangers      L 3-7
                                  (6.0, 0, 3, 1, 0, 3.57, 0, 8),   # 5 · 20/7 vs Reds        W 0-8
                                  (6.0, 2, 8, 0, 1, 3.76, 0, 2),   # 6 ·  8/7 @ Marlins      L 0-2
                                  (8.0, 2, 7, 1, 1, 3.81, 2, 6),   # 7 · 29/6 vs Angels      W 2-6
                                  (6.0, 1, 8, 2, 0, 3.94, 3, 2),   # 8 · 23/6 @ Pirates     W 3-2
                                  (6.0, 3, 8, 0, 1, 4.10, 5, 3),   # 9 · 17/6 vs Orioles     L 5-3
                              ],
                              "whip": 1.310, "fip": 3.80, "ip": 136.2, "g": 23,
                              "qs": 13, "k": 114, "baa": .280,
                              "estado": "", "ultimo_juego": ""},
                "local":     {"nombre": "Gasser", "mano": "L", "efe": 4.5,
                              "limite_pitches": 0,
                              "ultimas9": [
                                  (6.1, 3, 8, 1, 2, 4.54, 1, 3),   # 1 · 14/8 @ Dodgers      L 1-3
                                  (4.2, 3, 7, 2, 0, 4.57, 3, 4),   # 2 ·  8/8 vs Twins       W 3-4
                                  (5.0, 1, 4, 2, 0, 4.48, 3, 1),   # 3 ·  1/8 @ Angels       W 3-1
                                  (6.0, 2, 5, 0, 0, 4.71, 5, 8),   # 4 · 25/7 vs Rockies     W 5-8
                                  (5.0, 1, 3, 0, 1, 4.91, 1, 3),   # 5 · 19/7 vs Marlins     W 1-3
                                  (3.0, 7, 8, 0, 2, 5.25, 5, 14),  # 6 · 12/7 @ Pirates     L 5-14
                                  (7.2, 2, 4, 1, 1, 4.15, 10, 2),  # 7 ·  7/7 @ Cardinals   W 10-2
                                  (5.2, 3, 7, 1, 1, 4.54, 3, 5),   # 8 · 29/6 vs Reds        W 3-5
                                  (6.0, 2, 4, 1, 0, 4.50, 9, 4),   # 9 · 21/6 @ Braves       W 9-4
                              ],
                              "whip": 1.240, "fip": 4.64, "ip": 73.1, "g": 14,
                              "qs": 4, "k": 68, "baa": .250,
                              "estado": "", "ultimo_juego": ""},
            },
            "bullpen": {
                "visitante": [
                    ("Bazardo", 3.00, "57.0", 56, 16, 57),
                    ("Davila", 4.10, "26.1", 21, 11, 13),
                    ("Díaz", 0.0, "0.0", 0, 0, 0),
                    ("Domínguez", 4.95, "43.2", 38, 28, 51),
                    ("Ferrer", 3.63, "52.0", 56, 14, 43),
                    ("Gilbert, L", 3.35, "150.1", 115, 37, 157),
                    ("Hancock", 3.30, "128.0", 110, 32, 119),
                    ("Miller, B", 3.71, "89.2", 75, 18, 87),
                    ("Muñoz, A", 4.27, "46.1", 38, 18, 73),
                    ("Rucker", 4.91, "25.2", 25, 9, 30),
                    ("Speier", 2.76, "32.2", 26, 13, 29),
                    ("Woo", 4.10, "138.1", 121, 29, 137),
                ],
                "local": [
                    ("Anderson, G", 3.51, "51.1", 36, 20, 45),
                    ("Ashby", 3.39, "69.0", 62, 34, 97),
                    ("Drohan", 3.86, "100.1", 92, 33, 99),
                    ("Hall, D", 2.43, "40.2", 20, 28, 41),
                    ("Harrison", 2.84, "98.1", 83, 26, 122),
                    ("Henderson", 2.70, "63.1", 43, 12, 75),
                    ("May", 4.57, "124.0", 119, 42, 118),
                    ("Megill", 2.44, "48.0", 28, 12, 54),
                    ("Misiorowski", 1.75, "139.0", 73, 31, 210),
                    ("Patrick", 3.39, "87.2", 73, 34, 78),
                    ("Senzatela", 3.88, "58.0", 57, 18, 51),
                    ("Wilson, B", 4.40, "28.2", 37, 2, 25),
                ],
            },

            # ================================================================
            # DATOS PROYECTADOS POR PARTIDO (modelo externo)
            # Generado por construir_ejecutor.py desde proy_I3.txt.
            # Ver el bloque [3c-bis] de mlb2.py. Conviven con las claves crudas
            # de arriba, no las sustituyen. Todo es POR PARTIDO.
            # La MANO del bateador no viene en la proyeccion: se sigue leyendo
            # de 'alineacion_*', que es lo unico que la alimenta.
            # ================================================================
            "alineacion_proj_visitante": [   # Seattle Mariners
                # ord  pa    ab    h     1B    2B    3B    HR    RBI   R     BB    K     SB    CS    AVG   OBP   SLG
                (1,  4.77,  4.27,  1.01,  0.76,  0.17,  0.02,  0.07,  0.33,  0.52,  0.36,  0.80,  0.05,  0.02, .236, .316, .329),   # Brendan Donovan
                (2,  4.66,  4.12,  1.02,  0.60,  0.22,  0.01,  0.19,  0.53,  0.59,  0.42,  1.11,  0.16,  0.06, .246, .333, .444),   # Randy Arozarena
                (3,  4.55,  4.16,  0.92,  0.60,  0.15,  0.01,  0.16,  0.51,  0.47,  0.32,  1.16,  0.03,  0.01, .221, .287, .377),   # Dominic Canzone
                (4,  4.44,  4.06,  1.11,  0.67,  0.20,  0.01,  0.23,  0.67,  0.57,  0.34,  0.97,  0.14,  0.04, .274, .336, .498),   # Julio Rodríguez
                (5,  4.33,  3.96,  0.95,  0.68,  0.15,  0.00,  0.12,  0.46,  0.44,  0.30,  0.74,  0.15,  0.05, .239, .304, .369),   # Josh Naylor
                (6,  4.23,  3.69,  0.87,  0.52,  0.18,  0.01,  0.16,  0.49,  0.46,  0.50,  0.99,  0.03,  0.01, .236, .333, .422),   # Taylor Ward
                (7,  4.12,  3.75,  0.85,  0.61,  0.13,  0.03,  0.08,  0.39,  0.37,  0.28,  0.78,  0.05,  0.02, .227, .297, .342),   # Cole Young
                (8,  4.01,  3.65,  0.89,  0.63,  0.18,  0.00,  0.08,  0.39,  0.36,  0.33,  0.86,  0.02,  0.01, .245, .313, .362),   # Jhonny Pereda
                (9,  3.89,  3.63,  0.81,  0.49,  0.18,  0.02,  0.12,  0.42,  0.39,  0.23,  1.10,  0.08,  0.02, .222, .275, .379),   # Brock Rodden
            ],
            "alineacion_proj_local": [   # Milwaukee Brewers
                # ord  pa    ab    h     1B    2B    3B    HR    RBI   R     BB    K     SB    CS    AVG   OBP   SLG
                (1,  4.51,  4.07,  1.02,  0.68,  0.20,  0.02,  0.12,  0.44,  0.54,  0.42,  1.00,  0.19,  0.05, .251, .324, .401),   # Brice Turang
                (2,  4.40,  4.18,  1.08,  0.69,  0.22,  0.01,  0.17,  0.52,  0.49,  0.19,  1.02,  0.14,  0.05, .258, .295, .434),   # Jackson Chourio
                (3,  4.29,  3.79,  0.88,  0.51,  0.15,  0.02,  0.20,  0.53,  0.50,  0.47,  1.18,  0.08,  0.03, .232, .322, .443),   # Jake Bauers
                (4,  4.19,  3.83,  0.80,  0.50,  0.12,  0.01,  0.17,  0.50,  0.42,  0.28,  1.07,  0.01,  0.00, .210, .277, .381),   # Gary Sánchez
                (5,  4.09,  3.68,  0.91,  0.59,  0.16,  0.02,  0.14,  0.43,  0.46,  0.38,  1.02,  0.10,  0.03, .248, .323, .417),   # Christian Yelich
                (6,  3.99,  3.76,  0.92,  0.65,  0.17,  0.02,  0.08,  0.35,  0.37,  0.21,  0.72,  0.10,  0.03, .244, .288, .360),   # Joey Ortiz
                (7,  3.87,  3.47,  0.82,  0.51,  0.17,  0.03,  0.11,  0.40,  0.41,  0.36,  1.18,  0.11,  0.04, .237, .316, .397),   # Garrett Mitchell
                (8,  3.75,  3.44,  0.75,  0.50,  0.13,  0.03,  0.09,  0.40,  0.38,  0.29,  0.89,  0.25,  0.06, .217, .281, .351),   # David Hamilton
                (9,  3.62,  3.27,  0.80,  0.56,  0.15,  0.03,  0.06,  0.36,  0.36,  0.33,  0.72,  0.12,  0.04, .245, .319, .362),   # Luis Lara
            ],
            "bullpen_proj": {
                "visitante": [   # Seattle Mariners
                    #  nombre        rol     W     L     SV    HLD   IP    Outs   BF     H     HR    BB    K     R     ER    ERA
                    ("George Kirby", "SP",  0.38,  0.30,  0.00,  0.00,  5.80,  17.39,  24.24,  5.42,  0.82,  1.60,  5.73,  2.62,  2.41,  3.75),
                    ("Nick Davila",  "LR",  0.02,  0.03,  0.00,  0.20,  0.52,   1.57,   2.32,  0.53,  0.07,  0.26,  0.39,  0.26,  0.24,  4.08),
                    ("Michael Rucker", "MR",  0.01,  0.01,  0.01,  0.08,  0.26,   0.77,   1.12,  0.23,  0.03,  0.13,  0.27,  0.13,  0.12,  4.07),
                    ("Seranthony Domínguez", "MR",  0.01,  0.01,  0.00,  0.08,  0.25,   0.74,   1.10,  0.20,  0.03,  0.17,  0.31,  0.12,  0.11,  4.03),
                    ("Gabe Speier",  "MR",  0.01,  0.01,  0.00,  0.08,  0.26,   0.78,   1.08,  0.21,  0.03,  0.10,  0.31,  0.09,  0.09,  3.03),
                    ("Jhonathan Díaz", "MR",  0.01,  0.01,  0.00,  0.09,  0.26,   0.78,   1.09,  0.24,  0.03,  0.08,  0.21,  0.11,  0.10,  3.38),
                    ("Eduard Bazardo", "MR",  0.01,  0.01,  0.00,  0.08,  0.25,   0.76,   1.08,  0.22,  0.04,  0.11,  0.27,  0.12,  0.11,  3.80),
                    ("José A. Ferrer", "SU",  0.03,  0.04,  0.00,  0.26,  0.66,   1.97,   2.76,  0.58,  0.05,  0.23,  0.66,  0.25,  0.23,  3.13),
                    ("Andrés Muñoz", "CL",  0.04,  0.07,  0.27,  0.01,  0.45,   1.36,   1.94,  0.33,  0.04,  0.25,  0.65,  0.16,  0.15,  2.97),
                ],
                "local": [   # Milwaukee Brewers
                    #  nombre        rol     W     L     SV    HLD   IP    Outs   BF     H     HR    BB    K     R     ER    ERA
                    ("Robert Gasser", "SP",  0.33,  0.32,  0.00,  0.00,  5.74,  17.23,  24.37,  5.32,  0.77,  1.75,  5.21,  2.59,  2.38,  3.73),
                    ("Bryse Wilson", "LR",  0.03,  0.03,  0.00,  0.17,  0.56,   1.68,   2.37,  0.56,  0.08,  0.16,  0.45,  0.24,  0.22,  3.61),
                    ("Antonio Senzatela", "MR",  0.02,  0.01,  0.00,  0.11,  0.57,   1.71,   2.45,  0.57,  0.08,  0.18,  0.46,  0.27,  0.25,  3.98),
                    ("DL Hall",      "MR",  0.02,  0.01,  0.00,  0.12,  0.58,   1.75,   2.54,  0.50,  0.06,  0.30,  0.60,  0.26,  0.24,  3.65),
                    ("Grant Anderson", "MR",  0.02,  0.01,  0.00,  0.11,  0.57,   1.70,   2.46,  0.52,  0.08,  0.25,  0.52,  0.28,  0.25,  4.03),
                    ("Aaron Ashby",  "SU",  0.02,  0.02,  0.00,  0.13,  0.34,   1.03,   1.47,  0.28,  0.03,  0.17,  0.40,  0.13,  0.12,  3.14),
                    ("Chad Patrick", "SU",  0.02,  0.03,  0.00,  0.12,  0.34,   1.03,   1.43,  0.30,  0.05,  0.10,  0.34,  0.15,  0.14,  3.60),
                    ("Trevor Megill", "CL",  0.04,  0.07,  0.27,  0.00,  0.46,   1.37,   1.89,  0.36,  0.06,  0.17,  0.53,  0.18,  0.17,  3.26),
                ],
            },
        },
    }
    main_line = {
        'open_over': 1.95,
        'curr_over': 1.96,
        'open_under': 1.86,
        'curr_under': 1.82,
        'public_over': 88.0,
        'public_under': 12.0,
        'cash_over_visitante': 47.0,
        'cash_under_visitante': 53.0,
        'linea': 8,
    }

    return equipo_visitante, equipo_local, stats_partido, main_line


def main():
    equipo_visitante, equipo_local, mercado, totales = cargar_datos_partido()
    r = mlb.evaluar(mercado, totales, equipo_visitante, equipo_local)
    mlb.render(equipo_visitante, equipo_local, mercado, totales, r)


if __name__ == "__main__":
    main()
