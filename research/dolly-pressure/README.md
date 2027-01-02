# Dolly Pressure · Presión adaptativa en turn y river

**Objetivo específico de G5 alcanzado en dos lotes, criterio integral incumplido por regresión en HoldemBot.** La política experimental pasó de perder a ganar en este entorno de G5. No se promovió ni se modificó producción. [Prueba posterior de una corrección](../dolly-supported/README.md).

[Protocolo](PROTOCOL.md) · [Código de decisión](../../scripts/pressure_policy.py) · [Memoria](../../scripts/pressure_features.py) · [Entrenamiento](../../scripts/pressure_fit.py) · [Verificación](../../scripts/pressure_verify.py) · [Bloques](blocks.csv) · [Sintéticos por configuración](synthetic.csv)

## Comparación fuera del entrenamiento

Tasas en BB/100. Cada rival tiene 10.000 manos por versión. Los IC corresponden a diferencias emparejadas. Las tasas absolutas tienen sus propios intervalos en cada JSON.

| Rival | Calibrada | Presión | Diferencia | IC 95 % |
|---|---:|---:|---:|---:|
| [G5](g5.json) | −25,41 | +36,01 | +61,42 | +30,53 a +92,32 |
| [HoldemBot](holdem.json) | +1,00 | −15,82 | −16,82 | −32,27 a −1,37 |
| [Final](final.json) | +79,76 | +80,04 | +0,28 | −3,86 a +4,42 |

La mejora frente a G5 apareció en 29 de los 40 bloques. Los dos lotes de 5.000 manos por versión dieron diferencias de +75,30 [20,94, 129,66] y +47,54 [13,60, 81,48]. El IC 95 % del rendimiento absoluto de Presión fue [+9,35, +62,66] BB/100.

| G5 | Calibrada | Presión |
|---|---:|---:|
| Saldo neto en BB | −2.541,43 | +3.600,75 |
| Ganancias brutas en BB | 30.267,53 | 30.927,02 |
| Pérdidas brutas en BB | 32.808,96 | 27.326,27 |
| Pérdidas de al menos 30 BB | 139 | 141 |
| Pérdidas de 200 BB | 17 | 25 |
| Decisiones | 26.450 | 25.246 |
| Neto del botón en BB | −269,91 | +4.226,52 |

El saldo relativo mejoró 6.142,18 BB, de las que 5.482,69 proceden de reducir pérdidas brutas y 659,49 de ganar más. Aumentó el número de stacks perdidos. En 1.359 manos con intervención el saldo superó al control en 8.125,46 BB. En las otras manos quedó 1.983,28 BB por debajo. Hubo diferencias de secuencia en 3.611 manos. No se detectaron divergencias antes de la primera intervención de cada sesión. Una intervención previa cambia la trayectoria y el estado del rival.

### Reacción observada ante las 1.420 decisiones nuevas en G5

| Situación | Intervenciones | Se retiró | Pagó | Resubió |
|---|---:|---:|---:|---:|
| Turn tras pase rival | 361 | 301 | 18 | 42 |
| Turn ante una apuesta | 232 | 171 | 36 | 25 |
| Turn con primera acción | 199 | 104 | 18 | 77 |
| River tras pase rival | 161 | 126 | 27 | 8 |
| River ante una apuesta | 188 | 141 | 8 | 39 |
| River con primera acción | 279 | 202 | 55 | 22 |
| Total | 1.420 | 1.045 | 162 | 213 |

G5 abandonó el 73,59 % de las veces. En la primera parte de cada sesión la frecuencia fue 74,91 % y en la segunda 71,83 %. Bajaron las oportunidades de 813 a 607. Pueden haber cambiado los estados alcanzados. Estos cortes no demuestran una explicación causal del comportamiento del rival.

### Regresión y alcance

En HoldemBot las pérdidas de 30 BB o más subieron de 137 a 247 y los stacks perdidos de 16 a 19. La regresión de rentabilidad cruza el umbral nominal de significación bilateral del 5 % sin ajuste por múltiples contrastes. En river, al resubir en vez de abandonar, se esperaban 69,31 % de retiradas y se observaron 39 de 160, 24,37 %. HoldemBot volvió a subir 90 veces. En esos 160 estados el retorno terminal quedó 2.764 BB por debajo del abandono que se sustituyó. El desajuste motivó una prueba independiente con evidencia específica de la reacción a resubidas. Frente a Final hubo solo 71 cambios y el intervalo de la diferencia incluye cero.

