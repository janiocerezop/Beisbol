import os
import types
_mpath = os.path.join(os.path.dirname(os.path.abspath(__file__)), "mlb2.py")
mlb = types.ModuleType("mlb2")
mlb.__file__ = _mpath
with open(_mpath, "r", encoding="utf-8") as _mf:
    exec(compile(_mf.read(), _mpath, "exec"), mlb.__dict__)


def cargar_datos_partido():
    fecha_partido = "21/08/2026"
    equipo_visitante = "Chicago Cubs"
    equipo_local = "Seattle Mariners"
    stats_partido = {
        # CF: 0+4+7+4+4 = 19   CC: 3+3+5+11+8 = 30
        "cf_cc_visitante": (19, 30),
        # CF: 4+7+0+3+10 = 24   CC: 7+5+22+2+5 = 41
        "cf_cc_local": (24, 41),
        "racha_visitante": ["P", "G", "G", "P", "P"],
        "racha_local": ["P", "G", "P", "G", "G"],
        "resultados_visitante": [(0, 3), (4, 3), (7, 5), (4, 11), (4, 8)],
        "resultados_local":     [(4, 7), (7, 5), (0, 22), (3, 2), (10, 5)],
        "visitante_all_cash": 56.0,
        "visitante_all_public": 69.0,
        "visitante_ratio": 1.28,
        "local_all_cash": 44.0,
        "local_all_public": 31.0,
        "local_ratio": 0.78,
        "visitante_spread_open":    1.42,
        "visitante_spread_current": 1.41,
        "visitante_spread_public":  90.0,
        "visitante_spread_cash":    56.0,
        "local_spread_open":        2.69,
        "local_spread_current":     2.73,
        "local_spread_public":      10.0,
        "local_spread_cash":        44.0,
        "proyeccion": {
            "visitante": {"r": 4.22, "k_of": 8.14, "bb_of": 3.39,
                          "ip_staff": 8.69, "h_ac": 7.77, "bb_ac": 2.97,
                          "r_ac": 3.81, "er_ac": 3.51},
            "local":     {"r": 3.90, "k_of": 7.80, "bb_of": 2.97,
                          "ip_staff": 9.15, "h_ac": 8.39, "bb_ac": 3.39,
                          "r_ac": 4.15, "er_ac": 3.82},
        },
        "fundamentales": {
            "lanzadores": {
                "visitante": {"nombre": "Boyd", "mano": "L", "efe": 4.0,
                              "limite_pitches": 0,
                              "ultimas9": [
                                  (5.1, 7, 5, 3, 4, 4.02, 4, 8),  # 1 · 15/8 vs Cardinals       L 8-4
                                  (7.0, 2, 5, 3, 1, 3.50, 10, 2), # 2 · 9/8 @ Royals           W 10-2
                                  (6.2, 4, 9, 1, 2, 3.59, 5, 10), # 3 · 3/8 vs Dodgers         W 5-10
                                  (7.0, 0, 4, 2, 0, 3.41, 2, 3),  # 4 · 29/7 @ Cardinals       L 2-3
                                  (7.0, 1, 7, 3, 0, 3.81, 3, 2),  # 5 · 24/7 @ Pirates         W 3-2
                                  (6.0, 1, 3, 1, 1, 4.15, 2, 6),  # 6 · 18/7 vs Twins           W 2-6
                                  (6.1, 4, 6, 1, 1, 4.50, 8, 4),  # 7 · 12/7 @ Reds            W 8-4
                                  (6.0, 0, 3, 2, 0, 4.31, 5, 2),  # 8 · 7/7 @ Orioles          W 5-2
                                  (5.0, 3, 8, 0, 2, 5.08, 7, 9),  # 9 · 30/6 vs Padres         W 7-9
                              ],
                              "whip": 1.24, "fip": 4.68, "ip": 85.0, "g": 15,
                              "qs": 6, "k": 68, "baa": .250,
                              "estado": "", "ultimo_juego": "15/8/26"},
                "local":     {"nombre": "Hancock", "mano": "R", "efe": 3.3,
                              "limite_pitches": 0,
                              "ultimas9": [
                                  (7.0, 2, 5, 2, 1, 3.31, 10, 5), # 1 · 15/8 @ Astros          W 10-5
                                  (4.2, 2, 9, 1, 0, 3.35, 1, 4),  # 2 · 9/8 vs Rays            L 4-1
                                  (6.0, 3, 8, 2, 1, 3.33, 0, 8),  # 3 · 4/8 vs Tigers          L 8-0
                                  (5.0, 3, 8, 0, 1, 3.26, 2, 4),  # 4 · 29/7 @ Dodgers         L 2-4
                                  (6.0, 2, 5, 1, 1, 3.16, 3, 5),  # 5 · 22/7 vs Reds           L 5-3
                                  (1.2, 0, 0, 1, 0, 3.17, 8, 2),  # 6 · 12/7 @ Rays            W 8-2
                                  (7.0, 0, 2, 2, 0, 3.23, 0, 4),  # 7 · 5/7 vs Blue Jays       W 0-4
                                  (5.2, 1, 5, 3, 0, 3.47, 5, 6),  # 8 · 28/6 @ Guardians       L 5-6
                                  (5.1, 5, 4, 2, 1, 3.60, 1, 5),  # 9 · 20/6 vs Red Sox        L 5-1
                              ],
                              "whip": 1.11, "fip": 3.73, "ip": 128.0, "g": 23,
                              "qs": 12, "k": 119, "baa": .230,
                              "estado": "", "ultimo_juego": "15/8/26"},
            },
            "bullpen": {
                "visitante": [
                    ("Assad", 3.59, "80.1", 69, 21, 53),
                    ("Boyd", 4.02, "85.0", 79, 26, 68),
                    ("Civale", 4.94, "89.1", 113, 25, 72),
                    ("Holmes, C", 2.56, "63.1", 47, 21, 49),
                    ("Imanaga", 3.77, "143.1", 124, 32, 140),
                    ("Peterson, D", 5.29, "112.1", 125, 47, 95),
                    ("Rea", 4.58, "123.2", 125, 43, 91),
                    ("Rolison", 2.54, "49.2", 39, 22, 47),
                    ("Thielbar", 5.54, "37.1", 36, 14, 46),
                    ("Thornton", 2.58, "38.1", 27, 15, 21),
                    ("Webb, J", 2.29, "55.0", 46, 19, 63),
                    ("Zeferjahn", 4.11, "57.0", 38, 35, 82),
                ],
                "local": [
                    ("Bazardo", 3.05, "56.0", 55, 16, 55),
                    ("Davila", 4.01, "24.2", 18, 11, 11),
                    ("Domínguez", 4.60, "43.0", 36, 27, 51),
                    ("Ferrer", 3.71, "51.0", 55, 14, 41),
                    ("Gilbert, L", 3.28, "145.1", 111, 33, 152),
                    ("Hancock", 3.30, "128.0", 110, 32, 119),
                    ("Kirby", 3.89, "136.2", 148, 31, 114),
                    ("Muñoz, A", 4.37, "45.1", 38, 18, 72),
                    ("Rucker", 4.91, "25.2", 25, 9, 30),
                    ("Simpson", 4.05, "6.2", 8, 2, 9),
                    ("Speier", 2.78, "32.1", 26, 13, 29),
                    ("Woo", 4.10, "138.1", 121, 29, 137),
                ],
            },

            # ================================================================
            # DATOS PROYECTADOS POR PARTIDO (modelo externo)
            # Generado por construir_ejecutor.py desde proy_A4.txt.
            # Ver el bloque [3c-bis] de mlb2.py. Conviven con las claves crudas
            # de arriba, no las sustituyen. Todo es POR PARTIDO.
            # La MANO del bateador no viene en la proyeccion: se sigue leyendo
            # de 'alineacion_*', que es lo unico que la alimenta.
            # ================================================================
            "alineacion_proj_visitante": [   # Chicago Cubs
                # ord  pa    ab    h     1B    2B    3B    HR    RBI   R     BB    K     SB    CS    AVG   OBP   SLG
                (1,  4.78,  4.34,  1.04,  0.61,  0.19,  0.04,  0.20,  0.51,  0.64,  0.36,  1.20,  0.26,  0.07, .240, .310, .446),   # Pete Crow-Armstrong
                (2,  4.67,  4.24,  1.00,  0.62,  0.20,  0.01,  0.17,  0.50,  0.52,  0.39,  1.22,  0.04,  0.01, .236, .306, .407),   # Seiya Suzuki
                (3,  4.56,  4.01,  0.96,  0.58,  0.18,  0.02,  0.17,  0.52,  0.51,  0.48,  1.03,  0.02,  0.01, .238, .330, .426),   # Michael Busch
                (4,  4.45,  4.04,  0.97,  0.66,  0.18,  0.01,  0.13,  0.49,  0.47,  0.36,  0.68,  0.02,  0.01, .240, .312, .383),   # Alex Bregman
                (5,  4.35,  3.77,  0.84,  0.49,  0.18,  0.01,  0.15,  0.47,  0.49,  0.54,  1.09,  0.04,  0.01, .222, .325, .400),   # Ian Happ
                (6,  4.24,  3.95,  1.07,  0.82,  0.19,  0.01,  0.06,  0.41,  0.40,  0.23,  0.40,  0.15,  0.03, .271, .322, .365),   # Nico Hoerner
                (7,  4.13,  3.82,  0.98,  0.68,  0.19,  0.03,  0.08,  0.46,  0.40,  0.28,  0.76,  0.14,  0.04, .256, .313, .384),   # Pedro Ramírez
                (8,  4.02,  3.55,  0.75,  0.47,  0.15,  0.01,  0.12,  0.44,  0.40,  0.42,  1.03,  0.02,  0.01, .210, .303, .357),   # Michael Conforto
                (9,  3.91,  3.57,  0.82,  0.59,  0.13,  0.00,  0.10,  0.40,  0.38,  0.29,  0.75,  0.01,  0.00, .230, .297, .353),   # Carson Kelly
            ],
            "alineacion_proj_local": [   # Seattle Mariners
                # ord  pa    ab    h     1B    2B    3B    HR    RBI   R     BB    K     SB    CS    AVG   OBP   SLG
                (1,  4.51,  4.08,  0.94,  0.72,  0.15,  0.01,  0.06,  0.29,  0.45,  0.30,  0.73,  0.05,  0.02, .230, .303, .313),   # Brendan Donovan
                (2,  4.40,  3.89,  0.96,  0.56,  0.21,  0.01,  0.17,  0.47,  0.54,  0.42,  0.98,  0.15,  0.05, .246, .334, .438),   # Randy Arozarena
                (3,  4.30,  3.98,  0.85,  0.59,  0.14,  0.01,  0.12,  0.43,  0.41,  0.27,  1.06,  0.02,  0.01, .215, .274, .347),   # Dominic Canzone
                (4,  4.20,  3.80,  1.03,  0.62,  0.19,  0.01,  0.21,  0.61,  0.53,  0.36,  0.84,  0.13,  0.04, .272, .341, .492),   # Julio Rodriguez
                (5,  4.09,  3.80,  0.90,  0.66,  0.14,  0.00,  0.09,  0.41,  0.39,  0.24,  0.67,  0.14,  0.04, .236, .291, .348),   # Josh Naylor
                (6,  3.99,  3.47,  0.82,  0.49,  0.18,  0.01,  0.15,  0.45,  0.45,  0.49,  0.85,  0.04,  0.01, .236, .335, .419),   # Taylor Ward
                (7,  3.88,  3.42,  0.75,  0.38,  0.13,  0.00,  0.24,  0.56,  0.47,  0.43,  1.04,  0.03,  0.01, .220, .313, .470),   # Cal Raleigh
                (8,  3.76,  3.45,  0.79,  0.59,  0.12,  0.02,  0.06,  0.32,  0.32,  0.24,  0.70,  0.04,  0.02, .228, .291, .329),   # Cole Young
                (9,  3.64,  3.40,  0.75,  0.47,  0.16,  0.01,  0.11,  0.37,  0.35,  0.22,  0.97,  0.07,  0.02, .221, .273, .370),   # Brock Rodden
            ],
            "bullpen_proj": {
                "visitante": [   # Chicago Cubs
                    #  nombre        rol     W     L     SV    HLD   IP    Outs   BF     H     HR    BB    K     R     ER    ERA
                    ("Matthew Boyd", "SP",  0.39,  0.29,  0.00,  0.00,  5.83,  17.49,  24.49,  5.21,  0.80,  1.78,  5.10,  2.54,  2.34,  3.61),
                    ("Colin Rea",    "LR",  0.02,  0.03,  0.00,  0.21,  0.52,   1.56,   2.18,  0.49,  0.08,  0.15,  0.45,  0.21,  0.20,  3.38),
                    ("Caleb Thielbar", "MR",  0.01,  0.01,  0.00,  0.08,  0.26,   0.77,   1.08,  0.21,  0.04,  0.10,  0.28,  0.11,  0.10,  3.40),
                    ("Aaron Civale", "MR",  0.00,  0.01,  0.00,  0.08,  0.26,   0.77,   1.06,  0.23,  0.04,  0.07,  0.24,  0.12,  0.11,  3.73),
                    ("David Peterson", "MR",  0.01,  0.01,  0.00,  0.08,  0.24,   0.73,   1.02,  0.22,  0.02,  0.08,  0.24,  0.10,  0.09,  3.26),
                    ("Ryan Zeferjahn", "MR",  0.01,  0.01,  0.00,  0.09,  0.25,   0.74,   1.08,  0.19,  0.03,  0.16,  0.29,  0.11,  0.10,  3.79),
                    ("Ryan Rolison", "MR",  0.01,  0.01,  0.00,  0.09,  0.25,   0.76,   1.11,  0.25,  0.03,  0.12,  0.21,  0.13,  0.12,  4.24),
                    ("Trent Thornton", "SU",  0.01,  0.03,  0.01,  0.12,  0.33,   0.98,   1.44,  0.33,  0.06,  0.14,  0.26,  0.18,  0.16,  4.53),
                    ("Daniel Palencia", "SU",  0.01,  0.02,  0.00,  0.12,  0.32,   0.97,   1.40,  0.27,  0.04,  0.16,  0.35,  0.14,  0.13,  3.57),
                    ("Jacob Webb",   "CL",  0.03,  0.09,  0.26,  0.00,  0.44,   1.32,   1.91,  0.39,  0.07,  0.21,  0.43,  0.20,  0.18,  3.71),
                ],
                "local": [   # Seattle Mariners
                    #  nombre        rol     W     L     SV    HLD   IP    Outs   BF     H     HR    BB    K     R     ER    ERA
                    ("Emerson Hancock", "SP",  0.30,  0.34,  0.00,  0.00,  5.66,  16.98,  24.28,  5.36,  0.83,  1.99,  4.75,  2.73,  2.51,  4.00),
                    ("Jhonathan Díaz", "LR",  0.03,  0.02,  0.00,  0.17,  0.63,   1.88,   2.63,  0.62,  0.07,  0.16,  0.44,  0.24,  0.22,  3.21),
                    ("Michael Rucker", "MR",  0.01,  0.01,  0.00,  0.07,  0.36,   1.09,   1.55,  0.31,  0.04,  0.15,  0.36,  0.15,  0.14,  3.39),
                    ("Seranthony Domínguez", "MR",  0.02,  0.01,  0.00,  0.06,  0.35,   1.05,   1.50,  0.26,  0.04,  0.19,  0.41,  0.14,  0.13,  3.40),
                    ("Gabe Speier",  "MR",  0.02,  0.01,  0.00,  0.07,  0.37,   1.10,   1.56,  0.32,  0.04,  0.14,  0.39,  0.15,  0.14,  3.32),
                    ("Eduard Bazardo", "MR",  0.02,  0.01,  0.00,  0.07,  0.35,   1.06,   1.51,  0.31,  0.05,  0.13,  0.36,  0.16,  0.14,  3.67),
                    ("Carlos Vargas", "MR",  0.02,  0.01,  0.00,  0.07,  0.34,   1.03,   1.50,  0.33,  0.04,  0.15,  0.29,  0.16,  0.15,  3.82),
                    ("José A. Ferrer", "SU",  0.04,  0.03,  0.00,  0.23,  0.65,   1.95,   2.77,  0.60,  0.05,  0.23,  0.59,  0.25,  0.23,  3.20),
                    ("Andrés Muñoz", "CL",  0.05,  0.06,  0.26,  0.00,  0.44,   1.32,   1.83,  0.31,  0.04,  0.20,  0.58,  0.15,  0.13,  2.73),
                ],
            },
        },
    }
    main_line = {
        'open_over': 1.848,
        'curr_over': 1.9,
        'open_under': 2.087,
        'curr_under': 2.024,
        'public_over': 85.0,
        'public_under': 15.0,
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