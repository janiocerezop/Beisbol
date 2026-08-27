import os
import types
_mpath = os.path.join(os.path.dirname(os.path.abspath(__file__)), "mlb2.py")
mlb = types.ModuleType("mlb2")
mlb.__file__ = _mpath
with open(_mpath, "r", encoding="utf-8") as _mf:
    exec(compile(_mf.read(), _mpath, "exec"), mlb.__dict__)


def cargar_datos_partido():
    fecha_partido = "22/08/2026"
    equipo_visitante = "St. Louis Cardinals"
    equipo_local = "Cincinnati Reds"
    stats_partido = {
        # CF: 4+3+5+2+11 = 25   CC: 5+0+6+1+4 = 16
        "cf_cc_visitante": (25, 16),
        # CF: 5+0+6+1+1 = 13   CC: 4+3+5+2+7 = 21
        "cf_cc_local": (13, 21),
        "racha_visitante": ["P", "G", "P", "G", "G"],
        "racha_local": ["G", "P", "G", "P", "P"],
        "resultados_visitante": [(4, 5), (3, 0), (5, 6), (2, 1), (11, 4)],
        "resultados_local":     [(5, 4), (0, 3), (6, 5), (1, 2), (1, 7)],
        "visitante_open": 1.96,
        "visitante_current": 1.95,
        "visitante_all_cash": 46.0,
        "visitante_all_public": 51.0,
        "visitante_ratio": 0.84,
        "local_open": 1.96,
        "local_current": 1.97,
        "local_all_cash": 54.0,
        "local_all_public": 49.0,
        "local_ratio": 1.19,
        "visitante_spread_current": 2.416,
        "visitante_spread_public":  41.0,
        "visitante_spread_cash":    45.0,
        "local_spread_current":     1.649,
        "local_spread_public":      59.0,
        "local_spread_cash":        55.0,
        "proyeccion": {
            "visitante": {"r": 5.08, "k_of": 8.28, "bb_of": 3.26,
                          "ip_staff": 8.71, "h_ac": 9.10, "bb_ac": 2.97,
                          "r_ac": 4.51, "er_ac": 4.15},
            "local":     {"r": 4.59, "k_of": 7.61, "bb_of": 2.97,
                          "ip_staff": 9.14, "h_ac": 9.65, "bb_ac": 3.26,
                          "r_ac": 5.00, "er_ac": 4.60},
        },
        "fundamentales": {
            "lanzadores": {
                "visitante": {"nombre": "McGreevy", "mano": "L", "efe": 3.5,
                              "limite_pitches": 0,
                              "ultimas9": [
                                  (6.0, 0, 5, 2, 1, 3.48, 8, 4),   # 1 · 15/8 @ Cubs          W 8-4
                                  (5.2, 3, 8, 2, 1, 3.64, 4, 7),   # 2 ·  9/8 vs Rockies      W 4-7
                                  (4.1, 2, 4, 1, 1, 3.59, 13, 7),  # 3 ·  3/8 @ Yankees      W 13-7
                                  (1.2, 7, 8, 2, 0, 3.57, 2, 10),  # 4 · 28/7 vs Cubs         L 10-2
                                  (6.1, 4, 7, 3, 1, 3.07, 6, 10),  # 5 · 23/7 vs Diamondbacks L 10-6
                                  (6.1, 1, 6, 1, 1, 2.92, 5, 4),   # 6 · 17/7 @ Diamondbacks  W 5-4
                                  (6.1, 1, 5, 1, 0, 3.01, 1, 5),   # 7 ·  8/7 vs Brewers      W 1-5
                                  (6.0, 2, 3, 1, 1, 3.12, 1, 5),   # 8 ·  1/7 @ Braves        L 1-5
                                  (6.0, 0, 5, 1, 0, 3.12, 0, 4),   # 9 · 26/6 vs Marlins      L 4-0
                              ],
                              "whip": 1.220, "fip": 4.29, "ip": 132.0, "g": 24,
                              "qs": 14, "k": 91, "baa": .250,
                              "estado": "", "ultimo_juego": "15/8/26"},
                "local":     {"nombre": "Singer", "mano": "R", "efe": 4.7,
                              "limite_pitches": 0,
                              "ultimas9": [
                                  (6.0, 3, 8, 2, 2, 4.66, 4, 8),   # 1 · 15/8 vs Marlins      L 8-4
                                  (6.0, 3, 8, 1, 1, 4.66, 1, 7),   # 2 ·  9/8 @ Nationals     L 1-7
                                  (6.0, 3, 5, 3, 0, 4.67, 4, 5),   # 3 ·  4/8 vs Athletics    W 4-5
                                  (4.1, 0, 6, 4, 0, 4.35, 1, 6),   # 4 · 29/7 vs Guardians    L 6-1
                                  (6.2, 3, 6, 1, 0, 4.53, 5, 3),   # 5 · 22/7 @ Mariners      W 5-3
                                  (7.0, 2, 4, 0, 1, 4.56, 7, 2),   # 6 · 17/7 @ Rockies       W 7-2
                                  (7.1, 1, 4, 1, 0, 4.72, 0, 1),   # 7 ·  9/7 vs Phillies     L 1-0
                                  (5.0, 2, 3, 5, 1, 5.03, 0, 3),   # 8 ·  3/7 vs Orioles      L 3-0
                                  (4.1, 5, 9, 0, 2, 5.12, 4, 9),   # 9 · 28/6 @ Pirates       L 4-9
                              ],
                              "whip": 1.440, "fip": 5.17, "ip": 125.2, "g": 24,
                              "qs": 10, "k": 104, "baa": .280,
                              "estado": "", "ultimo_juego": "15/8/26"},
            },
            "bullpen": {
                "visitante": [
                    ("Bruihl", 3.50, "61.2", 62, 24, 42),
                    ("Dobbins", 3.42, "50.0", 44, 21, 49),
                    ("Ferguson, C", 4.08, "28.2", 30, 17, 26),
                    ("Gastelum, L", 5.49, "19.2", 17, 6, 22),
                    ("Graceffo", 3.16, "62.2", 40, 29, 38),
                    ("Leahy", 3.24, "122.1", 125, 35, 111),
                    ("Liberatore", 5.04, "125.0", 136, 44, 125),
                    ("O'Brien", 2.96, "51.2", 35, 20, 53),
                    ("Pallante", 3.57, "136.0", 128, 41, 97),
                    ("Soriano, G", 3.58, "55.1", 44, 23, 55),
                    ("Stanek", 4.38, "49.1", 44, 27, 50),
                    ("Strzelecki", 3.86, "11.2", 9, 4, 6),
                ],
                "local": [
                    ("Abbott, A", 4.07, "139.1", 129, 66, 108),
                    ("Antone", 3.60, "40.0", 32, 12, 38),
                    ("Burke, B", 2.76, "62.0", 45, 34, 62),
                    ("Burns, Ch", 2.51, "136.0", 103, 48, 159),
                    ("Garcia, J", 3.04, "26.2", 15, 11, 28),
                    ("Johnson", 4.46, "36.1", 33, 13, 33),
                    ("Lodolo", 4.52, "71.2", 73, 29, 57),
                    ("Lowder", 5.17, "101.0", 108, 42, 82),
                    ("Maxwell", 8.53, "12.2", 17, 10, 11),
                    ("Mey", 3.44, "18.1", 12, 12, 30),
                    ("Moll", 4.47, "50.1", 47, 29, 51),
                    ("Pagán", 4.30, "29.1", 23, 9, 31),
                ],
            },

            # ================================================================
            # DATOS PROYECTADOS POR PARTIDO (modelo externo)
            # Generado por construir_ejecutor.py desde proy_D3.txt.
            # Ver el bloque [3c-bis] de mlb2.py. Conviven con las claves crudas
            # de arriba, no las sustituyen. Todo es POR PARTIDO.
            # La MANO del bateador no viene en la proyeccion: se sigue leyendo
            # de 'alineacion_*', que es lo unico que la alimenta.
            # ================================================================
            "alineacion_proj_visitante": [   # St. Louis Cardinals
                # ord  pa    ab    h     1B    2B    3B    HR    RBI   R     BB    K     SB    CS    AVG   OBP   SLG
                (1,  4.91,  4.23,  1.15,  0.76,  0.21,  0.01,  0.17,  0.51,  0.73,  0.58,  0.80,  0.12,  0.03, .272, .373, .448),   # JJ Wetherholt
                (2,  4.81,  4.21,  1.14,  0.79,  0.20,  0.01,  0.15,  0.53,  0.64,  0.43,  0.93,  0.06,  0.02, .272, .362, .427),   # Iván Herrera
                (3,  4.70,  4.24,  1.23,  0.77,  0.23,  0.01,  0.21,  0.71,  0.62,  0.42,  0.71,  0.03,  0.01, .290, .359, .501),   # Alec Burleson
                (4,  4.59,  4.24,  1.16,  0.75,  0.23,  0.00,  0.18,  0.68,  0.56,  0.30,  1.19,  0.12,  0.04, .273, .328, .453),   # Jordan Walker
                (5,  4.48,  4.17,  1.00,  0.61,  0.18,  0.01,  0.21,  0.65,  0.55,  0.23,  1.35,  0.17,  0.05, .240, .293, .437),   # Joshua Báez
                (6,  4.37,  4.03,  1.05,  0.74,  0.17,  0.02,  0.12,  0.51,  0.50,  0.29,  0.72,  0.12,  0.04, .261, .319, .406),   # Nathan Church
                (7,  4.25,  3.74,  1.02,  0.74,  0.17,  0.03,  0.07,  0.41,  0.49,  0.48,  0.79,  0.11,  0.04, .273, .361, .393),   # Bryan Torres
                (8,  4.15,  3.93,  1.05,  0.73,  0.19,  0.02,  0.12,  0.53,  0.47,  0.18,  0.64,  0.02,  0.01, .268, .307, .415),   # Blaze Jordan
                (9,  4.03,  3.64,  0.86,  0.54,  0.16,  0.01,  0.15,  0.50,  0.49,  0.33,  1.16,  0.01,  0.00, .237, .311, .410),   # Jimmy Crooks
            ],
            "alineacion_proj_local": [   # Cincinnati Reds
                # ord  pa    ab    h     1B    2B    3B    HR    RBI   R     BB    K     SB    CS    AVG   OBP   SLG
                (1,  4.63,  4.12,  1.20,  0.73,  0.22,  0.06,  0.18,  0.52,  0.73,  0.49,  0.90,  0.28,  0.08, .290, .368, .506),   # Elly De La Cruz
                (2,  4.52,  4.19,  1.20,  0.78,  0.24,  0.00,  0.18,  0.64,  0.59,  0.30,  0.76,  0.10,  0.03, .287, .339, .477),   # Sal Stewart
                (3,  4.41,  3.86,  0.97,  0.56,  0.21,  0.02,  0.19,  0.60,  0.52,  0.53,  0.76,  0.06,  0.02, .252, .344, .460),   # JJ Bleday
                (4,  4.31,  3.96,  1.01,  0.69,  0.19,  0.00,  0.13,  0.53,  0.44,  0.31,  0.97,  0.01,  0.01, .255, .315, .399),   # Tyler Stephenson
                (5,  4.21,  3.86,  0.95,  0.64,  0.19,  0.00,  0.12,  0.47,  0.46,  0.31,  0.94,  0.13,  0.04, .247, .310, .391),   # Matt McLain
                (6,  4.10,  3.69,  0.84,  0.48,  0.17,  0.01,  0.17,  0.50,  0.47,  0.40,  1.08,  0.03,  0.01, .227, .305, .419),   # Michael Toglia
                (7,  4.00,  3.72,  1.00,  0.76,  0.16,  0.00,  0.09,  0.40,  0.44,  0.24,  0.84,  0.12,  0.04, .270, .320, .382),   # Dane Myers
                (8,  3.88,  3.63,  1.00,  0.63,  0.17,  0.04,  0.17,  0.54,  0.49,  0.23,  0.61,  0.04,  0.02, .275, .321, .478),   # Héctor Rodríguez
                (9,  3.76,  3.53,  0.92,  0.70,  0.14,  0.01,  0.07,  0.37,  0.43,  0.19,  0.62,  0.07,  0.02, .260, .304, .366),   # Ke'Bryan Hayes
            ],
            "bullpen_proj": {
                "visitante": [   # St. Louis Cardinals
                    #  nombre        rol     W     L     SV    HLD   IP    Outs   BF     H     HR    BB    K     R     ER    ERA
                    ("Michael McGreevy", "SP",  0.40,  0.28,  0.00,  0.00,  5.69,  17.06,  24.58,  6.14,  0.88,  1.63,  4.55,  3.00,  2.76,  4.36),
                    ("Peter Strzelecki", "LR",  0.02,  0.03,  0.00,  0.24,  0.60,   1.81,   2.63,  0.61,  0.10,  0.23,  0.52,  0.30,  0.27,  4.08),
                    ("Caleb Ferguson", "MR",  0.01,  0.01,  0.00,  0.11,  0.34,   1.03,   1.54,  0.34,  0.04,  0.19,  0.33,  0.18,  0.16,  4.30),
                    ("Justin Bruihl", "MR",  0.01,  0.01,  0.00,  0.11,  0.35,   1.05,   1.58,  0.38,  0.05,  0.17,  0.27,  0.20,  0.18,  4.76),
                    ("Gordon Graceffo", "MR",  0.01,  0.01,  0.00,  0.11,  0.33,   0.99,   1.44,  0.34,  0.05,  0.13,  0.28,  0.17,  0.16,  4.36),
                    ("Luis Gastelum", "MR",  0.01,  0.01,  0.00,  0.11,  0.34,   1.02,   1.46,  0.32,  0.04,  0.14,  0.36,  0.15,  0.14,  3.65),
                    ("Ryne Stanek",  "SU",  0.02,  0.02,  0.00,  0.12,  0.31,   0.92,   1.34,  0.27,  0.05,  0.17,  0.36,  0.15,  0.14,  4.12),
                    ("George Soriano", "SU",  0.02,  0.03,  0.01,  0.12,  0.32,   0.96,   1.39,  0.30,  0.05,  0.15,  0.34,  0.16,  0.15,  4.16),
                    ("Riley O'Brien", "CL",  0.04,  0.08,  0.26,  0.01,  0.43,   1.28,   1.86,  0.39,  0.05,  0.20,  0.49,  0.18,  0.16,  3.44),
                ],
                "local": [   # Cincinnati Reds
                    #  nombre        rol     W     L     SV    HLD   IP    Outs   BF     H     HR    BB    K     R     ER    ERA
                    ("Brady Singer", "SP",  0.30,  0.34,  0.00,  0.00,  5.51,  16.52,  24.38,  6.14,  0.90,  1.68,  4.67,  3.15,  2.90,  4.74),
                    ("Julian Garcia", "LR",  0.02,  0.02,  0.00,  0.18,  0.73,   2.18,   3.08,  0.65,  0.09,  0.26,  0.79,  0.29,  0.27,  3.33),
                    ("Pierce Johnson", "MR",  0.02,  0.01,  0.00,  0.08,  0.46,   1.39,   2.01,  0.46,  0.07,  0.18,  0.48,  0.23,  0.21,  4.15),
                    ("Sam Moll",     "MR",  0.02,  0.01,  0.00,  0.09,  0.46,   1.39,   2.05,  0.46,  0.05,  0.21,  0.44,  0.23,  0.21,  4.03),
                    ("Brock Burke",  "MR",  0.02,  0.01,  0.00,  0.09,  0.47,   1.41,   2.05,  0.46,  0.06,  0.18,  0.45,  0.23,  0.21,  3.98),
                    ("Zach Maxwell", "MR",  0.02,  0.01,  0.00,  0.08,  0.46,   1.39,   2.11,  0.47,  0.07,  0.27,  0.43,  0.27,  0.25,  4.78),
                    ("Tejay Antone", "SU",  0.02,  0.03,  0.00,  0.11,  0.32,   0.95,   1.40,  0.34,  0.05,  0.12,  0.28,  0.18,  0.16,  4.63),
                    ("Luis Mey",     "SU",  0.02,  0.02,  0.00,  0.11,  0.32,   0.97,   1.47,  0.31,  0.03,  0.19,  0.33,  0.17,  0.16,  4.46),
                    ("Emilio Pagán", "CL",  0.04,  0.07,  0.24,  0.00,  0.41,   1.22,   1.74,  0.39,  0.07,  0.14,  0.41,  0.21,  0.19,  4.29),
                ],
            },
        },
    }
    main_line = {
        'open_over': 1.97,
        'curr_over': 1.97,
        'open_under': 1.84,
        'curr_under': 1.81,
        'public_over': 52.0,
        'public_under': 48.0,
        'cash_over_visitante': 48.0,
        'cash_under_visitante': 52.0,
        'linea': 9,
    }

    return equipo_visitante, equipo_local, stats_partido, main_line


def main():
    equipo_visitante, equipo_local, mercado, totales = cargar_datos_partido()
    r = mlb.evaluar(mercado, totales, equipo_visitante, equipo_local)
    mlb.render(equipo_visitante, equipo_local, mercado, totales, r)


if __name__ == "__main__":
    main()