En [18.000 manos sintéticas por versión](synthetic.json), la tasa pasó de +756,52 a +756,17. Diferencia −0,34 [−0,72, +0,04]. Solo hubo doce decisiones nuevas, cinco en mesas estables de dos jugadores y siete en las cambiantes. La prueba no demuestra mejora multiway. Se comprobó igualdad de resultados de 3 a 10 asientos y las [1.152 regresiones](checks.json) de nueve tamaños de mesa. Los IC sintéticos combinan las varianzas de ocho sesiones por estrato con igual peso para las 18 configuraciones.

## Hipótesis y entrenamiento

Las pruebas de flop que motivaron este ensayo no demostraron una ventaja global. Se conservó [Calibrada](../../scripts/dolly_policy.py) como referencia, sin añadir las dos modificaciones anteriores. Se examinó si el rival cambia su respuesta según la calle y el turno de acción. El [análisis histórico](../../scripts/pressure_history.py) incluyó 10.000 manos de control por rival. En esas manos, tras pasar G5 y apostar Dolly entre el 50 % y menos del 80 % del pozo, G5 se retiró 164 de 467 veces en flop, 287 de 328 en turn y 112 de 124 en river. En el flop resubió 289 veces. Esas frecuencias están condicionadas por las decisiones de la versión anterior. No son la probabilidad de retirada al convertir en faroles manos que antes pasaban.

El [nuevo modelo](model.json) utiliza dos estimadores con 38 variables y una memoria móvil de 48 manos terminadas. Uno estima mediante regresión logística la probabilidad de que el rival abandone frente a una apuesta o resubida. El otro estima por regresión ridge el valor terminal de pasar respecto de abandonar, en unidades del pozo actual. Las variables describen calle, situación de apuestas, posición, tamaño del pozo, precio, equity aproximada contra cartas aleatorias y frecuencias públicas con suavizado. Se usan las cartas propias y la mesa visible. La semilla solo sirve al simulador y a la reconstrucción de evidencia. Ningún identificador de rival entra como variable del modelo.

Se usaron [datos de Calibrada](../../scripts/pressure_fit.py) de sesiones antiguas, con la quinta parte de los bloques reservada para diagnóstico predictivo. La logística aprendió de incrementos entre un cuarto y menos de 0,8 pozos tras igualar. Su Brier fue 0,1747 en 1.483 decisiones reservadas frente a 0,2330 para la constante ajustada con 5.778 observaciones de entrenamiento. En 241 casos reservados de G5 predijo 70,50 % de abandonos frente a 78,84 % observados. La regresión sobre 11.269 pases obtuvo un error cuadrático medio de 0,6609 frente a 0,7144 para la constante en 2.935 pases reservados. El ruido del retorno y el sesgo de selección limitan la extrapolación. Los bloques antiguos también se usaron en el análisis descriptivo de desarrollo. La evaluación de juego independiente usa otras barajas y otras semillas de política. No se actualizan coeficientes con los resultados del examen.

## Decisión en la mesa

La [política](../../scripts/pressure_policy.py) puede intervenir ante un pase propio propuesto o un abandono frente a la primera apuesta, como máximo una vez por calle en turn y river. No altera un pago ni una subida. Se mantiene la única arquitectura de 2 a 10 jugadores y la corrección opera solo en mesas de dos jugadores con 200 BB al inicio de cada mano. Puede volver a intervenir en el river tras una apuesta de turn. En el resto de situaciones sigue Calibrada.

Si P es el pozo actual, C lo que falta para pagar y R = C + (P+C)/2, el nuevo compromiso adicional R incluye medio pozo después de pagar. Solo se usa si es legal y deja fichas por detrás. Con probabilidad de abandono f, se compara f − (1−f)R/P con cero si la alternativa era abandonar o con el valor estimado de pasar, acotado por abajo en cero. Se exige ventaja estrictamente positiva. Un farol de medio pozo sin apuesta previa requiere más de un tercio de abandonos incluso si pasar no vale nada.

