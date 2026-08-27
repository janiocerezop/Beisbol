import os
import types
_mpath = os.path.join(os.path.dirname(os.path.abspath(__file__)), "mlb2.py")
mlb = types.ModuleType("mlb2")
mlb.__file__ = _mpath
with open(_mpath, "r", encoding="utf-8") as _mf:
    exec(compile(_mf.read(), _mpath, "exec"), mlb.__dict__)

def cargar_datos_partido():
    fecha_partido = "20/08/2026"
    equipo_visitante = "Toronto Blue Jays"
    equipo_local = "Tampa Bay Rays"
    stats_partido = {
        # CF: 6+10+3+4+3 = 26   CC: 7+5+4+1+1 = 18
        "cf_cc_visitante": (26, 18),
        # CF: 7+5+7+2+3 = 24   CC: 6+10+6+10+4 = 36
        "cf_cc_local": (24, 36),
        "racha_visitante": ["P", "G", "P", "G", "G"],
        "racha_local": ["G", "P", "G", "P", "P"],
        "resultados_visitante": [(6, 7), (10, 5), (3, 4), (4, 1), (3, 1)],
        "resultados_local":     [(7, 6), (5, 10), (7, 6), (2, 10), (3, 4)],
        "visitante_open": 2.578,
        "visitante_current": 2.434,
        "visitante_all_cash": 53.0,
        "visitante_all_public": 31.0,
        "visitante_ratio": 1.15,
        "local_open": 1.581,
        "local_current": 1.64,
        "local_all_cash": 47.0,
        "local_all_public": 69.0,
        "local_ratio": 0.87,
        "visitante_spread_current": 1.659,
        "visitante_spread_public":  37.0,
        "visitante_spread_cash":    54.0,
        "local_spread_current":     2.395,
        "local_spread_public":      63.0,
        "local_spread_cash":        46.0,
        "proyeccion": {
            "visitante": {"r": 4.45, "k_of": 7.57, "bb_of": 2.95,
                          "ip_staff": 8.63, "h_ac": 9.49, "bb_ac": 2.73,
                          "r_ac": 4.60, "er_ac": 4.23},
            "local":     {"r": 4.68, "k_of": 6.46, "bb_of": 2.73,
                          "ip_staff": 9.14, "h_ac": 9.07, "bb_ac": 2.95,
                          "r_ac": 4.37, "er_ac": 4.02},
        },
        "fundamentales": {
            "lanzadores": {
                "visitante": {"nombre": "Bieber", "mano": "R", "efe": 5.0,
                              "limite_pitches": 0,
                              "ultimas9": [
                                  (6.0, 1, 4, 1, 1, 4.99, 3, 1),   # 1 · 14/8 vs Yankees      W 1-3
                                  (5.2, 5, 6, 3, 2, 5.48, 6, 7),   # 2 ·  9/8 @ Phillies     L 6-7
                                  (5.2, 1, 9, 2, 0, 5.11, 3, 1),   # 3 ·  3/8 @ Astros       W 3-1
                                  (0.2, 4, 1, 6, 0, 5.75, 6, 8),   # 4 · 28/7 @ Nationals    L 6-8
                                  (7.0, 1, 3, 0, 0, 4.70, 3, 1),   # 5 · 23/7 vs Rays         W 1-3
                                  (6.0, 0, 3, 2, 0, 5.70, 1, 0),   # 6 · 18/7 vs White Sox    W 0-1
                                  (4.2, 2, 6, 3, 1, 7.64, 5, 3),   # 7 · 10/7 @ Padres       W 5-3
                                  (4.0, 7, 6, 3, 2, 9.00, 0, 11),  # 8 ·  4/7 @ Mariners     L 0-11
                                  (5.1, 2, 5, 4, 1, 6.00, 2, 3),   # 9 · 28/6 vs Rangers      L 3-2
                              ],
                              "whip": 1.560, "fip": 5.75, "ip": 48.2, "g": 10,
                              "qs": 3, "k": 37, "baa": .270,
                              "estado": "", "ultimo_juego": "14/8/26"},
                "local":     {"nombre": "Seymour", "mano": "L", "efe": 4.1,
                              "limite_pitches": 0,
                              "ultimas9": [
                                  (6.0, 3, 6, 1, 2, 4.11, 3, 4),   # 1 · 15/8 vs Orioles      L 4-3
                                  (6.0, 1, 5, 2, 0, 4.09, 4, 1),   # 2 ·  9/8 @ Mariners     W 4-1
                                  (6.0, 2, 7, 0, 1, 4.27, 13, 9),  # 3 ·  3/8 @ Rockies      W 13-9
                                  (4.2, 0, 2, 1, 0, 4.37, 0, 3),   # 4 · 29/7 vs Rangers      W 0-3
                                  (6.0, 2, 5, 1, 0, 4.64, 1, 3),   # 5 · 23/7 @ Blue Jays     L 1-3
                                  (3.0, 3, 2, 2, 2, 4.79, 6, 7),   # 6 · 18/7 @ Red Sox       L 6-7
                                  (3.1, 5, 6, 3, 1, 4.59, 2, 8),   # 7 · 12/7 vs Mariners     L 8-2
                                  (5.1, 3, 5, 0, 1, 4.11, 4, 6),   # 8 ·  7/7 vs Yankees      W 4-6
                                  (6.0, 1, 3, 1, 1, 4.02, 5, 2),   # 9 ·  2/7 @ Royals       W 5-2
                              ],
                              "whip": 1.130, "fip": 3.73, "ip": 96.1, "g": 39,
                              "qs": 4, "k": 115, "baa": .220,
                              "estado": "", "ultimo_juego": "15/8/26"},
            },
            "bullpen": {
                "visitante": [
                    ("Cease", 2.42, "137.2", 87, 59, 201),
                    ("Cellucci", 0.0, "0.0", 0, 0, 0),
                    ("Fisher", 3.52, "64.0", 45, 34, 58),
                    ("Fluharty", 3.71, "51.0", 43, 20, 56),
                    ("Little, B", 9.00, "17.0", 23, 17, 24),
                    ("Miles", 3.08, "79.0", 68, 20, 73),
                    ("Rogers, Ty", 1.54, "58.1", 47, 20, 29),
                    ("Scherzer", 7.40, "45.0", 48, 20, 32),
                    ("Sewald", 5.93, "41.0", 35, 9, 46),
                    ("Soriano, J", 3.23, "139.1", 114, 62, 136),
                    ("Varland, L", 1.26, "64.1", 45, 17, 79),
                    ("Woods Rich...", 6.00, "63.0", 73, 34, 35),
                ],
                "local": [
                    ("Baker", 1.44, "50.0", 27, 16, 56),
                    ("Booser", 2.10, "30.0", 19, 6, 38),
                    ("Cleavinger", 3.96, "36.1", 32, 17, 48),
                    ("Kelly", 1.86, "58.0", 40, 9, 45),
                    ("Legumina", 3.81, "54.1", 53, 13, 40),
                    ("Martinez, N", 3.05, "141.2", 139, 22, 83),
                    ("Matz", 6.17, "65.2", 64, 21, 49),
                    ("McClanahan", 3.25, "102.1", 80, 35, 94),
                    ("Peralta, F", 5.27, "128.0", 136, 53, 123),
                    ("Rasmussen", 3.01, "134.1", 102, 25, 138),
                    ("Roycroft", 9.13, "22.2", 35, 11, 17),
                    ("Wells, T", 2.79, "61.1", 45, 16, 61),
                ],
            },

            # ================================================================
            # DATOS PROYECTADOS POR PARTIDO (modelo externo)
            # Generado por construir_ejecutor.py desde proy_F3.txt.
            # Ver el bloque [3c-bis] de mlb2.py. Conviven con las claves crudas
            # de arriba, no las sustituyen. Todo es POR PARTIDO.
            # La MANO del bateador no viene en la proyeccion: se sigue leyendo
            # de 'alineacion_*', que es lo unico que la alimenta.
            # ================================================================
            "alineacion_proj_visitante": [   # Toronto Blue Jays
                # ord  pa    ab    h     1B    2B    3B    HR    RBI   R     BB    K     SB    CS    AVG   OBP   SLG
                (1,  4.80,  4.44,  1.10,  0.68,  0.21,  0.02,  0.20,  0.52,  0.62,  0.33,  1.26,  0.12,  0.04, .248, .305, .436),   # Charles McAdoo
                (2,  4.68,  4.30,  1.09,  0.64,  0.24,  0.02,  0.19,  0.54,  0.61,  0.35,  1.12,  0.13,  0.04, .253, .314, .449),   # Daz Cameron
                (3,  4.57,  4.00,  1.13,  0.75,  0.20,  0.00,  0.17,  0.55,  0.57,  0.54,  0.58,  0.01,  0.00, .282, .371, .462),   # Alejandro Kirk
                (4,  4.47,  3.98,  1.03,  0.63,  0.19,  0.01,  0.20,  0.63,  0.58,  0.46,  0.89,  0.09,  0.02, .260, .341, .466),   # George Springer
                (5,  4.37,  3.95,  0.97,  0.54,  0.19,  0.00,  0.24,  0.66,  0.54,  0.39,  1.04,  0.01,  0.01, .246, .319, .476),   # Kazuma Okamoto
                (6,  4.26,  3.93,  0.89,  0.67,  0.15,  0.01,  0.07,  0.38,  0.40,  0.18,  0.81,  0.16,  0.04, .228, .288, .326),   # Andrés Giménez
                (7,  4.15,  3.95,  1.12,  0.77,  0.25,  0.01,  0.09,  0.47,  0.41,  0.17,  0.41,  0.05,  0.02, .284, .317, .423),   # Ernie Clement
                (8,  4.03,  3.72,  0.89,  0.65,  0.18,  0.01,  0.05,  0.36,  0.36,  0.30,  0.75,  0.14,  0.03, .239, .298, .333),   # Myles Straw
                (9,  3.91,  3.60,  0.83,  0.64,  0.13,  0.01,  0.06,  0.37,  0.37,  0.26,  0.73,  0.03,  0.01, .232, .293, .320),   # Nathan Lukes
            ],
            "alineacion_proj_local": [   # Tampa Bay Rays
                # ord  pa    ab    h     1B    2B    3B    HR    RBI   R     BB    K     SB    CS    AVG   OBP   SLG
                (1,  4.61,  4.36,  1.36,  1.11,  0.17,  0.06,  0.02,  0.33,  0.64,  0.24,  0.40,  0.42,  0.11, .312, .349, .392),   # Chandler Simpson
                (2,  4.50,  4.15,  1.20,  0.70,  0.19,  0.01,  0.30,  0.77,  0.70,  0.33,  0.78,  0.04,  0.02, .290, .345, .558),   # Junior Caminero
                (3,  4.38,  3.88,  1.09,  0.73,  0.20,  0.00,  0.16,  0.56,  0.55,  0.45,  0.95,  0.01,  0.00, .282, .364, .460),   # Jonathan Aranda
                (4,  4.28,  3.91,  1.20,  0.85,  0.19,  0.01,  0.15,  0.60,  0.52,  0.33,  0.59,  0.02,  0.01, .307, .366, .473),   # Yandy Díaz
                (5,  4.19,  3.77,  0.90,  0.56,  0.17,  0.03,  0.15,  0.52,  0.48,  0.39,  0.81,  0.17,  0.05, .238, .314, .413),   # Cedric Mullins
                (6,  4.09,  3.84,  0.99,  0.66,  0.19,  0.02,  0.12,  0.52,  0.45,  0.21,  0.76,  0.18,  0.06, .258, .303, .411),   # Jonny DeLuca
                (7,  3.98,  3.50,  0.86,  0.58,  0.17,  0.02,  0.08,  0.41,  0.44,  0.44,  0.66,  0.14,  0.04, .245, .335, .376),   # Richie Palacios
                (8,  3.86,  3.66,  0.89,  0.60,  0.18,  0.01,  0.10,  0.46,  0.42,  0.18,  0.96,  0.24,  0.06, .244, .283, .380),   # Jorge Mateo
                (9,  3.73,  3.52,  0.93,  0.66,  0.16,  0.00,  0.10,  0.44,  0.41,  0.15,  0.54,  0.01,  0.00, .263, .304, .393),   # Nick Fortes
            ],
            "bullpen_proj": {
                "visitante": [   # Toronto Blue Jays
                    #  nombre        rol     W     L     SV    HLD   IP    Outs   BF     H     HR    BB    K     R     ER    ERA
                    ("Shane Bieber", "SP",  0.34,  0.34,  0.00,  0.00,  5.66,  16.97,  24.73,  6.39,  0.81,  1.63,  4.03,  3.11,  2.86,  4.55),
                    ("Simeon Woods Richardson", "LR",  0.02,  0.03,  0.00,  0.20,  0.62,   1.87,   2.66,  0.65,  0.09,  0.18,  0.47,  0.29,  0.26,  3.78),
                    ("Paul Sewald",  "MR",  0.01,  0.01,  0.00,  0.07,  0.25,   0.76,   1.08,  0.25,  0.05,  0.08,  0.22,  0.13,  0.12,  4.30),
                    ("Brendon Little", "MR",  0.01,  0.01,  0.00,  0.08,  0.27,   0.82,   1.24,  0.26,  0.02,  0.18,  0.27,  0.13,  0.12,  3.98),
                    ("Brendan Cellucci", "MR",  0.01,  0.01,  0.00,  0.07,  0.25,   0.74,   1.12,  0.26,  0.03,  0.14,  0.18,  0.14,  0.13,  4.70),
                    ("Braydon Fisher", "MR",  0.01,  0.01,  0.00,  0.08,  0.26,   0.79,   1.14,  0.25,  0.03,  0.12,  0.23,  0.13,  0.12,  4.16),
                    ("Mason Fluharty", "MR",  0.01,  0.01,  0.00,  0.07,  0.27,   0.81,   1.18,  0.27,  0.04,  0.12,  0.23,  0.13,  0.12,  4.01),
                    ("Tyler Rogers", "SU",  0.02,  0.03,  0.00,  0.12,  0.32,   0.95,   1.37,  0.36,  0.03,  0.08,  0.18,  0.16,  0.14,  4.11),
                    ("Spencer Miles", "SU",  0.02,  0.03,  0.00,  0.11,  0.32,   0.96,   1.38,  0.33,  0.04,  0.10,  0.26,  0.15,  0.14,  3.91),
                    ("Louis Varland", "CL",  0.03,  0.07,  0.24,  0.01,  0.41,   1.23,   1.73,  0.41,  0.05,  0.11,  0.38,  0.16,  0.15,  3.32),
                ],
                "local": [   # Tampa Bay Rays
                    #  nombre        rol     W     L     SV    HLD   IP    Outs   BF     H     HR    BB    K     R     ER    ERA
                    ("Ian Seymour",  "SP",  0.36,  0.29,  0.00,  0.00,  5.66,  16.97,  24.38,  5.59,  0.85,  1.92,  4.71,  2.84,  2.61,  4.15),
                    ("Chris Roycroft", "LR",  0.02,  0.02,  0.00,  0.22,  0.63,   1.89,   2.74,  0.69,  0.06,  0.20,  0.40,  0.28,  0.26,  3.66),
                    ("Steven Matz",  "MR",  0.02,  0.01,  0.00,  0.10,  0.45,   1.35,   1.96,  0.50,  0.06,  0.13,  0.34,  0.24,  0.22,  4.36),
                    ("Cam Booser",   "MR",  0.02,  0.01,  0.00,  0.10,  0.45,   1.34,   1.89,  0.40,  0.06,  0.17,  0.41,  0.19,  0.18,  3.55),
                    ("Garrett Cleavinger", "MR",  0.02,  0.01,  0.00,  0.10,  0.44,   1.31,   1.86,  0.38,  0.05,  0.18,  0.46,  0.18,  0.17,  3.47),
                    ("Casey Legumina", "MR",  0.02,  0.01,  0.00,  0.10,  0.45,   1.34,   1.91,  0.45,  0.05,  0.12,  0.33,  0.20,  0.18,  3.72),
                    ("Tyler Wells",  "SU",  0.02,  0.02,  0.00,  0.13,  0.33,   0.99,   1.36,  0.32,  0.05,  0.06,  0.29,  0.14,  0.13,  3.62),
                    ("Kevin Kelly",  "SU",  0.02,  0.02,  0.00,  0.12,  0.32,   0.97,   1.36,  0.34,  0.04,  0.05,  0.24,  0.14,  0.13,  3.59),
                    ("Bryan Baker",  "CL",  0.04,  0.07,  0.27,  0.00,  0.43,   1.28,   1.78,  0.39,  0.05,  0.12,  0.41,  0.17,  0.16,  3.39),
                ],
            },
        },
    }
    main_line = {
        'open_over': 1.85,
        'curr_over': 1.99,
        'open_under': 1.93,
        'curr_under': 1.79,
        'public_over': 75.0,
        'public_under': 25.0,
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
