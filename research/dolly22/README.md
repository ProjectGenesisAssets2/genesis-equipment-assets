# Dolly 2.2 · Dónde pierde fichas Dolly frente a G5

**Se descarta ampliar los faroles a 18 BB. Se conserva Calibrada como control.** La candidata redujo la frecuencia de resubidas de G5, pero perdió 1.216,68 BB de rendimiento frente al control en los mismos 5.000 asientos y repartos. El resultado principal fue −24,33 BB/100, IC 95 % de −45,21 a −3,46. Ganó la comparación en 8 bloques, empató en 1 y perdió en 11. Ninguna tasa absoluta prueba que Dolly supere a G5.

## Qué se midió

[Protocolo congelado](PROTOCOL.md) · [Implementación](../../scripts/dolly22.py) · [Control](../../scripts/dolly_policy.py) · [Verificador](../../scripts/d22_verify.py)

El precio elegido a partir de Calibrada aparece en dos archivos históricos. En [ACPC](../dolly-acpc/paired-g5.csv) G5 abandonó 43 de 46 veces ante la secuencia 2, 6 y 18 BB. En [Calibrada](../dolly-confirm/g5.csv) fueron 44 de 48. Las apuestas originales estaban seleccionadas por las cartas y la política. Para probar si la oportunidad se extendía a manos débiles, se modificaron solo abandonos originales y se estimó la reacción con el historial público de cada sesión. El rival queda identificado únicamente para separar historiales. No hay cartas privadas del rival en la política.

Los 2.500 repartos nuevos se jugaron por ambos lados con cada candidata en 20 bloques independientes. Cada sesión tiene 125 manos. Todos los intervalos principales usan t de Student bilateral del 95 % sobre rendimientos por bloque o diferencias por bloque. Las demás desagregaciones son exploratorias. Los importes son BB y las tasas son BB por 100 manos.

| G5 | Calibrada | Variante 2.2 |
|---|---:|---:|
| Neto | +1.670,17 | +453,49 |
| Ganancias brutas | 16.222,33 | 15.342,41 |
| Pérdidas brutas | 14.552,16 | 14.888,92 |
| Tasa | +33,40 | +9,07 |
| IC del 95 % | −20,36 a +87,17 | −40,42 a +58,56 |
| Pérdidas de al menos 30 BB | 51 | 57 |
| Stacks perdidos | 6 | 7 |
| Neto en botón | +722,23 | +279,79 |
| Neto en ciega grande | +947,94 | +173,70 |
| Decisiones | 12.862 | 12.901 |
| Cambios en la primera decisión posflop | 850 | 947 |
| Faroles nuevos | 0 | 52 |

## Qué pasó con la presión

G5 resubió 689 de 2.254 aperturas a 2 BB frente al control y 349 de 2.254 ante la candidata. La diferencia media por bloque fue −15,05 puntos porcentuales, IC 95 % de −20,98 a −9,12. En las manos posteriores a la primera intervención de cada sesión hubo 463 frente a 123 resubidas sobre 1.159 aperturas por versión. La composición de las manos en las que G5 sigue resubiendo puede cambiar.

De 149 oportunidades, la candidata cambió 52 abandonos a una apuesta de 18 BB. G5 abandonó 28 veces, pagó 14 y volvió a subir 10. El 53,85 % de abandono quedó por debajo del 66,67 % que presupone ganar 8 BB o arriesgar 16 adicionales. Los 28 abandonos produjeron +168 BB netas y las 24 resistencias −488 BB. El resultado de −320 BB se compara con −104 BB al abandonar como hizo el control en esas 52 manos. El costo directo observado es 216 BB. Su IC por bloque expresado por 100 manos va de −15,91 a +7,27. La precisión del contraste primario proviene de medir las trayectorias completas.

La diferencia restante de −1.000,68 BB ocurrió en otras manos. En 669 manos con secuencias distintas no hubo farol nuevo en esa mano. La estrategia previa modifica la experiencia del oponente y el consumo de aleatoriedad. Hubo 5 divergencias incluso antes de la primera intervención, en los bloques 9 y 18. La causa exacta queda abierta. Los repartos y posiciones sí coinciden. Se incluyeron todos los bloques en el resultado principal. Al omitir solo esos dos como comprobación secundaria queda −23,39 BB/100 con IC de −45,21 a −1,57. No se atribuye toda la diferencia indirecta a una única causa.

## Dónde se repite la pérdida

| Resultado absoluto por mano de Calibrada | 5.000 previas, neto | 5.000 nuevas, neto |
|---|---:|---:|
| Menor que 5 BB | −1.291,28 | −1.165,10 |
| Desde 5 hasta menos de 10 BB | −1.774,44 | −1.787,70 |
| Desde 10 hasta menos de 30 BB | −1.026,43 | −156,34 |
| Desde 30 hasta menos de 100 BB | +590,62 | +2.214,91 |
| Desde 100 hasta menos de 200 BB | +468,39 | +2.764,40 |
| 200 BB | −600,00 | −200,00 |

El control pasó de −72,66 a +33,40 BB/100. El agregado descriptivo da −19,63 BB/100 en 10.000 manos, con distinta duración de sesión y semillas. El patrón de pérdidas pequeñas se repite. Clasificar por saldo final condiciona sobre el resultado. Una línea que pierde muchas apuestas pequeñas también puede ganar pozos grandes.