La regla de selección modela como pérdida de R toda resistencia. Es una aproximación. Tras el pago o resubida real el saldo puede ser mayor o menor. La métrica decisiva es el saldo de sesiones completas. Los campos de respuesta por contexto pueden incluir dos decisiones de una mano y no se suman como si fueran manos independientes. El análisis de manos con intervención agrupa por información posterior a la asignación y no identifica por sí solo la causa del cambio.

## Controles de la comparación

El [protocolo](PROTOCOL.md) fijó antes del ensayo dos lotes con un único contraste de 40 bloques. Cada bloque G5 contiene 125 barajas jugadas por ambos lados por cada versión con procesos independientes. HoldemBot y Final tienen 50 bloques de 100 barajas invertidas por versión. Los intervalos bilaterales t al 95 % se calculan sobre diferencias de bloque completas. Las tablas auxiliares son exploratorias, sin corrección por multiplicidad. Se mantienen todos los bloques, incluso los que muestran diferencias en el historial antes de la primera intervención.

G5 corresponde a cc51e81ceaf3e61887e84cabdc94f9be9b5792d8 con el [adaptador del proyecto](../../scripts/g5_build.sh), sin tablas externas de apertura. Las comparaciones son con esa instalación. El modelo ha visto datos de los mismos tres tipos de oponente durante desarrollo. Nuevas barajas no equivalen a rivales inéditos. No hubo ensayo nuevo contra Slumbot ni contra personas.

## Ejecuciones y reproducción

Todas las simulaciones se ejecutaron en GitHub Actions. Cada trabajo tuvo un límite de 20 minutos. El primer intento de evaluación falló al reutilizar el nombre de una variable numérica heredada como registro de acciones. Se separaron los campos y se repitieron los cuatro grupos sin cambiar el modelo ni el reparto de semillas.

| Fase | Commit | GitHub Actions |
|---|---|---|
| Datos previos | 756b73ee | [Historial](https://github.com/ProjectGenesisAssets2/genesis-equipment-assets/actions/runs/53296080076) |
| Entrenamiento | 5a6dfe86 | [Ajuste y diagnóstico](https://github.com/ProjectGenesisAssets2/genesis-equipment-assets/actions/runs/53296254633) |
| Modelo y protocolo | 7911caee | [Commit](https://github.com/ProjectGenesisAssets2/genesis-equipment-assets/commit/7911caee229bfca5180b683ab374e2fcc4d66d24) |
| Evaluación corregida | 4975feac | [G5 1](https://github.com/ProjectGenesisAssets2/genesis-equipment-assets/actions/runs/53296595847) · [G5 2](https://github.com/ProjectGenesisAssets2/genesis-equipment-assets/actions/runs/53296595839) · [Transferencia y regresión](https://github.com/ProjectGenesisAssets2/genesis-equipment-assets/actions/runs/53296595898) · [Sintéticos](https://github.com/ProjectGenesisAssets2/genesis-equipment-assets/actions/runs/53296595860) |
| Verificación | b3f87845 | [Análisis](https://github.com/ProjectGenesisAssets2/genesis-equipment-assets/actions/runs/53299383386) · [CSV y JSON con retención limitada](https://github.com/ProjectGenesisAssets2/genesis-equipment-assets/actions/runs/53299383386/artifacts/18466073514) |
| Archivo | 819d9c9a | [Reconstrucción independiente del almacenamiento de Actions](https://github.com/ProjectGenesisAssets2/genesis-equipment-assets/actions/runs/53299505873) |

Se guardaron las [huellas](inputs.json), el modelo, los resúmenes, los bloques y las 20.000 manos de G5 con ambas versiones como CSV comprimido en JSON en la rama. Desde un directorio limpio de Actions con las dependencias del [workflow de reconstrucción](../../.github/workflows/pressure-replay.yml), ejecutar `python scripts/pressure_verify.py --archive`. Reconstruye la información pública y contrasta las estadísticas con los archivos versionados. Para entrenar otra vez se necesitan los CSV de control de HoldemBot y Final de la ejecución 53291326954 o su regeneración con las semillas originales. Los archivos de Actions tienen caducidad. Los enlaces de los workflows de agregación usan identificadores concretos que deben apuntar a los nuevos lotes al repetir el experimento. Los motores de rivales externos pueden no ser deterministas aun fijando las semillas.
