# Dolly 043 y 044 · Entrenamiento de mano a mano

La 040 RC de Fernandito V0.20 sigue congelada. Estas candidatas parten de la 034 especializada en heads-up con pilas de 200 ciegas grandes. Una mesa de tres a diez asientos queda fuera del alcance de estas candidatas. Los saldos están en ciegas grandes (BB) excepto donde se indican fichas. No hay rake en las evaluaciones de laboratorio.

## Aprendizaje

[Acciones de entrenamiento y evaluación](https://github.com/ProjectGenesisAssets2/genesis-equipment-assets/actions/runs/51035987727). Se simularon 48.000 repartos distintos en 16 lotes. Ante la primera decisión elegible de turn y river de la 034 se exploraron dos ramas. Una, de pasar o pagar hasta mostrar cartas, estima la probabilidad de victoria ponderando empates a la mitad. Otra introduce una acción alternativa a la recomendación original con las mismas cartas y mide el cambio en el saldo final respecto del original, dividido por el pozo tras igualar. Los resultados simulados sirven de etiquetas solo durante el entrenamiento.

Las entradas son probabilidad contra cartas aleatorias, posición, tamaño del pozo, presión de la apuesta y subidas públicas por calle. Una regresión ridge sobre 16.457 decisiones (18.000 repartos) estima la fuerza condicionada al historial. El modelo no identifica una distribución explícita de todas las combinaciones posibles del contrario. Sobre 26.872 decisiones de otros 30.000 repartos el error cuadrático medio bajó de 0,18441 a 0,17297. Se exigieron 60 casos por grupo y ganancia media mayor que el máximo de dos errores estándar y 0,01 pozos. Es un filtro exploratorio.

La 043 incorpora una regla de river para apostar el pozo en lugar de pasar con fuerza de 70 a menos de 85 % cuando la corrección no baja más de 10 puntos. La 044 suma dos reglas de turn que cambian retirarse por pagar en grupos de 25 a menos de 50 % y de 50 a menos de 70 % con la misma condición. Estas reglas se aplican únicamente si la recomendación de la 034 y la acción legal coinciden con el contexto aprendido.

En 519 primeras decisiones elegibles de river con desenlace revelado de las sesiones 032, 034 y 037 frente a Slumbot, el error cuadrático medio pasó de 0,18503 a 0,17958, pero la predicción media pasó de 51,61 % a 51,97 % contra un resultado de 37,76 %. Es una muestra condicionada por la continuación de la mano. El promedio continúa sesgado. Esta lectura retrospectiva no estima el beneficio de adoptar la nueva política.

## Evaluación con cartas nuevas

40.000 repartos comunes, cinco perfiles rivales y 16 lotes intercalando posiciones. Los perfiles se vieron en el entrenamiento. El índice 3 (empezando en 0) es el modelo PPO de HoldemBot. Las columnas de summary.json están en orden 034, 043, 044 y control 040. La clave 5 es el total. El control utiliza el menú del simulador que puede codificar una apuesta de pozo que agota la pila como apuesta de pozo. El duelo directo posterior ajustó esa coincidencia al menú del navegador.

| Rival | 034 | 043 | 044 | 040 HU |
|---|---:|---:|---:|---:|
| Perfil 0 | 8.892 | 9.020 | 9.820 | −7.088,5 |
| Perfil 1 | 22.945,5 | 23.700,5 | 23.464,5 | −2.745,5 |
| Perfil 2 | 12.482,5 | 12.287,5 | 12.031,5 | −349 |
| HoldemBot | 13.573,5 | 13.512,5 | 14.072,5 | −9.157 |
| Perfil 4 | 13.304 | 13.041 | 13.343 | −4.008,5 |
| Total | 71.197,5 | 71.561,5 | 72.731,5 | −23.348,5 |

La 044 editó 3.203 decisiones y superó a la 034 en 12 de 16 lotes. La diferencia media fue de +3,84 BB/100, con intervalo t aproximado al 95 % entre −0,41 y +8,08. La ventaja respecto de la 034 sigue siendo incierta.

## Duelos con posiciones invertidas

[GitHub Actions](https://github.com/ProjectGenesisAssets2/genesis-equipment-assets/actions/runs/51037084808). Cada duelo usó 8.000 repartos jugados desde ambos asientos, con sesiones independientes por orientación. No se duplicaron semillas de entrenamiento. La política de 040 se ejecutó en Python con la convención del navegador en apuestas que agotan la pila. La prueba no reproduce saldos persistentes, pilas de entrada de 100 BB ni comisiones de Fernandito.

| Rival | Saldo 044 | Lotes positivos | BB/100 e intervalo aproximado al 95 % |
|---|---:|---:|---:|
| 040 RC en mano a mano | +181.203 BB | 16 de 16 | +1.132,52 [1.047,07 a 1.217,97] |
| 034 | +388 BB | 8 de 16 | +2,43 [−19,77 a 24,62] |

En el primer duelo 1.175 ganancias y 251 pérdidas de pila completa explican +184.800 BB. Las otras manos sumaron −3.597 BB. El resultado describe una debilidad específica de la política básica de dos asientos de 040, que no tiene reglas de apertura aprendidas para esa cantidad. No se puede extender a mesas de tres o más. La 044 no tiene validación multijugador.


## Slumbot · evaluación de la 044 congelada

[Primer encuentro](https://github.com/ProjectGenesisAssets2/genesis-equipment-assets/actions/runs/51036539255) y [confirmación independiente](https://github.com/ProjectGenesisAssets2/genesis-equipment-assets/actions/runs/51038974916). Misma política, sesiones nuevas sin trasladar memoria. Ciegas 50/100, 20.000 fichas por jugador. Los diez lotes de 200 manos tienen 100 repartos por posición, identificadores distintos y secuencias de resultados diferentes. Se reprodujeron las decisiones y se conciliaron historias, apuestas y resultados del servidor.

| Prueba | Fichas | Sesiones positivas | Decisiones verificadas | Cambios de la 044 |
|---|---:|---:|---:|---:|
| Inicial | +4.500 | 3/5 | 3.470 | 69 |
| Confirmación | −206.000 | 0/5 | 3.488 | 78 |
| Total | −201.500 | 3/10 | 6.958 | 147 |

Ganó 1.065 manos, empató 21 y perdió 914. Resultado de −100,75 BB/100 con intervalo t aproximado de 95 % por sesión de −244,75 a +43,25 BB/100. No se demuestra una ventaja. Siete manos ganadas y doce perdidas por pila completa explican −100.000 fichas. Las demás suman −101.500. Las 378 manos con showdown suman −198.200 y los abandonos −3.300.

Ciega grande +950 fichas y pequeña −202.450. En las 1.000 manos de ciega pequeña, Dolly completó 924 veces (−208.600), se retiró 19 (−950), abrió a 300 en 32 (−15.300) y fue all-in 25 (+22.400). Las cartas iniciales de cada grupo son distintas. Las 146 manos con alguna edición suman −32.800 y las demás −168.700. Estas particiones son descriptivas. No miden qué habría ganado la 034 con esas cartas.

Decisión de continuidad: no reemplazar la 040 RC. Para la siguiente prueba evaluar con idénticos repartos el valor de completar frente a abrir a 2 o 2,5 BB y comparar la respuesta a la resubida. Mantener una rama sin cambios para separar el efecto de las apuestas posteriores. No reutilizar los lotes de confirmación como prueba de futuras versiones ajustadas con ellos.

## Reproducción

[Paquete experimental HU](https://github.com/ProjectGenesisAssets2/genesis-equipment-assets/actions/runs/51039139368/artifacts/17537673304) y [pruebas del paquete](https://github.com/ProjectGenesisAssets2/genesis-equipment-assets/actions/runs/51039139368). Verificados el SHA-256 del archivo y los 23 componentes del manifiesto. Las 1.760 decisiones de 500 manos coincidieron con el original y con la restauración, incluyendo cambios de una carta oculta y de escala de las ciegas. Es una prueba funcional de mano a mano, sin integración en el HTML. Ver [guía](README.md).

Para repetir las auditorías numéricas descargar los artefactos de cada ejecución en carpetas con su mismo nombre, desde la raíz del repositorio. Ejecutar scripts/check_fit043.py, audit043.py, robust043.py, audit_duel044.py, audit_long044.py, audit_confirm044.py, aggregate044.py e inspect044.py. Los archivos de resultados adyacentes resumen los datos, sujetos al plazo de conservación de los artefactos de GitHub.
