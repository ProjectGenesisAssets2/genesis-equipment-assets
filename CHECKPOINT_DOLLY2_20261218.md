# Dolly 2.0 — continuidad verificable del trabajo

Inicio: 18/12/2026. Actualizado: 19/12/2026. Simulador académico Fernandito, fichas ficticias no canjeables.
Repositorio: `ProjectGenesisAssets2/genesis-equipment-assets`.
Rama única: `research-dolly2-academic`. Main, P02 y modelos originales no modificados.

## Hallazgos matemáticos

1. **Ventajas contrafactuales y gradientes:** el recorrido instalado calcula correctamente Q(a) − V en la referencia exacta. Los estimadores Monte Carlo de los 12 conjuntos de información de Kuhn coinciden con sus referencias dentro de las tolerancias registradas. No se identificó un error de signo como causa del comportamiento anterior.
2. **Condicionamiento y ajuste insuficiente:** en el conjunto fijo de Texas, las etiquetas llegan a 450,42 fichas y las predicciones del control bruto solo a unas 7,5 tras 64 actualizaciones. El control exacto de Kuhn demuestra sensibilidad a un mero cambio de unidad de pago. Esto acredita un problema de ajuste numérico; no prueba, por sí solo, que toda decisión estratégica sea incorrecta.
3. **Sobreajuste:** aumentar las actualizaciones reduce el error de entrenamiento y aumenta el error en trayectorias separadas. La normalización aislada no resuelve la generalización. Las etiquetas de Texas son ventajas muestreadas ruidosas, no valores exactos de cada acción.
4. **Defecto independiente en lotes completos:** `ReservoirBuffer.shuffle()` de la dependencia mezcla cada campo por separado; además, la rama de lote completo usa capacidad en lugar del prefijo válido. Se corrigió con una única permutación y recorte a `len(buffer)`. Los ensayos anteriores usaron minibatches; este defecto no explica sus resultados.

## Cambios incrementales

- `scripts/dolly2_math_core.py`: fuerza de mano con información propia y pública, reparto de pozos secundarios, devolución de exceso no igualado, EV de igualar un all-in sin apuestas futuras. El modelo de cartas desconocidas es uniforme: no representa automáticamente el rango condicionado por las apuestas de P02.
- `scripts/dolly2_solver.py`: normalización de pagos, ajuste de lotes completos, probabilidades legales normalizadas y representación experimental de fuerza de mano. La variante `equity` sustituye las 104 identidades de cartas por características derivadas; mantiene la historia de apuestas.
- `scripts/dolly2_fullgame_bridge.py`: conserva las apuestas enteras originales del rival y traduce únicamente las cuatro acciones propias. No trunca historias silenciosamente: rechaza más de 23 eventos.

## Ejecuciones verificadas

| Ensayo | Evidencia | Resultado y alcance |
|---|---|---|
| 006 | https://github.com/ProjectGenesisAssets2/genesis-equipment-assets/actions/runs/50301164636 | 2 réplicas completadas; referencias exactas, gradientes y ajuste sobre datos congelados. Mismo hash de datos en runners Intel y AMD. Esto no demuestra identidad de pesos entrenados entre CPUs. |
| 007 | https://github.com/ProjectGenesisAssets2/genesis-equipment-assets/actions/runs/50301963865 | Pozos exactos y empates; 180 showdowns con stacks desiguales, 2–10 jugadores; 90 modificaciones de cartas ocultas sin cambiar entradas. |
| 008 | https://github.com/ProjectGenesisAssets2/genesis-equipment-assets/actions/runs/50302533672 | 6 ensayos heads-up completos y prueba de ejecución del solver por separado para 2–10 jugadores. Las pruebas multijugador son de cuatro iteraciones: no acreditan fuerza estratégica. |
| 009 | https://github.com/ProjectGenesisAssets2/genesis-equipment-assets/actions/runs/50303302161 | 512 manos de comparación entre motores; 1.477 tensores idénticos; 172 estados con apuestas intermedias válidas. Historia máxima observada: 20. |
| 010 | https://github.com/ProjectGenesisAssets2/genesis-equipment-assets/actions/runs/50368962118 | Prueba nueva contra P02 congelado; consultar el resultado agregado al final de este documento. |

