import os
import types
_mpath = os.path.join(os.path.dirname(os.path.abspath(__file__)), "mlb2.py")
mlb = types.ModuleType("mlb2")
mlb.__file__ = _mpath
with open(_mpath, "r", encoding="utf-8") as _mf:
    exec(compile(_mf.read(), _mpath, "exec"), mlb.__dict__)


def cargar_datos_partido():
    fecha_partido = "22/08/2026"
    equipo_visitante = "Tampa Bay Rays"
    equipo_local = "Baltimore Orioles"
    stats_partido = {
        # CF: 1+7+5+7+2 = 22   CC: 5+6+10+6+10 = 37
        "cf_cc_visitante": (22, 37),
        # CF: 1+3+1+6+10 = 21   CC: 6+5+3+7+2 = 23
        "cf_cc_local": (21, 23),
        "racha_visitante": ["P", "G", "P", "G", "P"],
        "racha_local": ["P", "P", "P", "P", "G"],
        "resultados_visitante": [(1, 5), (7, 6), (5, 10), (7, 6), (2, 10)],
        "resultados_local":     [(1, 6), (3, 5), (1, 3), (6, 7), (10, 2)],
        "visitante_all_cash": 53.0,
        "visitante_all_public": 68.0,
        "visitante_ratio": 1.22,
        "local_all_cash": 47.0,
        "local_all_public": 32.0,
        "local_ratio": 0.82,
        "visitante_spread_open":    1.556,
        "visitante_spread_current": 1.536,
        "visitante_spread_public":  81.0,
        "visitante_spread_cash":    53.0,
        "local_spread_open":        2.646,
        "local_spread_current":     2.708,
        "local_spread_public":      19.0,
        "local_spread_cash":        47.0,
        "proyeccion": {
            "visitante": {"r": 4.51, "k_of": 7.25, "bb_of": 3.24,
                          "ip_staff": 8.64, "h_ac": 8.06, "bb_ac": 3.89,
                          "r_ac": 4.61, "er_ac": 4.24},
            "local":     {"r": 4.69, "k_of": 9.52, "bb_of": 3.89,
                          "ip_staff": 9.15, "h_ac": 9.33, "bb_ac": 3.24,
                          "r_ac": 4.43, "er_ac": 4.07},
        },
        "fundamentales": {
            "lanzadores": {
                "visitante": {"nombre": "Peralta, F", "mano": "R", "efe": 5.3,
                              "limite_pitches": 0,
                              "ultimas9": [
                                  (4.2, 2, 1, 3, 0, 5.27, 2, 10),  # 1 · 16/8 vs Orioles    L 10-2
                                  (6.0, 3, 6, 1, 1, 5.33, 10, 6),  # 2 · 10/8 @ Athletics  W 10-6
                                  (3.2, 7, 9, 1, 2, 5.37, 9, 7),   # 3 ·  4/8 @ Rockies    W 9-7
                                  (4.0, 2, 6, 2, 0, 4.99, 3, 8),   # 4 · 26/7 vs Dodgers    W 3-8
                                  (5.1, 7, 8, 2, 2, 5.01, 3, 8),   # 5 · 20/7 @ Brewers    L 3-8
                                  (4.1, 2, 3, 5, 1, 4.66, 0, 4),   # 6 · 11/7 vs Red Sox    L 4-0
                                  (4.2, 1, 6, 1, 1, 4.68, 7, 6),   # 7 ·  6/7 @ Braves     W 7-6
                                  (4.0, 5, 7, 3, 1, 4.82, 3, 9),   # 8 ·  1/7 @ Blue Jays  L 3-9
                                  (5.2, 0, 5, 1, 0, 4.53, 4, 3),   # 9 · 25/6 vs Cubs       L 4-3
                              ],
                              "whip": 1.48, "fip": 4.62, "ip": 128.0, "g": 25,
                              "qs": 5, "k": 123, "baa": 0.27,
                              "estado": "", "ultimo_juego": "16/8/26"},
                "local":     {"nombre": "Rogers, Tr", "mano": "L", "efe": 4.2,
                              "limite_pitches": 0,
                              "ultimas9": [
                                  (6.0, 1, 7, 1, 1, 4.15, 10, 2),  # 1 · 16/8 @ Rays        W 10-2
                                  (4.0, 2, 4, 2, 1, 4.21, 5, 9),   # 2 · 10/8 @ Twins       L 5-9
                                  (6.0, 2, 3, 0, 1, 4.20, 2, 5),   # 3 ·  5/8 vs Angels     W 2-5
                                  (6.0, 4, 8, 0, 0, 4.27, 10, 9),  # 4 · 29/7 @ Tigers      W 10-9
                                  (7.0, 2, 6, 0, 0, 4.17, 6, 7),   # 5 · 24/7 vs Braves     L 7-6
                                  (6.1, 1, 7, 1, 0, 4.28, 4, 2),   # 6 · 18/7 @ Astros      W 4-2
                                  (6.0, 1, 5, 2, 1, 4.48, 2, 3),   # 7 ·  9/7 vs Cubs       W 2-3
                                  (5.0, 0, 2, 5, 0, 4.70, 3, 0),   # 8 ·  3/7 @ Reds       W 3-0
                                  (6.1, 1, 5, 0, 0, 4.99, 1, 3),   # 9 · 26/6 vs Nationals  W 1-3
                              ],
                              "whip": 1.25, "fip": 3.66, "ip": 125.2, "g": 23,
                              "qs": 11, "k": 108, "baa": 0.25,
                              "estado": "", "ultimo_juego": "16/8/26"},
            },
            "bullpen": {
                "visitante": [
                    ("Baker", 1.47, "49.0", 27, 16, 55),
                    ("Booser", 1.84, "29.1", 18, 6, 38),
                    ("Cleavinger", 3.96, "36.1", 32, 17, 48),
                    ("Kelly", 1.91, "56.2", 39, 9, 44),
                    ("Legumina", 3.81, "54.1", 53, 13, 40),
                    ("Martinez, N", 3.05, "141.2", 139, 22, 83),
                    ("Matz", 6.17, "65.2", 64, 21, 49),
                    ("McClanahan", 3.25, "102.1", 80, 35, 94),
                    ("Peralta, F", 5.27, "128.0", 136, 53, 123),
                    ("Roycroft", 9.13, "22.2", 35, 11, 17),
                    ("Seymour, I", 4.11, "96.1", 78, 31, 115),
                    ("Wells, T", 2.83, "60.1", 45, 15, 61),
                ],
                "local": [
                    ("Baz", 4.02, "145.2", 147, 49, 132),
                    ("Bradish", 3.65, "133.0", 123, 58, 124),
                    ("Cano", 3.27, "41.1", 35, 10, 38),
                    ("Garcia, Ri", 3.42, "52.2", 31, 18, 54),
                    ("Hoppe", 5.01, "32.1", 31, 12, 37),
                    ("Kittredge", 3.62, "37.1", 41, 10, 31),
                    ("Rogers, Tr", 4.15, "125.2", 122, 35, 108),
                    ("Sanders", 5.60, "17.2", 14, 12, 22),
                    ("Suárez, A", 3.91, "53.0", 47, 19, 36),
                    ("Walker, J", 2.70, "16.2", 15, 6, 15),
                    ("Wolfram", 5.59, "37.0", 41, 13, 43),
                    ("Young", 3.52, "117.2", 117, 42, 96),
                ],
            },

            # ================================================================
            # DATOS PROYECTADOS POR PARTIDO (modelo externo)
            # Generado por construir_ejecutor.py desde proy_R3.txt.
            # Ver el bloque [3c-bis] de mlb2.py. Conviven con las claves crudas
            # de arriba, no las sustituyen. Todo es POR PARTIDO.
            # La MANO del bateador no viene en la proyeccion: se sigue leyendo
            # de 'alineacion_*', que es lo unico que la alimenta.
            # ================================================================
            "alineacion_proj_visitante": [   # Tampa Bay Rays
                # ord  pa    ab    h     1B    2B    3B    HR    RBI   R     BB    K     SB    CS    AVG   OBP   SLG
                (1,  4.83,  4.31,  1.32,  0.91,  0.24,  0.01,  0.16,  0.56,  0.69,  0.48,  0.62,  0.03,  0.01, .307, .381, .480),   # Yandy Díaz
                (2,  4.73,  4.31,  1.08,  0.72,  0.21,  0.02,  0.13,  0.52,  0.55,  0.39,  1.02,  0.07,  0.02, .249, .315, .396),   # Ryan Vilade
                (3,  4.61,  4.29,  1.08,  0.70,  0.23,  0.02,  0.13,  0.54,  0.54,  0.29,  0.87,  0.18,  0.06, .251, .303, .404),   # Jonny DeLuca
                (4,  4.50,  4.00,  1.15,  0.67,  0.19,  0.01,  0.28,  0.81,  0.62,  0.48,  0.72,  0.04,  0.01, .288, .366, .551),   # Junior Caminero
                (5,  4.40,  4.18,  1.22,  1.06,  0.11,  0.04,  0.01,  0.41,  0.42,  0.20,  0.45,  0.36,  0.10, .291, .326, .343),   # Chandler Simpson
                (6,  4.30,  4.03,  0.96,  0.62,  0.22,  0.01,  0.11,  0.51,  0.44,  0.25,  1.04,  0.28,  0.07, .238, .285, .377),   # Jorge Mateo
                (7,  4.18,  3.82,  0.80,  0.48,  0.19,  0.01,  0.13,  0.47,  0.41,  0.32,  1.14,  0.06,  0.02, .210, .278, .363),   # Kenny Piper
                (8,  4.06,  3.55,  0.90,  0.71,  0.11,  0.01,  0.07,  0.39,  0.43,  0.41,  0.54,  0.02,  0.01, .255, .348, .350),   # Liam Hicks
                (9,  3.95,  3.50,  0.79,  0.56,  0.16,  0.02,  0.05,  0.30,  0.41,  0.43,  0.86,  0.17,  0.04, .224, .312, .320),   # Taylor Walls
            ],
            "alineacion_proj_local": [   # Baltimore Orioles
                # ord  pa    ab    h     1B    2B    3B    HR    RBI   R     BB    K     SB    CS    AVG   OBP   SLG
                (1,  4.62,  4.02,  0.96,  0.62,  0.18,  0.03,  0.14,  0.43,  0.60,  0.57,  1.04,  0.15,  0.05, .239, .340, .397),   # Jackson Holliday
                (2,  4.50,  3.98,  1.00,  0.57,  0.19,  0.01,  0.24,  0.62,  0.62,  0.43,  1.08,  0.03,  0.01, .252, .339, .484),   # Pete Alonso
                (3,  4.40,  3.84,  1.00,  0.56,  0.19,  0.03,  0.21,  0.60,  0.58,  0.52,  0.94,  0.12,  0.03, .260, .354, .489),   # Gunnar Henderson
                (4,  4.29,  3.83,  0.87,  0.53,  0.15,  0.01,  0.18,  0.56,  0.49,  0.41,  1.25,  0.03,  0.01, .227, .310, .413),   # Tyler O'Neill
                (5,  4.19,  3.77,  0.91,  0.51,  0.15,  0.01,  0.24,  0.63,  0.54,  0.38,  1.04,  0.01,  0.00, .241, .317, .475),   # Samuel Basallo
                (6,  4.08,  3.54,  0.87,  0.55,  0.16,  0.01,  0.14,  0.45,  0.49,  0.52,  0.98,  0.12,  0.04, .246, .347, .420),   # Dylan Beavers
                (7,  3.98,  3.64,  0.81,  0.47,  0.15,  0.02,  0.17,  0.50,  0.45,  0.30,  1.17,  0.03,  0.01, .224, .291, .420),   # Coby Mayo
                (8,  3.87,  3.38,  0.78,  0.48,  0.14,  0.01,  0.16,  0.46,  0.47,  0.44,  1.17,  0.10,  0.03, .232, .327, .419),   # Colton Cowser
                (9,  3.75,  3.40,  0.83,  0.54,  0.14,  0.06,  0.10,  0.42,  0.43,  0.33,  0.83,  0.12,  0.04, .244, .314, .401),   # Leody Taveras
            ],
            "bullpen_proj": {
                "visitante": [   # Tampa Bay Rays
                    #  nombre        rol     W     L     SV    HLD   IP    Outs   BF     H     HR    BB    K     R     ER    ERA
                    ("Freddy Peralta", "SP",  0.34,  0.33,  0.00,  0.00,  5.39,  16.18,  23.63,  5.03,  1.06,  2.49,  6.04,  3.02,  2.78,  4.63),
                    ("Chris Roycroft", "LR",  0.03,  0.03,  0.00,  0.24,  0.78,   2.34,   3.52,  0.80,  0.11,  0.42,  0.65,  0.42,  0.39,  4.52),
                    ("Steven Matz",  "MR",  0.01,  0.01,  0.01,  0.10,  0.34,   1.03,   1.44,  0.32,  0.05,  0.10,  0.36,  0.16,  0.14,  3.74),
                    ("Cam Booser",   "MR",  0.01,  0.01,  0.00,  0.10,  0.36,   1.09,   1.55,  0.30,  0.06,  0.16,  0.46,  0.16,  0.15,  3.61),
                    ("Garrett Cleavinger", "MR",  0.01,  0.01,  0.00,  0.10,  0.36,   1.09,   1.53,  0.28,  0.05,  0.17,  0.50,  0.14,  0.13,  3.19),
                    ("Casey Legumina", "MR",  0.01,  0.01,  0.00,  0.10,  0.34,   1.02,   1.51,  0.34,  0.06,  0.16,  0.32,  0.19,  0.18,  4.69),
                    ("Tyler Wells",  "SU",  0.02,  0.03,  0.00,  0.12,  0.33,   0.99,   1.39,  0.30,  0.07,  0.11,  0.36,  0.17,  0.15,  4.20),
                    ("Kevin Kelly",  "SU",  0.01,  0.03,  0.01,  0.11,  0.32,   0.96,   1.38,  0.32,  0.05,  0.10,  0.30,  0.15,  0.14,  3.92),
                    ("Bryan Baker",  "CL",  0.03,  0.08,  0.23,  0.01,  0.41,   1.22,   1.74,  0.35,  0.07,  0.19,  0.50,  0.18,  0.16,  3.60),
                ],
                "local": [   # Baltimore Orioles
                    #  nombre        rol     W     L     SV    HLD   IP    Outs   BF     H     HR    BB    K     R     ER    ERA
                    ("Trevor Rogers", "SP",  0.36,  0.29,  0.00,  0.00,  5.67,  17.00,  24.54,  5.98,  0.70,  1.84,  4.19,  2.87,  2.64,  4.19),
                    ("Cam Sanders",  "LR",  0.03,  0.02,  0.00,  0.22,  0.63,   1.88,   2.73,  0.55,  0.06,  0.34,  0.60,  0.26,  0.24,  3.39),
                    ("Grant Wolfram", "MR",  0.02,  0.01,  0.00,  0.10,  0.45,   1.35,   1.95,  0.44,  0.05,  0.19,  0.37,  0.21,  0.19,  3.90),
                    ("Josh Walker",  "MR",  0.02,  0.01,  0.00,  0.10,  0.45,   1.34,   1.96,  0.46,  0.05,  0.19,  0.36,  0.23,  0.21,  4.23),
                    ("Anthony Nunez", "MR",  0.02,  0.01,  0.00,  0.10,  0.44,   1.33,   1.90,  0.42,  0.05,  0.17,  0.42,  0.20,  0.19,  3.80),
                    ("Alex Hoppe",   "MR",  0.02,  0.01,  0.00,  0.10,  0.44,   1.31,   1.92,  0.45,  0.04,  0.18,  0.35,  0.20,  0.19,  3.87),
                    ("Rico Garcia",  "SU",  0.04,  0.03,  0.00,  0.25,  0.62,   1.87,   2.63,  0.57,  0.08,  0.22,  0.58,  0.27,  0.25,  3.59),
                    ("Andrew Kittredge", "CC",  0.02,  0.04,  0.14,  0.00,  0.23,   0.69,   0.96,  0.22,  0.02,  0.06,  0.20,  0.09,  0.09,  3.43),
                    ("Yennier Cano", "CC",  0.02,  0.04,  0.13,  0.00,  0.23,   0.68,   0.96,  0.22,  0.02,  0.07,  0.20,  0.09,  0.09,  3.41),
                ],
            },
        },
    }
    main_line = {
        'open_over': 1.69,
        'curr_over': 1.876,
        'open_under': 2.09,
        'curr_under': 2.052,
        'public_over': 77.0,
        'public_under': 23.0,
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