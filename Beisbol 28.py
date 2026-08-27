import os
import types
_mpath = os.path.join(os.path.dirname(os.path.abspath(__file__)), "mlb2.py")
mlb = types.ModuleType("mlb2")
mlb.__file__ = _mpath
with open(_mpath, "r", encoding="utf-8") as _mf:
    exec(compile(_mf.read(), _mpath, "exec"), mlb.__dict__)


def cargar_datos_partido():
    fecha_partido = "20/08/2026"
    equipo_visitante = "Athletics"
    equipo_local = "Kansas City Royals"
    stats_partido = {
        # CF: 7+3+5+5+3 = 23   CC: 9+4+9+2+5 = 29
        "cf_cc_visitante": (23, 29),
        # CF: 9+4+9+3+0 = 25   CC: 7+3+5+0+1 = 16
        "cf_cc_local": (25, 16),
        "racha_visitante": ["P", "P", "P", "G", "P"],
        "racha_local": ["G", "G", "G", "G", "P"],
        "resultados_visitante": [(7, 9), (3, 4), (5, 9), (5, 2), (3, 5)],
        "resultados_local":     [(9, 7), (4, 3), (9, 5), (3, 0), (0, 1)],
        "visitante_open": 2.172,
        "visitante_current": 2.246,
        "visitante_all_cash": 58.0,
        "visitante_all_public": 43.0,
        "visitante_ratio": 1.39,
        "local_open": 1.786,
        "local_current": 1.738,
        "local_all_cash": 42.0,
        "local_all_public": 57.0,
        "local_ratio": 0.72,
        "visitante_spread_current": 1.562,
        "visitante_spread_public":  54.0,
        "visitante_spread_cash":    57.0,
        "local_spread_current":     2.63,
        "local_spread_public":      46.0,
        "local_spread_cash":        43.0,
        "proyeccion": {
            "visitante": {"r": 5.01, "k_of": 6.80, "bb_of": 3.48,
                          "ip_staff": 8.67, "h_ac": 9.18, "bb_ac": 3.77,
                          "r_ac": 4.68, "er_ac": 4.31},
            "local":     {"r": 4.76, "k_of": 7.13, "bb_of": 3.77,
                          "ip_staff": 9.13, "h_ac": 10.23, "bb_ac": 3.48,
                          "r_ac": 4.94, "er_ac": 4.55},
        },
        "fundamentales": {
            "lanzadores": {
                "visitante": {"nombre": "Jump", "mano": "L", "efe": 4.5,
                              "limite_pitches": 0,
                              "ultimas9": [
                                  (5.1, 3, 3, 4, 1, 4.50, 8, 3),   # 1 · 14/8 vs Rangers      W 3-8
                                  (6.0, 2, 6, 2, 0, 4.46, 7, 3),   # 2 ·  8/8 @ Red Sox      W 7-3
                                  (3.2, 6, 4, 6, 0, 4.59, 0, 11),  # 3 ·  2/8 vs Tigers       L 11-0
                                  (6.0, 0, 3, 4, 0, 4.00, 4, 3),   # 4 · 28/7 vs Red Sox      W 3-4
                                  (4.2, 6, 8, 4, 3, 4.42, 5, 15),  # 5 · 22/7 @ Diamondbacks  L 5-15
                                  (3.2, 3, 4, 2, 0, 3.78, 4, 23),  # 6 · 17/7 vs Nationals    L 23-4
                                  (5.2, 1, 5, 2, 0, 3.51, 0, 1),   # 7 · 11/7 @ White Sox     L 0-1
                                  (3.0, 6, 8, 2, 2, 3.98, 8, 9),   # 8 ·  5/7 vs Marlins      L 9-8
                                  (4.2, 5, 11, 0, 2, 2.93, 4, 9),  # 9 · 29/6 vs Dodgers      L 9-4
                              ],
                              "whip": 1.450, "fip": 3.78, "ip": 78.0, "g": 15,
                              "qs": 5, "k": 85, "baa": .260,
                              "estado": "", "ultimo_juego": "14/08/26"},
                "local":     {"nombre": "Dobnak", "mano": "R", "efe": 1.7,
                              "limite_pitches": 0,
                              "ultimas9": [
                                  (5.2, 0, 4, 2, 0, 1.73, 0, 1),   # 1 · 15/8 @ Angels        L 0-1
                                  (5.0, 4, 10, 1, 0, 2.00, 2, 10), # 2 ·  9/8 vs Cubs         L 10-2
                                  (5.0, 1, 3, 3, 0, 1.16, 8, 2),   # 3 ·  4/8 vs Twins        W 2-8
                                  (7.0, 0, 4, 1, 0, 1.04, 0, 4),   # 4 · 29/7 @ Twins        W 4-0
                                  (5.0, 0, 4, 1, 0, 1.42, 3, 4),   # 5 · 23/7 @ Tigers       L 3-4
                                  (4.1, 1, 4, 4, 1, 1.93, 6, 1),   # 6 · 18/7 vs Padres       W 1-6
                                  (5.2, 0, 3, 3, 0, 1.86, 2, 6),   # 7 ·  8/7 @ Mets          L 2-6
                                  (4.0, 2, 6, 1, 1, 4.50, 2, 5),   # 8 ·  2/7 vs Rays         L 5-2
                              ],
                              "whip": 1.300, "fip": 3.70, "ip": 41.2, "g": 8,
                              "qs": 1, "k": 25, "baa": .240,
                              "estado": "", "ultimo_juego": "15/08/26"},
            },
            "bullpen": {
                "visitante": [
                    ("Alvarado", 4.50, "40.0", 30, 19, 48),
                    ("Basso", 3.91, "23.0", 28, 3, 19),
                    ("Blewett", 2.93, "15.1", 18, 5, 10),
                    ("Ginn", 3.53, "127.1", 102, 53, 114),
                    ("Harris, H", 3.79, "54.2", 51, 35, 72),
                    ("Juenger", 7.98, "14.2", 21, 7, 6),
                    ("Lopez, J", 5.22, "88.0", 89, 46, 81),
                    ("Medina", 3.51, "56.1", 53, 30, 67),
                    ("Perkins", 6.96, "85.1", 93, 33, 98),
                    ("Rashi", 9.82, "3.2", 3, 1, 4),
                    ("Rom", 7.00, "9.0", 12, 6, 15),
                    ("Springs", 6.02, "113.2", 121, 47, 89),
                ],
                "local": [
                    ("Black", 3.77, "28.2", 27, 19, 19),
                    ("Cameron", 4.16, "138.1", 126, 43, 126),
                    ("Cruz", 4.37, "47.1", 39, 18, 51),
                    ("Duran, C", 0.00, "1.0", 1, 0, 1),
                    ("Kimbrel", 4.38, "37.0", 30, 17, 33),
                    ("Lange", 5.98, "49.2", 49, 26, 53),
                    ("Lugo, S", 4.71, "145.1", 155, 46, 111),
                    ("Lynch IV", 2.83, "54.0", 39, 16, 41),
                    ("Pearson", 2.73, "29.2", 20, 16, 25),
                    ("Schreiber", 3.60, "45.0", 40, 21, 33),
                    ("Thomas", 18.41, "7.1", 16, 6, 5),
                    ("Wacha", 3.58, "155.2", 138, 41, 120),
                ],
            },

            # ================================================================
            # DATOS PROYECTADOS POR PARTIDO (modelo externo)
            # Generado por construir_ejecutor.py desde proy_H3.txt.
            # Ver el bloque [3c-bis] de mlb2.py. Conviven con las claves crudas
            # de arriba, no las sustituyen. Todo es POR PARTIDO.
            # La MANO del bateador no viene en la proyeccion: se sigue leyendo
            # de 'alineacion_*', que es lo unico que la alimenta.
            # ================================================================
            "alineacion_proj_visitante": [   # Athletics
                # ord  pa    ab    h     1B    2B    3B    HR    RBI   R     BB    K     SB    CS    AVG   OBP   SLG
                (1,  4.99,  4.55,  1.31,  0.95,  0.24,  0.03,  0.10,  0.53,  0.70,  0.34,  1.09,  0.27,  0.08, .289, .352, .419),   # Henry Bolte
                (2,  4.87,  4.34,  1.38,  0.96,  0.29,  0.04,  0.09,  0.63,  0.66,  0.45,  0.38,  0.08,  0.02, .318, .392, .466),   # Jeff McNeil
                (3,  4.77,  4.33,  1.14,  0.77,  0.22,  0.01,  0.13,  0.65,  0.57,  0.39,  1.00,  0.13,  0.04, .263, .331, .413),   # Zack Gelof
                (4,  4.66,  4.11,  1.14,  0.72,  0.26,  0.03,  0.13,  0.69,  0.58,  0.53,  0.77,  0.14,  0.04, .278, .363, .453),   # Lawrence Butler
                (5,  4.54,  4.19,  1.07,  0.73,  0.22,  0.02,  0.10,  0.58,  0.50,  0.26,  1.02,  0.06,  0.02, .255, .313, .390),   # Max Muncy
                (6,  4.43,  3.95,  1.11,  0.71,  0.26,  0.03,  0.12,  0.58,  0.54,  0.44,  0.57,  0.03,  0.01, .281, .358, .449),   # Carlos Cortes
                (7,  4.33,  3.95,  0.90,  0.64,  0.18,  0.01,  0.08,  0.43,  0.45,  0.32,  0.99,  0.01,  0.00, .228, .296, .334),   # Brian Serven
                (8,  4.21,  3.70,  1.07,  0.74,  0.22,  0.03,  0.08,  0.47,  0.54,  0.46,  0.48,  0.04,  0.01, .288, .374, .425),   # Donovan Walton
                (9,  4.10,  3.74,  1.07,  0.82,  0.19,  0.01,  0.04,  0.44,  0.48,  0.32,  0.48,  0.07,  0.02, .286, .348, .376),   # Darell Hernaiz
            ],
            "alineacion_proj_local": [   # Kansas City Royals
                # ord  pa    ab    h     1B    2B    3B    HR    RBI   R     BB    K     SB    CS    AVG   OBP   SLG
                (1,  4.75,  4.16,  1.08,  0.70,  0.27,  0.02,  0.10,  0.43,  0.70,  0.55,  0.69,  0.07,  0.02, .261, .353, .404),   # Nick Loftin
                (2,  4.63,  4.04,  1.27,  0.74,  0.33,  0.02,  0.18,  0.63,  0.76,  0.56,  0.71,  0.28,  0.09, .314, .401, .536),   # Bobby Witt Jr.
                (3,  4.52,  4.04,  1.20,  0.80,  0.29,  0.02,  0.09,  0.62,  0.57,  0.47,  0.62,  0.15,  0.04, .298, .374, .447),   # Maikel Garcia
                (4,  4.41,  4.06,  1.09,  0.67,  0.23,  0.01,  0.18,  0.78,  0.52,  0.30,  0.81,  0.00,  0.00, .269, .327, .464),   # Salvador Perez
                (5,  4.30,  3.81,  0.94,  0.64,  0.19,  0.02,  0.10,  0.51,  0.48,  0.43,  0.78,  0.03,  0.01, .248, .334, .385),   # Vinnie Pasquantino
                (6,  4.20,  3.62,  0.96,  0.60,  0.25,  0.02,  0.08,  0.46,  0.49,  0.54,  0.85,  0.10,  0.04, .266, .369, .419),   # Isaac Collins
                (7,  4.10,  3.74,  0.96,  0.67,  0.23,  0.01,  0.05,  0.45,  0.44,  0.32,  0.88,  0.32,  0.06, .256, .321, .364),   # Tyler Tolbert
                (8,  3.99,  3.73,  0.95,  0.67,  0.19,  0.02,  0.07,  0.52,  0.40,  0.22,  0.77,  0.03,  0.01, .254, .302, .372),   # Michael Massey
                (9,  3.87,  3.43,  0.80,  0.54,  0.19,  0.01,  0.07,  0.40,  0.44,  0.40,  1.04,  0.03,  0.01, .234, .321, .353),   # Luke Maile
            ],
            "bullpen_proj": {
                "visitante": [   # Athletics
                    #  nombre        rol     W     L     SV    HLD   IP    Outs   BF     H     HR    BB    K     R     ER    ERA
                    ("Gage Jump",    "SP",  0.38,  0.29,  0.00,  0.00,  5.39,  16.17,  24.21,  5.82,  0.57,  2.41,  4.50,  3.04,  2.80,  4.68),
                    ("Taylor Rashi", "LR",  0.03,  0.04,  0.00,  0.28,  0.79,   2.36,   3.46,  0.81,  0.07,  0.33,  0.64,  0.36,  0.33,  3.81),
                    ("Scott Blewett", "MR",  0.01,  0.01,  0.01,  0.11,  0.37,   1.11,   1.64,  0.41,  0.04,  0.13,  0.26,  0.20,  0.19,  4.55),
                    ("Brady Basso",  "MR",  0.01,  0.01,  0.00,  0.11,  0.37,   1.10,   1.62,  0.42,  0.04,  0.12,  0.27,  0.20,  0.19,  4.55),
                    ("Drew Rom",     "MR",  0.01,  0.01,  0.00,  0.11,  0.37,   1.10,   1.62,  0.38,  0.04,  0.16,  0.31,  0.19,  0.18,  4.33),
                    ("Hayden Juenger", "MR",  0.01,  0.01,  0.01,  0.11,  0.36,   1.08,   1.65,  0.41,  0.04,  0.16,  0.24,  0.23,  0.21,  5.19),
                    ("Luis Medina",  "SU",  0.02,  0.02,  0.00,  0.12,  0.31,   0.94,   1.37,  0.30,  0.03,  0.14,  0.29,  0.15,  0.14,  3.92),
                    ("Elvis Alvarado", "SU",  0.01,  0.02,  0.01,  0.12,  0.31,   0.92,   1.36,  0.30,  0.03,  0.15,  0.29,  0.15,  0.14,  4.10),
                    ("Hogan Harris", "CL",  0.03,  0.08,  0.25,  0.01,  0.41,   1.23,   1.84,  0.41,  0.04,  0.22,  0.37,  0.20,  0.18,  4.00),
                ],
                "local": [   # Kansas City Royals
                    #  nombre        rol     W     L     SV    HLD   IP    Outs   BF     H     HR    BB    K     R     ER    ERA
                    ("Randy Dobnak", "SP",  0.31,  0.33,  0.00,  0.00,  5.45,  16.34,  24.69,  6.50,  0.51,  1.96,  3.42,  3.19,  2.94,  4.85),
                    ("Mason Black",  "LR",  0.03,  0.02,  0.00,  0.21,  0.77,   2.31,   3.38,  0.82,  0.08,  0.28,  0.61,  0.37,  0.34,  3.93),
                    ("Craig Kimbrel", "MR",  0.02,  0.01,  0.00,  0.09,  0.47,   1.42,   2.07,  0.44,  0.05,  0.22,  0.49,  0.22,  0.20,  3.81),
                    ("Alex Lange",   "MR",  0.02,  0.01,  0.00,  0.09,  0.48,   1.44,   2.10,  0.44,  0.04,  0.23,  0.51,  0.21,  0.19,  3.55),
                    ("Connor Thomas", "MR",  0.02,  0.01,  0.00,  0.09,  0.48,   1.44,   2.10,  0.53,  0.04,  0.15,  0.34,  0.23,  0.21,  3.97),
                    ("Carlos Duran", "MR",  0.02,  0.01,  0.00,  0.09,  0.47,   1.41,   2.10,  0.44,  0.04,  0.25,  0.47,  0.23,  0.21,  3.97),
                    ("John Schreiber", "SU",  0.04,  0.03,  0.00,  0.22,  0.61,   1.82,   2.67,  0.63,  0.06,  0.24,  0.54,  0.30,  0.28,  4.13),
                    ("Nate Pearson", "CC",  0.02,  0.04,  0.12,  0.00,  0.20,   0.60,   0.89,  0.20,  0.02,  0.09,  0.20,  0.10,  0.09,  4.04),
                    ("Steven Cruz",  "CC",  0.03,  0.04,  0.12,  0.00,  0.21,   0.62,   0.90,  0.20,  0.02,  0.08,  0.22,  0.10,  0.09,  3.91),
                ],
            },
        },
    }
    main_line = {
        'open_over': 1.67,
        'curr_over': 1.83,
        'open_under': 2.16,
        'curr_under': 1.95,
        'public_over': 79.0,
        'public_under': 21.0,
        'cash_over_visitante': 49.0,
        'cash_under_visitante': 51.0,
        'linea': 8,
    }

    return equipo_visitante, equipo_local, stats_partido, main_line



def main():
    equipo_visitante, equipo_local, mercado, totales = cargar_datos_partido()
    r = mlb.evaluar(mercado, totales, equipo_visitante, equipo_local)
    mlb.render(equipo_visitante, equipo_local, mercado, totales, r)


if __name__ == "__main__":
    main()
