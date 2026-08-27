import os
import types
_mpath = os.path.join(os.path.dirname(os.path.abspath(__file__)), "mlb2.py")
mlb = types.ModuleType("mlb2")
mlb.__file__ = _mpath
with open(_mpath, "r", encoding="utf-8") as _mf:
    exec(compile(_mf.read(), _mpath, "exec"), mlb.__dict__)


def cargar_datos_partido():
    fecha_partido = "20/08/2026"
    equipo_visitante = "Atlanta Braves"
    equipo_local = "Chicago White Sox"
    stats_partido = {
        # CF: 4+1+2+5+3 = 15   CC: 6+4+4+3+10 = 27
        "cf_cc_visitante": (15, 27),
        # CF: 3+3+5+7+4 = 22   CC: 0+4+7+5+3 = 19
        "cf_cc_local": (22, 19),
        "racha_visitante": ["P", "P", "P", "G", "P"],
        "racha_local": ["G", "P", "P", "G", "G"],
        "resultados_visitante": [(4, 6), (1, 4), (2, 4), (5, 3), (3, 10)],
        "resultados_local":     [(3, 0), (3, 4), (5, 7), (7, 5), (4, 3)],
        "visitante_open": 1.919,
        "visitante_current": 1.97,
        "visitante_all_cash": 43.0,
        "visitante_all_public": 37.0,
        "visitante_ratio": 0.76,
        "local_open": 2.002,
        "local_current": 1.95,
        "local_all_cash": 57.0,
        "local_all_public": 63.0,
        "local_ratio": 1.32,
        "visitante_spread_current": 1.42,
        "visitante_spread_public":  28.0,
        "visitante_spread_cash":    43.0,
        "local_spread_current":     2.69,
        "local_spread_public":      72.0,
        "local_spread_cash":        57.0,
        "proyeccion": {
            "visitante": {"r": 4.96, "k_of": 7.68, "bb_of": 3.60,
                          "ip_staff": 8.67, "h_ac": 8.45, "bb_ac": 4.13,
                          "r_ac": 4.72, "er_ac": 4.34},
            "local":     {"r": 4.79, "k_of": 8.24, "bb_of": 4.13,
                          "ip_staff": 9.14, "h_ac": 9.49, "bb_ac": 3.60,
                          "r_ac": 4.89, "er_ac": 4.50},
        },
        "fundamentales": {
            "lanzadores": {
                "visitante": {"nombre": "Holmes", "mano": "R", "efe": 3.8,
                              "limite_pitches": 0,
                              "ultimas9": [
                                  (3.2, 6, 6, 3, 1, 3.82, 3, 10),  # 1 · 15/8 vs Diamondbacks L 10-3
                                  (6.0, 0, 3, 2, 0, 3.47, 2, 1),   # 2 ·  9/8 @ Yankees      W 2-1
                                  (6.0, 0, 5, 1, 0, 3.67, 2, 4),   # 3 ·  4/8 vs Marlins      W 2-4
                                  (4.2, 3, 5, 2, 3, 3.88, 4, 5),   # 4 · 30/7 vs Nationals    W 4-5
                                  (5.0, 3, 6, 2, 0, 3.79, 7, 6),   # 5 · 24/7 @ Orioles      W 7-6
                                  (5.0, 3, 7, 2, 0, 3.70, 5, 8),   # 6 · 19/7 vs Rangers      W 5-8
                                  (5.0, 0, 3, 1, 1, 3.61, 3, 0),   # 7 ·  8/7 @ Pirates      W 3-0
                                  (5.0, 1, 5, 1, 1, 3.83, 3, 5),   # 8 ·  3/7 vs Mets         W 3-5
                                  (4.0, 0, 1, 0, 0, 3.96, 0, 5),   # 9 · 27/6 @ Giants       L 0-5
                              ],
                              "whip": 1.350, "fip": 4.95, "ip": 117.2, "g": 24,
                              "qs": 7, "k": 97, "baa": .240,
                              "estado": "", "ultimo_juego": "15/8/26"},
                "local":     {"nombre": "Kay", "mano": "L", "efe": 4.0,
                              "limite_pitches": 0,
                              "ultimas9": [
                                  (5.1, 3, 6, 1, 1, 4.01, 4, 3),   # 1 · 15/8 @ Tigers       W 4-3
                                  (6.0, 2, 6, 1, 1, 3.96, 3, 6),   # 2 ·  8/8 vs Guardians   W 3-6
                                  (6.1, 0, 7, 1, 0, 4.01, 9, 1),   # 3 ·  2/8 @ Rays        W 9-1
                                  (5.1, 3, 5, 1, 0, 4.25, 2, 3),   # 4 · 28/7 vs Yankees     L 3-2
                                  (5.0, 2, 5, 2, 1, 4.21, 4, 2),   # 5 · 22/7 @ Rangers      W 4-2
                                  (4.0, 2, 2, 3, 1, 4.24, 12, 4),  # 6 · 17/7 @ Blue Jays    W 12-4
                                  (5.1, 2, 4, 2, 1, 4.23, 1, 2),   # 7 ·  9/7 vs Red Sox     L 2-1
                                  (4.0, 1, 1, 2, 0, 4.39, 3, 4),   # 8 ·  3/7 @ Guardians   L 3-4
                                  (3.2, 4, 7, 1, 0, 4.50, 4, 5),   # 9 · 28/6 vs Royals      L 5-4
                              ],
                              "whip": 1.340, "fip": 4.83, "ip": 121.1, "g": 25,
                              "qs": 5, "k": 98, "baa": .260,
                              "estado": "", "ultimo_juego": "15/8/26"},
            },
            "bullpen": {
                "visitante": [
                    ("Dodd", 2.27, "39.2", 23, 12, 42),
                    ("Elder", 3.92, "137.2", 124, 46, 113),
                    ("Fuentes", 2.65, "54.1", 45, 15, 70),
                    ("Iglesias, R", 3.15, "45.2", 41, 14, 49),
                    ("Kerr", 0.00, "2.1", 1, 0, 0),
                    ("Lee, D", 2.05, "57.0", 30, 14, 70),
                    ("Mahle", 4.53, "113.1", 108, 40, 108),
                    ("Mederos", 3.68, "22.0", 17, 7, 20),
                    ("Pérez, M", 3.15, "111.1", 88, 45, 83),
                    ("Sale", 2.16, "129.0", 103, 28, 160),
                    ("Smith-Shaw...", 6.23, "8.2", 9, 5, 7),
                    ("Suter", 3.91, "71.1", 72, 20, 59),
                ],
                "local": [
                    ("Brazobán", 3.00, "60.0", 38, 26, 52),
                    ("Burke, S", 3.15, "140.0", 113, 42, 154),
                    ("Castillo, L", 4.99, "115.1", 122, 36, 102),
                    ("Fedde", 4.33, "114.1", 118, 42, 82),
                    ("Hicks, J", 3.32, "38.0", 31, 25, 45),
                    ("Hudson, B", 3.42, "52.2", 51, 17, 51),
                    ("Newcomb, S", 2.44, "70.0", 50, 27, 64),
                    ("Richards, T", 3.24, "58.1", 46, 19, 54),
                    ("Schweitzer", 2.59, "24.1", 22, 10, 13),
                    ("Smith, H", 1.93, "4.2", 1, 6, 7),
                    ("Taylor, G", 2.05, "66.0", 46, 21, 85),
                    ("Urquidy", 5.06, "16.0", 22, 2, 17),
                ],
            },

            # ================================================================
            # DATOS PROYECTADOS POR PARTIDO (modelo externo)
            # Generado por construir_ejecutor.py desde proy_G3.txt.
            # Ver el bloque [3c-bis] de mlb2.py. Conviven con las claves crudas
            # de arriba, no las sustituyen. Todo es POR PARTIDO.
            # La MANO del bateador no viene en la proyeccion: se sigue leyendo
            # de 'alineacion_*', que es lo unico que la alimenta.
            # ================================================================
            "alineacion_proj_visitante": [   # Atlanta Braves
                # ord  pa    ab    h     1B    2B    3B    HR    RBI   R     BB    K     SB    CS    AVG   OBP   SLG
                (1,  4.90,  4.09,  1.15,  0.75,  0.19,  0.01,  0.20,  0.55,  0.78,  0.76,  0.89,  0.25,  0.07, .281, .400, .479),   # Ronald Acuña Jr.
                (2,  4.80,  4.32,  1.12,  0.82,  0.12,  0.01,  0.17,  0.57,  0.59,  0.40,  0.89,  0.03,  0.01, .260, .333, .408),   # Drake Baldwin
                (3,  4.69,  4.15,  1.02,  0.65,  0.17,  0.00,  0.20,  0.62,  0.56,  0.47,  1.16,  0.02,  0.01, .245, .331, .432),   # Matt Olson
                (4,  4.58,  4.24,  1.19,  0.81,  0.24,  0.00,  0.14,  0.62,  0.54,  0.29,  0.48,  0.06,  0.02, .281, .334, .438),   # Ozzie Albies
                (5,  4.47,  3.98,  1.00,  0.65,  0.21,  0.00,  0.14,  0.55,  0.53,  0.45,  0.95,  0.12,  0.04, .251, .332, .410),   # Lane Thomas
                (6,  4.35,  4.15,  1.12,  0.80,  0.17,  0.02,  0.13,  0.54,  0.47,  0.16,  0.83,  0.11,  0.03, .269, .304, .412),   # Michael Harris II
                (7,  4.24,  3.98,  1.10,  0.79,  0.22,  0.01,  0.08,  0.47,  0.45,  0.25,  0.46,  0.05,  0.02, .276, .322, .397),   # Mauricio Dubón
                (8,  4.13,  3.73,  0.97,  0.61,  0.19,  0.01,  0.16,  0.53,  0.51,  0.36,  1.02,  0.04,  0.01, .259, .331, .442),   # Austin Riley
                (9,  4.02,  3.52,  0.79,  0.49,  0.15,  0.00,  0.14,  0.46,  0.48,  0.44,  1.00,  0.01,  0.00, .223, .320, .392),   # Sean Murphy
            ],
            "alineacion_proj_local": [   # Chicago White Sox
                # ord  pa    ab    h     1B    2B    3B    HR    RBI   R     BB    K     SB    CS    AVG   OBP   SLG
                (1,  4.69,  4.06,  1.10,  0.78,  0.19,  0.03,  0.10,  0.41,  0.67,  0.49,  0.75,  0.21,  0.06, .272, .370, .407),   # Sam Antonacci
                (2,  4.58,  3.77,  0.91,  0.47,  0.12,  0.00,  0.30,  0.70,  0.71,  0.78,  1.31,  0.05,  0.02, .241, .376, .519),   # Munetaka Murakami
                (3,  4.47,  3.92,  0.97,  0.56,  0.21,  0.01,  0.19,  0.60,  0.55,  0.49,  0.80,  0.07,  0.02, .248, .339, .451),   # Miguel Vargas
                (4,  4.36,  3.88,  1.01,  0.67,  0.16,  0.02,  0.15,  0.58,  0.52,  0.46,  0.81,  0.02,  0.01, .259, .341, .427),   # Andrew Benintendi
                (5,  4.26,  3.75,  0.94,  0.58,  0.20,  0.04,  0.12,  0.53,  0.50,  0.46,  1.01,  0.06,  0.02, .250, .340, .418),   # Braden Montgomery
                (6,  4.15,  3.69,  0.81,  0.46,  0.13,  0.01,  0.21,  0.60,  0.50,  0.40,  1.21,  0.02,  0.01, .221, .307, .435),   # Colson Montgomery
                (7,  4.04,  3.59,  0.95,  0.70,  0.16,  0.00,  0.08,  0.40,  0.44,  0.40,  0.72,  0.05,  0.02, .265, .347, .380),   # Chase Meidroth
                (8,  3.93,  3.54,  0.90,  0.60,  0.18,  0.03,  0.10,  0.44,  0.44,  0.36,  0.72,  0.06,  0.02, .255, .330, .402),   # Tristan Peters
                (9,  3.82,  3.52,  0.77,  0.50,  0.14,  0.01,  0.13,  0.47,  0.41,  0.26,  0.88,  0.04,  0.01, .220, .281, .375),   # Drew Romo
            ],
            "bullpen_proj": {
                "visitante": [   # Atlanta Braves
                    #  nombre        rol     W     L     SV    HLD   IP    Outs   BF     H     HR    BB    K     R     ER    ERA
                    ("Grant Holmes", "SP",  0.36,  0.33,  0.00,  0.00,  5.29,  15.87,  23.91,  5.33,  0.94,  2.81,  4.87,  3.21,  2.95,  5.02),
                    ("Victor Mederos", "LR",  0.03,  0.04,  0.00,  0.26,  0.87,   2.60,   3.86,  0.86,  0.13,  0.41,  0.71,  0.45,  0.42,  4.32),
                    ("Brent Suter",  "MR",  0.01,  0.01,  0.01,  0.14,  0.49,   1.48,   2.09,  0.47,  0.06,  0.16,  0.41,  0.21,  0.19,  3.52),
                    ("Ray Kerr",     "MR",  0.01,  0.01,  0.01,  0.15,  0.50,   1.51,   2.12,  0.41,  0.05,  0.20,  0.58,  0.19,  0.18,  3.21),
                    ("Dylan Dodd",   "MR",  0.01,  0.01,  0.01,  0.14,  0.48,   1.43,   1.98,  0.42,  0.05,  0.14,  0.48,  0.18,  0.16,  3.08),
                    ("Dylan Lee",    "SU",  0.02,  0.02,  0.00,  0.12,  0.31,   0.94,   1.28,  0.24,  0.04,  0.10,  0.38,  0.10,  0.10,  2.77),
                    ("Didier Fuentes", "SU",  0.02,  0.02,  0.00,  0.12,  0.32,   0.96,   1.35,  0.27,  0.05,  0.12,  0.37,  0.14,  0.13,  3.57),
                    ("Raisel Iglesias", "CL",  0.03,  0.07,  0.24,  0.01,  0.40,   1.19,   1.71,  0.37,  0.07,  0.15,  0.43,  0.18,  0.16,  3.70),
                ],
                "local": [   # Chicago White Sox
                    #  nombre        rol     W     L     SV    HLD   IP    Outs   BF     H     HR    BB    K     R     ER    ERA
                    ("Anthony Kay",  "SP",  0.35,  0.31,  0.00,  0.00,  5.52,  16.56,  24.44,  5.95,  0.78,  2.05,  4.23,  3.03,  2.78,  4.54),
                    ("Erick Fedde",  "LR",  0.03,  0.03,  0.00,  0.23,  0.73,   2.18,   3.12,  0.76,  0.13,  0.22,  0.62,  0.36,  0.33,  4.07),
                    ("Huascar Brazobán", "MR",  0.02,  0.01,  0.00,  0.10,  0.47,   1.40,   2.06,  0.45,  0.07,  0.22,  0.44,  0.25,  0.23,  4.35),
                    ("Trevor Richards", "MR",  0.02,  0.01,  0.00,  0.10,  0.47,   1.42,   2.08,  0.47,  0.10,  0.21,  0.47,  0.26,  0.24,  4.61),
                    ("Hagen Smith",  "MR",  0.02,  0.01,  0.00,  0.11,  0.48,   1.45,   2.12,  0.40,  0.06,  0.29,  0.58,  0.22,  0.20,  3.77),
                    ("Tyler Schweitzer", "MR",  0.02,  0.02,  0.00,  0.10,  0.46,   1.37,   2.03,  0.51,  0.08,  0.18,  0.31,  0.27,  0.25,  4.85),
                    ("Sean Newcomb", "CC",  0.01,  0.02,  0.05,  0.01,  0.25,   0.75,   1.09,  0.24,  0.03,  0.11,  0.24,  0.12,  0.11,  3.97),
                    ("Bryan Hudson", "CC",  0.02,  0.03,  0.06,  0.01,  0.26,   0.77,   1.11,  0.25,  0.04,  0.10,  0.24,  0.13,  0.12,  4.21),
                    ("Jordan Hicks", "CC",  0.02,  0.03,  0.06,  0.01,  0.25,   0.75,   1.09,  0.23,  0.03,  0.12,  0.26,  0.12,  0.11,  3.96),
                    ("Grant Taylor", "CC",  0.02,  0.02,  0.06,  0.01,  0.25,   0.76,   1.04,  0.20,  0.03,  0.09,  0.31,  0.09,  0.08,  2.96),
                ],
            },
        },
    }
    main_line = {
        'open_over': 1.90,
        'curr_over': 1.85,
        'open_under': 1.88,
        'curr_under': 1.93,
        'public_over': 81.0,
        'public_under': 19.0,
        'cash_over_visitante': 44.0,
        'cash_under_visitante': 56.0,
        'linea': 8.5,
    }

    return equipo_visitante, equipo_local, stats_partido, main_line



def main():
    equipo_visitante, equipo_local, mercado, totales = cargar_datos_partido()
    r = mlb.evaluar(mercado, totales, equipo_visitante, equipo_local)
    mlb.render(equipo_visitante, equipo_local, mercado, totales, r)


if __name__ == "__main__":
    main()
