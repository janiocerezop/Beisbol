import os
import types
_mpath = os.path.join(os.path.dirname(os.path.abspath(__file__)), "mlb2.py")
mlb = types.ModuleType("mlb2")
mlb.__file__ = _mpath
with open(_mpath, "r", encoding="utf-8") as _mf:
    exec(compile(_mf.read(), _mpath, "exec"), mlb.__dict__)


def cargar_datos_partido():
    fecha_partido = "22/08/2026"
    equipo_visitante = "New York Yankees"
    equipo_local = "Baltimore Orioles"
    stats_partido = {
        # CF: 5+3+4+1+1 = 14   CC: 3+1+3+4+3 = 14
        "cf_cc_visitante": (14, 14),
        # CF: 3+1+6+10+4 = 24   CC: 5+3+7+2+3 = 20
        "cf_cc_local": (24, 20),
        "racha_visitante": ["G", "G", "G", "P", "P"],
        "racha_local": ["P", "P", "P", "G", "G"],
        "resultados_visitante": [(5, 3), (3, 1), (4, 3), (1, 4), (1, 3)],
        "resultados_local":     [(3, 5), (1, 3), (6, 7), (10, 2), (4, 3)],
        "visitante_open": 1.862,
        "visitante_current": 1.96,
        "visitante_all_cash": 44.0,
        "visitante_all_public": 56.0,
        "visitante_ratio": 0.78,
        "local_open": 2.069,
        "local_current": 1.96,
        "local_all_cash": 56.0,
        "local_all_public": 44.0,
        "local_ratio": 1.29,
        "visitante_spread_current": 2.533,
        "visitante_spread_public":  45.0,
        "visitante_spread_cash":    44.0,
        "local_spread_current":     1.598,
        "local_spread_public":      55.0,
        "local_spread_cash":        56.0,
        "proyeccion": {
            "visitante": {"r": 4.83, "k_of": 9.78, "bb_of": 3.97,
                          "ip_staff": 8.70, "h_ac": 8.52, "bb_ac": 3.97,
                          "r_ac": 4.75, "er_ac": 4.37},
            "local":     {"r": 4.53, "k_of": 9.19, "bb_of": 2.97,
                          "ip_staff": 9.14, "h_ac": 8.31, "bb_ac": 2.97,
                          "r_ac": 4.46, "er_ac": 4.10},
        },
        "fundamentales": {
            "lanzadores": {
                "visitante": {"nombre": "Cole", "mano": "R", "efe": 3.2,
                              "limite_pitches": 0,
                              "ultimas9": [
                                  (6.0, 1, 5, 2, 0, 3.22, 1, 3),   # 1 · 14/8 @ Blue Jays     L 1-3
                                  (7.0, 2, 6, 0, 0, 3.35, 5, 4),   # 2 ·  8/8 vs Braves       W 4-5
                                  (5.2, 1, 4, 3, 0, 3.42, 2, 1),   # 3 ·  2/8 @ Cubs          W 2-1
                                  (6.0, 0, 4, 2, 0, 3.57, 3, 2),   # 4 · 28/7 vs White Sox    W 3-2
                                  (7.0, 3, 4, 0, 2, 3.92, 3, 5),   # 5 · 22/7 vs Pirates      L 5-3
                                  (6.0, 2, 4, 1, 1, 3.93, 1, 2),   # 6 · 17/7 vs Dodgers      L 2-1
                                  (6.1, 3, 7, 1, 0, 4.04, 0, 3),   # 7 ·  8/7 @ Rays          L 0-3
                                  (5.0, 2, 5, 0, 1, 4.01, 5, 2),   # 8 ·  3/7 vs Twins        W 2-5
                                  (5.1, 4, 7, 1, 2, 4.06, 1, 4),   # 9 · 27/6 @ Red Sox       L 1-4
                              ],
                              "whip": 1.080, "fip": 3.34, "ip": 86.2, "g": 15,
                              "qs": 9, "k": 92, "baa": .230,
                              "estado": "", "ultimo_juego": "14/8/26"},
                "local":     {"nombre": "Bradish", "mano": "R", "efe": 3.65,
                              "limite_pitches": 0,
                              "ultimas9": [
                                  (6.0, 2, 7, 4, 0, 3.65, 4, 3),   # 1 · 15/8 @ Rays          W 4-3
                                  (6.0, 1, 5, 0, 0, 3.69, 1, 5),   # 2 ·  8/8 @ Rangers       L 1-5
                                  (3.0, 2, 2, 2, 1, 3.79, 0, 8),   # 3 ·  2/8 vs Phillies     L 8-0
                                  (4.2, 5, 10, 1, 0, 3.74, 8, 5),  # 4 · 27/7 @ Tigers        W 8-5
                                  (6.0, 1, 4, 1, 0, 3.49, 5, 1),   # 5 · 22/7 @ Red Sox       W 5-1
                                  (6.2, 1, 2, 2, 0, 3.61, 6, 1),   # 6 · 11/7 vs Royals       W 1-6
                                  (7.2, 3, 5, 1, 1, 3.76, 2, 3),   # 7 ·  5/7 @ Reds          L 2-3
                                  (4.0, 3, 1, 5, 0, 3.77, 4, 6),   # 8 · 28/6 vs Nationals    L 6-4
                                  (8.0, 0, 6, 1, 0, 3.64, 6, 1),   # 9 · 22/6 @ Angels        W 6-1
                              ],
                              "whip": 1.353, "fip": 0.00, "ip": 133.0, "g": 0,
                              "qs": 0, "k": 124, "baa": .000,
                              "estado": "", "ultimo_juego": "15/8/26"},
            },
            "bullpen": {
                "visitante": [
                    ("Bednar", 2.44, "55.1", 38, 18, 63),
                    ("Blackburn, P", 1.83, "69.0", 46, 26, 56),
                    ("Cole", 3.22, "86.2", 75, 19, 92),
                    ("Cruz, F", 2.79, "51.2", 37, 31, 63),
                    ("De los Santos", 0.64, "14.0", 11, 5, 11),
                    ("Hanner", 9.00, "1.0", 1, 0, 2),
                    ("Headrick", 1.57, "63.0", 53, 20, 78),
                    ("Hill, T", 4.53, "47.2", 45, 11, 21),
                    ("Rodón", 3.22, "50.1", 34, 28, 56),
                    ("Schlittler", 2.19, "152.0", 109, 34, 189),
                    ("Weathers", 3.56, "134.0", 122, 38, 140),
                    ("Yarbrough", 3.57, "45.1", 38, 19, 32),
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
            # Generado por construir_ejecutor.py desde proy_J3.txt.
            # Ver el bloque [3c-bis] de mlb2.py. Conviven con las claves crudas
            # de arriba, no las sustituyen. Todo es POR PARTIDO.
            # La MANO del bateador no viene en la proyeccion: se sigue leyendo
            # de 'alineacion_*', que es lo unico que la alimenta.
            # ================================================================
            "alineacion_proj_visitante": [   # New York Yankees
                # ord  pa    ab    h     1B    2B    3B    HR    RBI   R     BB    K     SB    CS    AVG   OBP   SLG
                (1,  4.84,  4.09,  0.96,  0.55,  0.16,  0.02,  0.22,  0.56,  0.71,  0.71,  1.03,  0.08,  0.03, .234, .353, .447),   # Trent Grisham
                (2,  4.73,  4.05,  1.02,  0.55,  0.17,  0.02,  0.29,  0.68,  0.69,  0.63,  1.05,  0.04,  0.01, .252, .359, .515),   # Ben Rice
                (3,  4.62,  4.25,  1.06,  0.75,  0.16,  0.02,  0.14,  0.51,  0.50,  0.30,  1.23,  0.05,  0.02, .249, .309, .392),   # Heliot Ramos
                (4,  4.51,  4.21,  1.18,  0.73,  0.19,  0.03,  0.22,  0.68,  0.57,  0.29,  0.73,  0.09,  0.04, .279, .328, .497),   # Luis García Jr.
                (5,  4.40,  3.84,  0.91,  0.56,  0.13,  0.02,  0.21,  0.58,  0.55,  0.53,  1.20,  0.27,  0.08, .237, .334, .443),   # Jazz Chisholm Jr.
                (6,  4.29,  3.85,  0.87,  0.61,  0.17,  0.01,  0.07,  0.41,  0.42,  0.39,  1.15,  0.12,  0.04, .225, .305, .333),   # George Lombard Jr.
                (7,  4.18,  3.77,  0.88,  0.51,  0.16,  0.01,  0.20,  0.57,  0.49,  0.38,  1.48,  0.12,  0.04, .233, .310, .439),   # Spencer Jones
                (8,  4.07,  3.60,  0.80,  0.48,  0.14,  0.01,  0.18,  0.50,  0.47,  0.44,  0.99,  0.04,  0.01, .223, .314, .414),   # Austin Wells
                (9,  3.96,  3.57,  0.82,  0.60,  0.14,  0.00,  0.08,  0.34,  0.43,  0.32,  0.97,  0.31,  0.09, .231, .307, .337),   # José Caballero
            ],
            "alineacion_proj_local": [   # Baltimore Orioles
                # ord  pa    ab    h     1B    2B    3B    HR    RBI   R     BB    K     SB    CS    AVG   OBP   SLG
                (1,  4.55,  4.05,  0.98,  0.64,  0.17,  0.02,  0.15,  0.40,  0.60,  0.46,  1.04,  0.13,  0.05, .243, .324, .406),   # Jackson Holliday
                (2,  4.44,  4.01,  1.03,  0.59,  0.18,  0.00,  0.26,  0.61,  0.63,  0.35,  1.01,  0.02,  0.01, .256, .327, .497),   # Pete Alonso
                (3,  4.33,  3.89,  1.04,  0.58,  0.19,  0.03,  0.23,  0.59,  0.60,  0.40,  0.93,  0.11,  0.03, .267, .341, .511),   # Gunnar Henderson
                (4,  4.23,  3.88,  0.99,  0.55,  0.16,  0.01,  0.27,  0.69,  0.56,  0.31,  1.06,  0.01,  0.00, .256, .317, .512),   # Samuel Basallo
                (5,  4.13,  3.95,  0.97,  0.57,  0.18,  0.01,  0.21,  0.56,  0.47,  0.14,  1.12,  0.02,  0.01, .247, .280, .458),   # Christian Encarnacion-Strand
                (6,  4.02,  3.58,  0.86,  0.56,  0.16,  0.01,  0.14,  0.41,  0.45,  0.42,  0.97,  0.11,  0.04, .241, .324, .408),   # Dylan Beavers
                (7,  3.92,  3.62,  0.89,  0.57,  0.14,  0.05,  0.12,  0.42,  0.42,  0.28,  0.86,  0.12,  0.04, .244, .301, .410),   # Leody Taveras
                (8,  3.80,  3.41,  0.78,  0.47,  0.13,  0.01,  0.18,  0.48,  0.44,  0.35,  1.18,  0.09,  0.03, .229, .307, .427),   # Colton Cowser
                (9,  3.67,  3.38,  0.74,  0.48,  0.15,  0.00,  0.11,  0.38,  0.37,  0.25,  1.02,  0.02,  0.01, .218, .280, .360),   # Carlos Narváez
            ],
            "bullpen_proj": {
                "visitante": [   # New York Yankees
                    #  nombre        rol     W     L     SV    HLD   IP    Outs   BF     H     HR    BB    K     R     ER    ERA
                    ("Gerrit Cole",  "SP",  0.38,  0.30,  0.00,  0.00,  5.63,  16.88,  23.95,  5.46,  1.19,  1.72,  6.05,  3.02,  2.78,  4.45),
                    ("Ryan Yarbrough", "LR",  0.02,  0.03,  0.00,  0.24,  0.63,   1.90,   2.66,  0.58,  0.09,  0.20,  0.56,  0.26,  0.23,  3.33),
                    ("Paul Blackburn", "MR",  0.01,  0.01,  0.00,  0.11,  0.34,   1.01,   1.45,  0.33,  0.06,  0.12,  0.33,  0.18,  0.16,  4.32),
                    ("Tim Hill",     "MR",  0.01,  0.01,  0.00,  0.10,  0.32,   0.97,   1.42,  0.35,  0.04,  0.11,  0.21,  0.16,  0.15,  4.17),
                    ("Yerry De Los Santos", "MR",  0.01,  0.01,  0.00,  0.11,  0.34,   1.02,   1.51,  0.35,  0.06,  0.16,  0.30,  0.19,  0.18,  4.63),
                    ("Bradley Hanner", "MR",  0.01,  0.02,  0.00,  0.11,  0.34,   1.02,   1.52,  0.32,  0.07,  0.18,  0.35,  0.20,  0.18,  4.88),
                    ("Fernando Cruz", "SU",  0.02,  0.03,  0.01,  0.12,  0.31,   0.94,   1.38,  0.26,  0.05,  0.18,  0.43,  0.15,  0.14,  4.04),
                    ("Brent Headrick", "SU",  0.02,  0.02,  0.00,  0.13,  0.33,   0.98,   1.36,  0.27,  0.05,  0.11,  0.40,  0.13,  0.12,  3.30),
                    ("David Bednar", "CL",  0.04,  0.07,  0.27,  0.01,  0.44,   1.32,   1.84,  0.36,  0.06,  0.18,  0.56,  0.17,  0.15,  3.14),
                ],
                "local": [   # Baltimore Orioles
                    #  nombre        rol     W     L     SV    HLD   IP    Outs   BF     H     HR    BB    K     R     ER    ERA
                    ("Kyle Bradish", "SP",  0.31,  0.32,  0.00,  0.00,  5.44,  16.32,  23.66,  5.14,  0.99,  2.32,  5.92,  2.91,  2.68,  4.43),
                    ("Albert Suárez", "LR",  0.03,  0.03,  0.00,  0.21,  0.75,   2.24,   3.16,  0.71,  0.14,  0.26,  0.69,  0.37,  0.34,  4.05),
                    ("Grant Wolfram", "MR",  0.02,  0.01,  0.00,  0.09,  0.47,   1.41,   1.98,  0.40,  0.05,  0.18,  0.51,  0.19,  0.18,  3.38),
                    ("Cam Sanders",  "MR",  0.01,  0.01,  0.00,  0.09,  0.48,   1.44,   2.18,  0.42,  0.09,  0.33,  0.57,  0.29,  0.27,  4.99),
                    ("Josh Walker",  "MR",  0.02,  0.01,  0.00,  0.09,  0.46,   1.37,   1.90,  0.39,  0.06,  0.17,  0.49,  0.19,  0.17,  3.37),
                    ("Alex Hoppe",   "MR",  0.02,  0.01,  0.00,  0.09,  0.47,   1.40,   2.07,  0.43,  0.07,  0.26,  0.46,  0.25,  0.23,  4.38),
                    ("Rico Garcia",  "SU",  0.04,  0.04,  0.00,  0.23,  0.64,   1.93,   2.78,  0.57,  0.12,  0.29,  0.72,  0.33,  0.31,  4.29),
                    ("Andrew Kittredge", "CC",  0.02,  0.05,  0.12,  0.00,  0.21,   0.64,   0.93,  0.22,  0.04,  0.08,  0.23,  0.12,  0.11,  4.78),
                    ("Yennier Cano", "CC",  0.02,  0.04,  0.13,  0.00,  0.22,   0.66,   0.96,  0.21,  0.03,  0.10,  0.23,  0.11,  0.10,  4.15),
                ],
            },
        },
    }
    main_line = {
        'open_over': 1.72,
        'curr_over': 1.97,
        'open_under': 2.09,
        'curr_under': 1.81,
        'public_over': 57.0,
        'public_under': 43.0,
        'cash_over_visitante': 49.0,
        'cash_under_visitante': 51.0,
        'linea': 7.5,
    }

    return equipo_visitante, equipo_local, stats_partido, main_line


def main():
    equipo_visitante, equipo_local, mercado, totales = cargar_datos_partido()
    r = mlb.evaluar(mercado, totales, equipo_visitante, equipo_local)
    mlb.render(equipo_visitante, equipo_local, mercado, totales, r)


if __name__ == "__main__":
    main()