Después de abrir a 2 y pagar a 6, las 353 manos nuevas dejaron −625,62 BB. Retirarse en esa decisión habría costado 706 BB en esos mismos estados. El pago recuperó 80,38 BB frente a abandonar, sin modelar cambios futuros. En la evaluación previa había costado 679,16 BB adicionales. Esto desaconseja descartar todos esos pagos.

El [código de G5](https://github.com/Nemandza82/g5-poker-bot/blob/cc51e81ceaf3e61887e84cabdc94f9be9b5792d8/src/G5.Logic/BotGameState.cs#L424-L436) usa una subida del pozo preflop y dos tercios después. La tabla muestra las cinco secuencias más frecuentes ante una primera apuesta de G5 por calle en el control. Los IC descriptivos usan la razón de sumas, linealizada por bloque sin ajuste por multiplicidad.

| Situación | Apuesta de G5 / pozo | Abandonos | Frecuencia e IC 95 % |
|---|---:|---:|---:|
| Apertura a 2 pagada, flop | 2,66 / 4 | 317 de 660 | 48,03 % [44,45, 51,61] |
| Ambos completan o pasan, Dolly pasa en flop | 1,33 / 2 | 192 de 412 | 46,60 % [42,81, 50,39] |
| Apertura a 2 pagada, flop sin apuestas, turn | 2,66 / 4 | 149 de 327 | 45,57 % [40,35, 50,78] |
| G5 abre a 3, Dolly paga y pasa en flop | 4 / 6 | 119 de 268 | 44,40 % [38,97, 49,84] |
| Dolly abre a 2, paga a 6, flop | 8 / 12 | 119 de 210 | 56,67 % [47,56, 65,77] |

En la última secuencia, abandonar 119 veces dejó −714 BB ya invertidas. Las 64 veces que pagó terminaron con +125,06 BB y las 27 que subió con +103,34 BB. Las cartas seleccionan cada grupo. Un farol sin equity que arriesga 8 para ganar 12 necesita 40 % de abandonos si se rinde ante resistencia. Esa cuenta no identifica qué apuestas fueron faroles ni obliga a defender un porcentaje fijo. La hipótesis posterior es evaluar la primera respuesta ante 8 en 12 según cartas propias, mesa, rango y costo de turn y river, con continuaciones emparejadas y nuevas semillas. No se validó un cambio posflop.

## Transferencia y regresión

| Rival | Manos por versión | Calibrada | Variante | Delta e IC 95 % |
|---|---:|---:|---:|---:|
| HoldemBot | 10.000 | −26,91 | −29,41 | −2,50 [−5,52, +0,52] |
| Final | 10.000 | +72,41 | +72,41 | 0 [0, 0] |

Hubo 27 faroles nuevos frente a HoldemBot y ninguno ante Final. El empate con Final refleja la ausencia de intervenciones. Las 1.152 pruebas con 2 a 10 asientos incluyen 576 escenarios estables y 576 cambiantes. Se reprodujeron decisiones a partir del estado guardado y hubo equivalencia con el control fuera del dominio de dos jugadores a 200 BB en 1.074 casos. Son pruebas funcionales. No se midió una mejora de rendimiento multijugador.

## Reproducción y alcance

- [G5](https://github.com/ProjectGenesisAssets2/genesis-equipment-assets/actions/runs/53216047602) · [commit](https://github.com/ProjectGenesisAssets2/genesis-equipment-assets/commit/e50ad9479c96ebe91af29cfb1ba286587647ed99) · 20 trabajos. Se conservó el [adaptador de laboratorio](../../scripts/g5_build.sh), incluidas las tablas preflop externas desactivadas.
- [Transferencia y regresión](https://github.com/ProjectGenesisAssets2/genesis-equipment-assets/actions/runs/53216114889) · [commit](https://github.com/ProjectGenesisAssets2/genesis-equipment-assets/commit/61a70f53fd54a60d4d82023826a7d7fd14841ef6) · 29 trabajos.
- [Verificación](https://github.com/ProjectGenesisAssets2/genesis-equipment-assets/actions/runs/53217436948) · [commit](https://github.com/ProjectGenesisAssets2/genesis-equipment-assets/commit/a2808b66ddeee26f058b4ed08ec8aa5d455ed018). Los 49 ZIP originales se comprobaron con SHA-256. El trabajo de simulación más largo duró 609 segundos.
- [Fuentes](sources.json) · [Resumen](summary.json) · [120 bloques](blocks.csv) · [110 secuencias del control](pressure-calibrated.csv) · [116 de la candidata](pressure-d22.csv). Los CSV de manos incluyen los historiales de acciones contra G5, sin publicar cartas privadas adicionales.

Desde la raíz, con Python 3.11, NumPy 2.4.6 y SciPy 1.17.1, ejecutar `python scripts/d22_verify.py`. Con los ZIP originales guardados por nombre de artefacto, `python scripts/d22_verify.py --archives directorio` comprueba sus hashes y regenera la evidencia. Cada reparto se verifica mediante la huella de la baraja y cada saldo de G5 mediante la reconstrucción de los compromisos públicos. Se verifican los recuentos de decisiones, el orden de actualización del historial y la asignación de los faroles. Sin cambios en el despliegue ni nuevas partidas contra Slumbot.
