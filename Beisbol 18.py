import os
import types
_mpath = os.path.join(os.path.dirname(os.path.abspath(__file__)), "mlb2.py")
mlb = types.ModuleType("mlb2")
mlb.__file__ = _mpath
with open(_mpath, "r", encoding="utf-8") as _mf:
    exec(compile(_mf.read(), _mpath, "exec"), mlb.__dict__)


def cargar_datos_partido():
    fecha_partido = "22/08/2026"
    equipo_visitante = "Toronto Blue Jays"
    equipo_local = "New York Yankees"
    stats_partido = {
        # CF: 1+5+6+10+3 = 25   CC: 3+1+7+5+4 = 20
        "cf_cc_visitante": (25, 20),
        # CF: 3+6+5+3+4 = 21   CC: 1+1+3+1+3 = 9
        "cf_cc_local": (21, 9),
        "racha_visitante": ["P", "G", "P", "G", "P"],
        "racha_local": ["G", "G", "G", "G", "G"],
        "resultados_visitante": [(1, 3), (5, 1), (6, 7), (10, 5), (3, 4)],
        "resultados_local":     [(3, 1), (6, 1), (5, 3), (3, 1), (4, 3)],
        "visitante_all_cash": 46.0,
        "visitante_all_public": 50.0,
        "visitante_ratio": 0.85,
        "local_all_cash": 54.0,
        "local_all_public": 50.0,
        "local_ratio": 1.18,
        "visitante_spread_open": 2.069,
        "visitante_spread_current": 1.95,
        "visitante_spread_public": 45.0,
        "visitante_spread_cash": 46.0,
        "local_spread_open": 1.862,
        "local_spread_current": 1.97,
        "local_spread_public": 55.0,
        "local_spread_cash": 54.0,
        "proyeccion": {
            "visitante": {"r": 4.31, "k_of": 7.41, "bb_of": 3.42,
                          "ip_staff": 8.70, "h_ac": 6.94, "bb_ac": 3.84,
                          "r_ac": 3.88, "er_ac": 3.57},
            "local":     {"r": 3.97, "k_of": 10.91, "bb_of": 3.84,
                          "ip_staff": 9.16, "h_ac": 8.84, "bb_ac": 3.42,
                          "r_ac": 4.23, "er_ac": 3.89},
        },
        "fundamentales": {
            "lanzadores": {
                "visitante": {"nombre": "Cease", "mano": "R", "efe": 2.4,
                              "limite_pitches": 0,
                              "ultimas9": [
                                  (6.1, 2, 2, 3, 0, 2.42, 3, 4),    # 1 · 16/8 vs Yankees        L 4-3
                                  (5.0, 3, 5, 4, 2, 2.40, 5, 3),    # 2 · 11/8 vs Red Sox        W 3-5
                                  (7.0, 0, 2, 1, 0, 2.28, 2, 3),    # 3 · 6/8 @ Cubs             L 2-3
                                  (6.0, 1, 3, 3, 0, 2.41, 1, 3),    # 4 · 31/7 vs Cardinals      W 1-3
                                  (9.0, 0, 1, 3, 0, 2.46, 6, 0),    # 5 · 25/7 @ Red Sox         W 6-0
                                  (6.0, 3, 7, 1, 2, 2.67, 1, 7),    # 6 · 20/7 vs Rays           L 7-1
                              ],
                              "whip": 1.060, "fip": 2.40, "ip": 137.2, "g": 23,
                              "qs": 12, "k": 201, "baa": .180,
                              "estado": "", "ultimo_juego": ""},
                "local":     {"nombre": "Weathers", "mano": "L", "efe": 3.6,
                              "limite_pitches": 0,
                              "ultimas9": [
                                  (7.1, 1, 6, 1, 0, 3.56, 4, 3),    # 1 · 16/8 @ Blue Jays       W 4-3
                                  (5.2, 1, 2, 3, 1, 3.70, 1, 4),    # 2 · 11/8 vs Mariners       W 1-4
                                  (6.0, 0, 4, 1, 0, 3.79, 0, 2),    # 3 · 4/8 vs Cardinals       W 0-2
                                  (7.0, 0, 3, 3, 0, 3.99, 1, 2),    # 4 · 30/7 @ White Sox       L 1-2
                                  (5.2, 1, 6, 1, 0, 4.25, 3, 1),    # 5 · 25/7 @ Phillies        W 3-1
                                  (4.2, 5, 7, 2, 1, 4.40, 5, 8),    # 6 · 20/7 vs Pirates        W 5-8
                                  (5.1, 1, 6, 0, 0, 4.15, 5, 3),    # 7 · 10/7 @ Nationals      W 5-3
                                  (4.0, 4, 6, 2, 0, 4.29, 1, 6),    # 8 · 5/7 vs Twins           L 6-1
                                  (1.2, 2, 7, 1, 0, 4.08, 3, 7),    # 9 · 29/6 @ Tigers          L 7-3
                              ],
                              "whip": 1.190, "fip": 3.70, "ip": 134.0, "g": 24,
                              "qs": 9, "k": 140, "baa": .240,
                              "estado": "", "ultimo_juego": ""},
            },
            "bullpen": {
                # (nombre, EFE, IL, H, BB, K)
                "visitante": [
                    ("Bieber", 4.99, "48.2", 52, 24, 37),
                    ("Cease", 2.42, "137.2", 87, 59, 201),
                    ("Cellucci", 0.0, "0.0", 0, 0, 0),
                    ("Fisher", 3.57, "63.0", 44, 34, 57),
                    ("Fluharty", 3.78, "50.0", 43, 20, 55),
                    ("Little, B", 9.37, "16.1", 22, 17, 23),
                    ("Miles", 3.08, "79.0", 68, 20, 73),
                    ("Rogers, Ty", 1.57, "57.1", 46, 20, 29),
                    ("Sewald", 5.98, "40.2", 35, 9, 45),
                    ("Soriano, J", 3.23, "139.1", 114, 62, 136),
                    ("Varland, L", 1.26, "64.1", 45, 17, 79),
                    ("Woods Rich...", 6.00, "63.0", 73, 34, 35),
                ],
                "local": [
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
            },

            # ================================================================
            # DATOS PROYECTADOS POR PARTIDO (modelo externo)
            # Generado por construir_ejecutor.py desde proy_B4.txt.
            # Ver el bloque [3c-bis] de mlb2.py. Conviven con las claves crudas
            # de arriba, no las sustituyen. Todo es POR PARTIDO.
            # La MANO del bateador no viene en la proyeccion: se sigue leyendo
            # de 'alineacion_*', que es lo unico que la alimenta.
            # ================================================================
            "alineacion_proj_visitante": [   # Toronto Blue Jays
                # ord  pa    ab    h     1B    2B    3B    HR    RBI   R     BB    K     SB    CS    AVG   OBP   SLG
                (1,  4.82,  4.36,  0.95,  0.79,  0.12,  0.01,  0.02,  0.26,  0.48,  0.42,  1.27,  0.13,  0.04, .217, .291, .267),   # Brett Bateman
                (2,  4.70,  4.03,  1.17,  0.76,  0.21,  0.00,  0.20,  0.57,  0.67,  0.65,  0.61,  0.05,  0.02, .290, .391, .489),   # Vladimir Guerrero Jr.
                (3,  4.60,  4.01,  1.06,  0.73,  0.18,  0.00,  0.15,  0.53,  0.54,  0.57,  0.60,  0.01,  0.00, .265, .359, .420),   # Alejandro Kirk
                (4,  4.50,  4.00,  0.99,  0.62,  0.17,  0.01,  0.18,  0.62,  0.55,  0.47,  0.89,  0.09,  0.02, .247, .330, .430),   # George Springer
                (5,  4.39,  3.98,  0.96,  0.56,  0.19,  0.00,  0.21,  0.65,  0.51,  0.38,  1.04,  0.01,  0.01, .240, .312, .444),   # Kazuma Okamoto
                (6,  4.28,  4.09,  1.13,  0.80,  0.23,  0.01,  0.09,  0.48,  0.42,  0.17,  0.43,  0.05,  0.02, .276, .308, .401),   # Ernie Clement
                (7,  4.17,  3.84,  0.93,  0.58,  0.19,  0.01,  0.14,  0.49,  0.44,  0.31,  0.99,  0.12,  0.03, .241, .302, .410),   # Daz Cameron
                (8,  4.06,  3.77,  0.88,  0.57,  0.17,  0.01,  0.13,  0.46,  0.42,  0.27,  1.08,  0.10,  0.03, .233, .287, .386),   # Charles McAdoo
                (9,  3.94,  3.63,  0.83,  0.62,  0.16,  0.01,  0.04,  0.32,  0.36,  0.29,  0.73,  0.13,  0.03, .229, .289, .313),   # Myles Straw
            ],
            "alineacion_proj_local": [   # New York Yankees
                # ord  pa    ab    h     1B    2B    3B    HR    RBI   R     BB    K     SB    CS    AVG   OBP   SLG
                (1,  4.50,  3.78,  0.79,  0.43,  0.16,  0.01,  0.19,  0.45,  0.59,  0.69,  1.18,  0.08,  0.03, .210, .336, .413),   # Trent Grisham
                (2,  4.39,  3.78,  0.84,  0.43,  0.16,  0.02,  0.24,  0.56,  0.56,  0.58,  1.22,  0.03,  0.01, .223, .331, .462),   # Ben Rice
                (3,  4.28,  3.92,  0.85,  0.56,  0.14,  0.01,  0.14,  0.43,  0.41,  0.31,  1.34,  0.04,  0.01, .218, .285, .365),   # Heliot Ramos
                (4,  4.18,  3.90,  0.97,  0.56,  0.19,  0.02,  0.20,  0.58,  0.47,  0.27,  0.85,  0.08,  0.03, .250, .301, .465),   # Luis García Jr.
                (5,  4.08,  3.67,  0.77,  0.41,  0.15,  0.01,  0.19,  0.48,  0.43,  0.38,  1.68,  0.12,  0.04, .209, .288, .410),   # Spencer Jones
                (6,  3.98,  3.55,  0.69,  0.46,  0.16,  0.01,  0.07,  0.30,  0.34,  0.39,  1.30,  0.09,  0.03, .196, .282, .304),   # George Lombard Jr.
                (7,  3.86,  3.36,  0.71,  0.41,  0.12,  0.02,  0.17,  0.44,  0.44,  0.48,  1.23,  0.21,  0.07, .213, .315, .411),   # Jazz Chisholm Jr.
                (8,  3.73,  3.30,  0.66,  0.37,  0.14,  0.01,  0.15,  0.43,  0.38,  0.41,  1.08,  0.03,  0.01, .202, .295, .384),   # Austin Wells
                (9,  3.62,  3.25,  0.65,  0.45,  0.13,  0.00,  0.07,  0.29,  0.34,  0.32,  1.06,  0.26,  0.08, .200, .283, .306),   # José Caballero
            ],
            "bullpen_proj": {
                "visitante": [   # Toronto Blue Jays
                    #  nombre        rol     W     L     SV    HLD   IP    Outs   BF     H     HR    BB    K     R     ER    ERA
                    ("Dylan Cease",  "SP",  0.39,  0.27,  0.00,  0.00,  5.55,  16.66,  23.16,  4.14,  0.86,  2.49,  7.60,  2.35,  2.16,  3.50),
                    ("Simeon Woods Richardson", "LR",  0.02,  0.04,  0.00,  0.27,  0.65,   1.96,   2.79,  0.59,  0.13,  0.27,  0.66,  0.32,  0.30,  4.09),
                    ("Paul Sewald",  "MR",  0.01,  0.01,  0.00,  0.12,  0.35,   1.05,   1.51,  0.32,  0.09,  0.14,  0.39,  0.21,  0.19,  4.85),
                    ("Brendon Little", "MR",  0.01,  0.01,  0.01,  0.11,  0.34,   1.02,   1.44,  0.25,  0.03,  0.19,  0.42,  0.12,  0.11,  2.89),
                    ("Braydon Fisher", "MR",  0.01,  0.01,  0.00,  0.11,  0.34,   1.01,   1.49,  0.30,  0.07,  0.19,  0.38,  0.19,  0.17,  4.59),
                    ("Mason Fluharty", "MR",  0.01,  0.01,  0.00,  0.11,  0.35,   1.05,   1.46,  0.28,  0.05,  0.15,  0.41,  0.14,  0.13,  3.40),
                    ("Tyler Rogers", "SU",  0.01,  0.04,  0.01,  0.12,  0.33,   0.99,   1.48,  0.39,  0.07,  0.11,  0.21,  0.22,  0.20,  5.44),
                    ("Spencer Miles", "SU",  0.01,  0.03,  0.01,  0.13,  0.34,   1.03,   1.46,  0.31,  0.06,  0.13,  0.36,  0.16,  0.15,  3.86),
                    ("Louis Varland", "CL",  0.04,  0.08,  0.25,  0.01,  0.44,   1.32,   1.84,  0.37,  0.07,  0.15,  0.52,  0.17,  0.15,  3.16),
                ],
                "local": [   # New York Yankees
                    #  nombre        rol     W     L     SV    HLD   IP    Outs   BF     H     HR    BB    K     R     ER    ERA
                    ("Ryan Weathers", "SP",  0.30,  0.33,  0.00,  0.00,  5.60,  16.80,  24.10,  5.34,  0.73,  2.23,  4.85,  2.66,  2.45,  3.93),
                    ("Ryan Yarbrough", "LR",  0.03,  0.03,  0.00,  0.17,  0.66,   1.97,   2.84,  0.68,  0.10,  0.24,  0.46,  0.32,  0.30,  4.05),
                    ("Paul Blackburn", "MR",  0.02,  0.01,  0.00,  0.09,  0.45,   1.34,   1.88,  0.44,  0.05,  0.12,  0.34,  0.18,  0.17,  3.42),
                    ("Tim Hill",     "MR",  0.02,  0.01,  0.00,  0.08,  0.43,   1.30,   2.08,  0.60,  0.06,  0.21,  0.19,  0.32,  0.29,  6.07),
                    ("Yerry De los Santos", "MR",  0.02,  0.01,  0.00,  0.08,  0.45,   1.36,   1.94,  0.46,  0.04,  0.15,  0.32,  0.19,  0.18,  3.53),
                    ("Bradley Hanner", "MR",  0.02,  0.01,  0.00,  0.09,  0.45,   1.34,   1.91,  0.41,  0.05,  0.18,  0.36,  0.19,  0.18,  3.60),
                    ("Fernando Cruz", "SU",  0.03,  0.02,  0.00,  0.12,  0.34,   1.01,   1.40,  0.26,  0.04,  0.14,  0.37,  0.12,  0.11,  2.85),
                    ("Brent Headrick", "SU",  0.03,  0.02,  0.00,  0.12,  0.34,   1.01,   1.44,  0.31,  0.05,  0.14,  0.32,  0.16,  0.15,  3.92),
                    ("David Bednar", "CL",  0.05,  0.06,  0.27,  0.00,  0.45,   1.36,   1.86,  0.38,  0.04,  0.13,  0.45,  0.16,  0.15,  2.88),
                ],
            },
        },
    }
    main_line = {
        'open_over': 1.804,
        'curr_over': 1.929,
        'open_under': 2.146,
        'curr_under': 1.992,
        'public_over': 75.0,
        'public_under': 25.0,
        'cash_over_visitante': 48.0,
        'cash_under_visitante': 52.0,
        'linea': 6.5,
    }

    return equipo_visitante, equipo_local, stats_partido, main_line


def main():
    equipo_visitante, equipo_local, mercado, totales = cargar_datos_partido()
    r = mlb.evaluar(mercado, totales, equipo_visitante, equipo_local)
    mlb.render(equipo_visitante, equipo_local, mercado, totales, r)


if __name__ == "__main__":
    main()