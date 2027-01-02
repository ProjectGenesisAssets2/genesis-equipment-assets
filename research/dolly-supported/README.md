# Dolly · Presión con evidencia adicional para resubir

**Candidata experimental recomendada para la siguiente evaluación.** Superó a Calibrada contra G5 en 17 de 20 bloques, con una diferencia media de +69,36 BB/100 e IC 95 % de +26,22 a +112,51. También mejoró el saldo relativo contra HoldemBot, con una estimación menos precisa. No se demuestra ventaja frente a Final ni mejora integral de 2 a 10 jugadores. No se ha integrado en producción.

[Protocolo](PROTOCOL.md) · [Nueva política](../../scripts/supported_policy.py) · [Política compartida](../../scripts/pressure_policy.py) · [Modelo](../dolly-pressure/model.json) · [Verificador](../../scripts/supported_verify.py) · [Bloques](blocks.csv) · [Configuraciones](synthetic.csv)

## Cambio tras la primera prueba

En el [ensayo anterior](../dolly-pressure/README.md) se ganó en ambos lotes de G5, pero hubo una regresión de −16,82 BB/100 contra HoldemBot. Los dos ensayos comparan cada variante con Calibrada usando diferentes semillas. No identifican la diferencia causal entre variantes. La columna pressure en los CSV y JSON de esta carpeta corresponde a la versión corregida Supported. No deben unirse los historiales de las dos candidatas para estimar una sola tasa.

Se mantiene la presión de medio pozo en turn y river. Cuando el modelo quiere resubir en vez de abandonar, se examinan las respuestas del rival a las subidas de Dolly sobre apuestas previas de esa calle en las últimas 48 manos terminadas. Con F retiradas en N respuestas se usa una distribución Beta(1+F, 1+N−F). La media menos una desviación típica debe superar R/(P+R), con P igual al pozo presente y R al importe adicional. Así se exige más evidencia cuando hay pocas observaciones. La regla de incertidumbre es una decisión de diseño. No garantiza una probabilidad mínima de éxito. Se agrupan calles y tamaños por escasez de observaciones. El filtro no se aplica a la primera apuesta de Dolly en una calle sin apuestas rivales.

## Resultados

Todas las tasas se expresan en BB/100. Se usaron IC bilaterales t al 95 % para las diferencias emparejadas por bloque. Cada bloque invierte los asientos y contiene 125 barajas contra G5 o 100 frente a cada rival adicional. Las pruebas secundarias son nominales, sin corrección por comparaciones múltiples.

| Rival | Manos por versión | Calibrada | Candidata | Diferencia e IC 95 % |
|---|---:|---:|---:|---:|
| [G5](g5.json) | 5.000 | −13,17 | +56,19 | +69,36 [+26,22, +112,51] |
| [HoldemBot](holdem.json) | 10.000 | −3,84 | +5,31 | +9,15 [+0,23, +18,07] |
| [Final](final.json) | 10.000 | +54,14 | +52,43 | −1,71 [−5,08, +1,67] |

El IC del rendimiento absoluto de la candidata fue [+16,23, +96,15] contra G5 y [−26,23, +36,86] contra HoldemBot. El intervalo relativo frente a HoldemBot apenas excluye el cero. No se ha demostrado una tasa ganadora absoluta contra este rival. Los tres grupos registraron cero divergencias de apuestas anteriores a la primera intervención por sesión. Se usaron todas las semillas del [protocolo](PROTOCOL.md).

| Indicador contra G5 | Calibrada | Candidata |
|---|---:|---:|
| Saldo neto en BB | −658,66 | +2.809,45 |
| Ganancias brutas en BB | 14.867,57 | 17.019,08 |
| Pérdidas brutas en BB | 15.526,23 | 14.209,63 |
| Pérdidas de 30 BB o más | 68 | 79 |
| Stacks de 200 BB perdidos | 6 | 5 |
| Decisiones | 13.189 | 12.798 |

Las ganancias brutas subieron 2.151,51 BB y las pérdidas brutas bajaron 1.316,60 BB. La ventaja de 3.468,11 BB se descompone en 3.324,95 BB en las 624 manos con intervención y 143,16 BB en las otras 4.376. La segunda contribución es incierta [+2,86 BB/100 con IC −42,79 a +48,52]. Dividir por intervención es descriptivo, porque una decisión puede cambiar el historial de las siguientes manos.

G5 se retiró en 479 de 642 iniciativas nuevas (74,61 %). Las retiradas pasaron del 74,92 % en la primera parte de las sesiones al 74,30 % en la segunda. En el turn tras un pase de G5 fueron 187 de 221. Cuando Dolly abrió las apuestas del turn fueron solo 67 de 125 y hubo 51 resubidas rivales. La posición y la historia importan. El filtro descartó 202 resubidas propuestas contra G5 y 313 contra HoldemBot.

## Regresiones pendientes

- Contra HoldemBot las pérdidas de al menos 30 BB subieron de 132 a 163, con 20 stacks perdidos por versión. De 19 resubidas adicionales en river solo una produjo un abandono. De esas 19 decisiones, 14 recibieron otra subida. El saldo frente al abandono inmediato fue −736 BB. Persisten fallos al estimar esa acción, incluso con el filtro.
- Frente a Final se perdieron 167 pozos de al menos 30 BB en lugar de 164. Se perdieron 29 stacks en cada versión. El saldo relativo fue −170,50 BB. Solo hubo 81 decisiones nuevas.
- En el [panel sintético](synthetic.json) de 18.000 manos por versión la diferencia fue −0,27 BB/100 [−0,65, +0,11]. Hubo 11 cambios en heads-up, dos contra rivales estables y nueve contra cambiantes. Se verificó la conservación del comportamiento en las mesas de 3 a 10 y [1.152 casos de regresión](checks.json). La conclusión se limita al dominio supervisado de dos jugadores y 200 BB.
- Los tres adversarios ya estaban representados en el conjunto de desarrollo. Hay evidencia en barajas nuevas, sin demostración ante rivales inéditos. No se volvió a jugar contra Slumbot. Tampoco se midieron torneos con eliminación o incentivos de premios.

## Reproducibilidad

El código se deriva de 95e77a6c, la auditoría de cae6d354 y los historiales archivados de bdab565d. Los CSV de G5 se conservan comprimidos en JSON. La [reconstrucción](../../.github/workflows/supported-replay.yml) lee esos datos y reproduce las decisiones registradas de presión a partir de cartas visibles, importes e historial público. Verifica los saldos, los resúmenes y las diferencias por bloque. La reconstrucción vuelve a analizar las manos registradas, no vuelve a jugar contra el rival.

- [Partidas contra G5](https://github.com/ProjectGenesisAssets2/genesis-equipment-assets/actions/runs/53299583692)
- [HoldemBot, Final y regresiones](https://github.com/ProjectGenesisAssets2/genesis-equipment-assets/actions/runs/53299583719)
- [Rivales sintéticos de 2 a 10 jugadores](https://github.com/ProjectGenesisAssets2/genesis-equipment-assets/actions/runs/53299583615)
- [Auditoría completa](https://github.com/ProjectGenesisAssets2/genesis-equipment-assets/actions/runs/53301126788) y [CSV y JSON de Actions con retención limitada](https://github.com/ProjectGenesisAssets2/genesis-equipment-assets/actions/runs/53301126788/artifacts/18466263441)
- [Reconstrucción de los historiales archivados](https://github.com/ProjectGenesisAssets2/genesis-equipment-assets/actions/runs/53301216556)
