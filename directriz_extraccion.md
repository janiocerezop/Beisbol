# Directriz — captura de Sofascore → bloque `lanzadores` de un ejecutor

Pega esto junto con la captura del lanzador.

---

## 0 · Reglas que han fallado en cada extracción hasta ahora. Léelas primero.

1. **La clave se llama `"ultimas9"` SIEMPRE.** Da igual que entregues 5, 7 u 8
   tuplas. `"ultimas8"` o `"ultimas7"` hacen que el motor no vea nada y el lado
   salga `N/A`.
2. **La clave del lado es `"visitante"` o `"local"` según el que te pidan.** Estás
   REEMPLAZANDO el bloque viejo, no añadiendo uno nuevo: el viejo desaparece.
   Python no avisa de claves duplicadas — la segunda borra a la primera en
   silencio y te quedas sin un lanzador.
3. **La tarjeta manda sobre la tabla.** `G` e `IP` de la tarjeta dicen cuántas
   salidas válidas hay. Suma las IP de tus tuplas (en notación de béisbol) y
   compáralo con `IP`: si no cuadra, te sobran filas. Esta es la comprobación
   más fuerte de todas.
4. **Solo temporada regular MLB.** Descarta amistosos, pretemporada y clásicos.
   Señales: fechas de febrero/marzo, rivales que no son equipos MLB (`vs Cuba`),
   y sobre todo una columna ERA acumulada que vuelve a `0.00`.
5. **La segunda columna es ER, la tercera es H.** En la web van `H | R | ER`;
   en la tupla van `ER, H`. Es el error que más se repite. Compruébalo con
   `ΣER·9/ΣIP`: si te sale el doble o el triple de la ERA, los tienes al revés.

Te doy la captura de la ficha de un lanzador en Sofascore. Devuélveme el bloque
`lanzadores` en el formato EXACTO de este proyecto. **No copies las columnas en
el orden en que aparecen en la web: el destino usa otro orden.**

## 1 · Formato de salida (esto es lo que tienes que producir)

```python
"visitante": {"nombre": "Chris Sale", "mano": "L", "efe": 2.2,
              "limite_pitches": 0,
              "ultimas9": [
                  (6.0, 2, 8, 0, 0, 2.20,  1,  2),   # 1 · 21/8 @ Brewers       L 1-2
                  (6.0, 1, 5, 0, 0, 2.16,  0,  2),   # 2 · 14/8 vs Diamondbacks L 2-0
                  (6.0, 3, 5, 2, 0, 2.20,  4,  5),   # 3 ·  8/8 @ Yankees       L 4-5
                  (6.0, 0, 2, 0, 0, 2.08,  1,  0),   # 4 · 29/7 @ Mets          W 1-0
                  (6.0, 3, 5, 1, 0, 2.19,  6,  5),   # 5 · 23/7 vs Padres       W 5-6
                  (7.0, 0, 2, 0, 0, 2.06, 15,  1),   # 6 · 17/7 vs Rangers      W 1-15
                  (3.0, 0, 2, 1, 0, 2.20,  1,  2),   # 7 · 10/7 @ Cardinals     L 1-2
                  (5.0, 3, 7, 2, 2, 2.27, 14,  3),   # 8 ·  4/7 vs Mets         W 3-14
                  (6.0, 1, 8, 1, 0, 2.10,  2,  3),   # 9 · 28/6 @ Giants        L 2-3
              ],
              "whip": 1.030, "fip": 2.28, "ip": 135.0, "g": 23,
              "qs": 16, "k": 166, "baa": .220,
              "estado": "", "ultimo_juego": "21/8/26"},
```

Ese ejemplo es la salida correcta para la captura de Chris Sale (Braves, 2026).
Úsalo como plantilla literal: misma indentación, mismos comentarios por fila.
La clave es `"visitante"` o `"local"` según el lado que te pidan.

## 2 · La tupla, columna por columna

```
la web muestra:  Fecha | Oponente | Resultado | IP | ERA | H | R | ER | BB | K | HR | NP | STR | WHIP
el destino pide: (ip,  ER,  H,  BB,  HR,  ERA,  carreras_a_favor,  carreras_en_contra)
```

| pos | valor | de dónde sale | trampa |
|-----|-------|---------------|--------|
| 1 | `ip` | IP | verbatim, es notación de béisbol: `5.2` = 5⅔. **No convertir a decimal.** |
| 2 | `ER` | ER | es la **tercera** de H/R/ER, no la primera |
| 3 | `H` | H | |
| 4 | `BB` | BB | en la web BB va antes de K; aquí va en la posición 4 |
| 5 | `HR` | HR | en la web está **después** de K. Es la que más se olvida |
| 6 | `ERA` | ERA | EFE acumulada de temporada tras esa salida |
| 7 | `CF` | badge Resultado | carreras de SU equipo |
| 8 | `CC` | badge Resultado | carreras del rival |