## Resultado 008: rival sintético uniforme, no P02

4.096 manos por ejecución: 2.048 repartos y ambos asientos. Los seis ensayos comparten repartos.

| Semilla | Control normalizado, saldo BB | Variante equity, saldo BB | Diferencia BB/100 |
|---|---:|---:|---:|
| 918200 | 14.935,5 | 25.073,5 | +247,51 |
| 918201 | 13.728,5 | 17.779,0 | +98,89 |
| 918202 | 11.720,5 | 15.621,0 | +95,23 |

Media de diferencias: +147,21 BB/100. Bootstrap exploratorio cruzado por repartos y semillas, 5.000 réplicas: IC95% [-83,92; +389,88]. Solo hay tres semillas. La mejora observada en los tres controles es prometedora, pero el intervalo incluye cero. No contar los seis ensayos como seis conjuntos independientes de repartos.

Los CSV se descargaron y emparejaron por `pair`, `seat`, `deck_seed`. Sus sumas coinciden con los registros de Actions. `scripts/analyze_008.py` reproduce el análisis sin entrenar modelos.

## Restricciones que siguen vigentes

- Todos los entrenamientos y pruebas de juego se realizaron en GitHub Actions; límite de 20 minutos por job. Localmente solo edición, compilación sintáctica y análisis de evidencia ya generada.
- No se publicaron pesos ni se integró el candidato en el juego. Estos ensayos no generan pesos descargables; preservan hashes, semillas, código y resultados. Para una entrega de pesos debe establecerse almacenamiento privado antes de ejecutar el siguiente entrenamiento.
- Los modelos son específicos del número de jugadores. Compatibilidad de ejecución 2–10 no equivale a una estrategia entrenada y validada para todas las mesas.
- En las características del solver multijugador, la fuerza de mano de referencia usa el tamaño total de mesa, no el número de rivales aún activos. No usar la prueba de ejecución como certificación de ese modelo de decisión.
- El solver experimental utiliza stacks de 400 y ciega grande de 2. No generalizar sin pruebas a stacks/ciegas variables.
- La aceptación original contra P02 sigue siendo ganancia bruta/pérdida bruta ≥1,30, límite inferior IC95% de ganancia−1,30×pérdida positivo y ≥10.000 repartos pareados independientes, con legalidad y privacidad válidas. El piloto 010 tiene 1.024 repartos y una semilla nueva predeclarada, 923900: no es una prueba final de aceptación.
- No repetir 003–009 salvo regresión justificada por cambios. Consultar siempre ejecuciones activas antes de lanzar otro trabajo.

## Resultado 010

Ejecutado y verificado: https://github.com/ProjectGenesisAssets2/genesis-equipment-assets/actions/runs/50368962118 . El job terminó correctamente, pero el candidato **perdió** contra P02.

| Métrica | Resultado |
|---|---:|
| Manos / repartos independientes | 2.048 / 1.024 |
| Ganancias brutas | 40.147,5 BB |
| Pérdidas brutas | 52.029,5 BB |
| Saldo neto | −11.882 BB |
| Ganancia / pérdida | 0,77163 |
| Rendimiento | −580,18 BB/100 |
| IC95% pareado del rendimiento | [−894,67; −265,68] BB/100 |
| Comprobaciones de privacidad | 256 |
| Historia máxima | 22 eventos; no se activó el límite de 23 |

Semilla de entrenamiento: 923900. Entrenamiento: 413,16 segundos. Hash de pesos: `ff3008e38ed6a61ab9569bba7954e8ad95533a916ca0f394c29ce297f8212629`. La mejora ante el rival uniforme no permite aprobar esta variante ante P02.

Los CSV originales se descargaron y sus sumas se contrastaron. `scripts/analyze_010.py` contiene el análisis descriptivo: 4.832 decisiones, ninguna frente a un all-in rival; las 733 manos cuya última decisión propia fue un all-in sumaron −7.664 BB y 219 pérdidas de stack completo. Las demás categorías suman −1.496 BB (fold), −507 BB (subida del pozo) y −2.215 BB (call). Son categorías por última acción propia: no atribuyen causalmente a esa acción todas las pérdidas previas.

## Resultado 011: reconstrucción retrospectiva completada

Ejecución: https://github.com/ProjectGenesisAssets2/genesis-equipment-assets/actions/runs/50472850078 . Commit `7b1ee54a69ee29e4d64924fa8348564474ac1d1f`. Las 2.048 manos originales reprodujeron exactamente sus saldos, incluido el total −11.882 BB. No se entrenó otro modelo ni se repitió el benchmark: se reconstruyeron las decisiones archivadas para diagnosticarlas.

| Respuesta de P02 al all-in | Manos | Saldo BB | Equity contra manos uniformes | Equity retrospectiva contra sus cartas |
|---|---:|---:|---:|---:|
| Fold | 326 | +536 | 60,13% | 69,21% |
| Call | 407 | −8.200 | 57,59% | 41,98% |
| Total | 733 | −7.664 | 58,72% | 54,09% |

La equity retrospectiva usa las cartas efectivamente repartidas y 256 posibles continuaciones del board (river exacto). Es información privilegiada del auditor, nunca una entrada del jugador. La equity uniforme es una característica de referencia, no una probabilidad de victoria predicha directamente por la red. La diferencia evidencia selección de manos por la respuesta del rival; no prueba por sí sola que esa característica cause toda la pérdida.

Las 72 manos con all-in propio en turn pagado por P02 sumaron −4.600 BB; sus equities medias fueron 59,95% uniforme y 32,36% retrospectiva. No trasladar estas medias a un umbral universal ni ajustar la política con las cartas ocultas de esta muestra.

Solo en 266 de los 733 estados el fold era legal; comparar sistemáticamente contra fold en estados de check sería un error. En esos 266 casos, el resultado realizado del all-in respecto de retirarse fue −4.457,5 BB. Esto es descriptivo, no una evaluación independiente de una política que reemplaza todas las decisiones.

## Resultado 012: contrato matemático de valor de acción

Ejecución: https://github.com/ProjectGenesisAssets2/genesis-equipment-assets/actions/runs/50473400774 . Commit `d49cf4385b4118211441bf6a91bb15c7edb4d0be`. Pruebas exactas completadas en Actions; artefacto descargado y contrastado con los logs.

`scripts/dolly2_action_values.py` añade, para heads-up sin rake y un único pozo disputable, la diferencia de valor entre apostar todo y un fold legal:

`delta = P(fold) * pozo_actual + P(call) * (equity_condicionada_al_call * pozo_final - riesgo_adicional)`.

Las contribuciones previas ya hundidas están incluidas en el pozo actual; el exceso no igualado debe quedar excluido. La función rechaza probabilidades inválidas y comparaciones contra fold ilegal. Se verificaron árbol de probabilidades exacto, empates, extremos y cambio de unidades. Ejemplo sintético: sustituir 40% condicionado por 60% incondicional cambia −38 a +42 fichas. No son parámetros medidos de P02.

Esta función no estima rangos, no modifica aún la política y no es una solución multijugador. Que su prueba pase no acredita una mejora de juego.

## Estado y siguiente trabajo pendiente

La solución competitiva **sigue pendiente**. Se conservan P02, main y los originales. No hay entrenamientos activos ni pesos nuevos aprobados. Quedaron guardados código, CSV, resúmenes, semillas y ejecuciones hasta 012.

El siguiente cambio debe modelar el valor condicionado por las respuestas del rival y compararlo con las demás acciones legales, utilizando únicamente información observable. Debe validarse con datos separados de estos diagnósticos y medirse contra P02 antes de escalar a 2–10 jugadores. La representación multijugador debe distinguir rivales activos de retirados y tratar los pozos secundarios. No repetir 003–012 ni otro entrenamiento idéntico: estos resultados ya están documentados.