**`K`, `R`, `NP`, `STR` y `WHIP` no entran en la tupla. Se ignoran.**
Las posiciones 7 y 8 son el marcador del partido, nunca K ni WHIP.

## 3 · Cómo leer el badge del resultado (regla crítica)

El badge (`W 3-14`, `L 1-2`) está **siempre en orden visitante–local**, no
"su equipo primero". Mira el indicador junto al oponente:

- fila con `@` → su equipo es visitante → **CF = primer número, CC = segundo**
- fila con `vs` → su equipo es local → **CF = segundo número, CC = primer**

Ejemplos del bloque de arriba:
- `21/8 @ Brewers L 1-2` → visitante = Braves → CF 1, CC 2 → derrota ✓
- `14/8 vs Diamondbacks L 2-0` → local = Braves → CF 0, CC 2 → derrota ✓
- `17/7 vs Rangers W 1-15` → local = Braves → CF 15, CC 1 → victoria ✓

**Verificación obligatoria:** la letra W/L tiene que cuadrar con CF > CC (W) o
CF < CC (L). Si no cuadra, invertiste el orden.

## 4 · Filas que se descartan

Salta toda fila cuyo Resultado sea `Próximamente`, `Pospuesto`, `Susp.` o que
tenga `-` en IP. No cuentan como salida. Toma las **nueve primeras filas
válidas**, de la más reciente a la más antigua, en el orden en que ya están.
Si hay menos de nueve, entrega las que haya y dilo explícitamente.

## 5 · Tarjeta "Temporada regular" → resto de claves

| clave | origen | trampa |
|---|---|---|
| `"efe"` | ERA | |
| `"whip"` | WHIP | |
| `"fip"` | FIP | |
| `"ip"` | IP | float: `135.0` |
| `"g"` | G | |
| `"qs"` | QS | |
| `"k"` | K | |
| `"baa"` | BAA | **siempre positivo y con punto inicial: `.220`**, nunca `-0.220` |
| `"mano"` | mano de LANZAR | el segundo Zurdo/Diestro (icono de pelota), no el de bateo. Zurdo→`"L"`, Diestro→`"R"` |
| `"estado"` | — | **`""` siempre**, salvo parte de lesión explícito (IL / Lesionado / Out). `estado` NO es la mano: un valor no vacío activa una penalización de lesión en el motor |
| `"ultimo_juego"` | fecha de la salida válida más reciente | formato `"d/m/aa"` |
| `"limite_pitches"` | — | `0` |

`"nombre"` debe ser el nombre completo tal como aparece en el encabezado
(`"Chris Sale"`), porque tiene que casar con la fila `("Chris Sale", "SP", ...)`
del `bullpen_proj` del mismo lado.

## 6 · Autocomprobación antes de entregar (muestra los números)

Convierte las IP a decimal real antes de sumar: `.1` = ⅓, `.2` = ⅔.
`5.1` es 5.333, no 5.1. `4.2` es 4.667.

1. **ΣIP == `IP` de la tarjeta**, y número de tuplas == `G`. Si no cuadra,
   sobran filas: quítalas empezando por las más antiguas y por las que no sean
   MLB de temporada regular.
2. `ΣER·9 / ΣIP` ≈ el PRIMER valor de la columna ERA acumulada (el de la fila
   más reciente), que es el ancla correcta. La ERA de la tarjeta sirve como
   segunda referencia, pero puede separarse mucho si el lanzador viene de un
   tramo bueno o malo. Ejemplo: `13·9/51 = 2.29` contra acumulada 2.20 ✓
3. `(ΣH + ΣBB) / ΣIP` ≈ WHIP de temporada (±0.15).
   Ejemplo: `(44+7)/51 = 1.000` contra WHIP 1.030 ✓
   Esta es la que antes detecta un ER/H invertido, porque H y BB no se tocan.
4. Las posiciones 7 y 8 son **enteros de 0 a 20**. Un decimal tipo `1.030`
   significa que copiaste el WHIP; un valor parecido a la columna K significa
   que copiaste los ponches.
5. La serie de ERA (posición 6) tiene que ser coherente: una salida limpia baja
   el acumulado respecto de la fila anterior, una mala lo sube.
6. Di explícitamente cuántas tuplas entregas y por qué, si no son nueve.

Entrega solo el bloque Python, sin explicación alrededor, salvo los números de
la autocomprobación.
