# Dolly 074 · Decisiones tras el flop con tres o más jugadores activos

Rama experimental derivada de 073. RC040 sigue en Fernandito. Todas las cifras son de simulación con fichas virtuales. No se enfrentó a Slumbot ni a HoldemBot en esta prueba.

## Qué aprendió

En 200.000 repartos se encontraron 85.312 decisiones con alternativas en flop, 39.647 en turn y 22.417 en river. Se jugaron 189.388 continuaciones alternativas desde la misma secuencia previa y con la misma semilla de reparto. Una mano puede aportar varias decisiones. Sus retornos no se suman como ganancias independientes.

Se mantuvo el preflop de 073. Con tres o más participantes sin retirarse, incluidos quienes ya están all-in, se permite un solo cambio por mano. Se examina la primera oportunidad de cada calle con y sin apuesta pendiente. Las dos reglas seleccionadas convierten un pago en retiro ante apuesta cuando la equity estimada del pozo principal está entre 12 % inclusive y 25 % exclusivo, en flop o turn. No habilitan nuevos all-ins directos. La estimación usa 64 muestras de rangos aproximados según acciones públicas. La regla no distingue precios de pago dentro de la franja y puede descartar pagos baratos rentables.

| Calle | Casos de entrenamiento | Diferencia media en BB por decisión | Diferencia con tope |
|---|---:|---:|---:|
| Flop | 1.441 | +1,76 | +3,41 |
| Turn | 661 | +4,75 | +2,94 |

Se ensayaron 177 combinaciones de situación y acción. Se exigieron 150 ejemplos, 30 bloques, media bruta positiva, mejora con tope en al menos tres tamaños con diez casos y media con tope superior a 3,2 errores estándar agrupados por bloques de 250. Es un filtro exploratorio. Por ejemplo, entre 25 % y 45 % en flop el retiro perdía 4,42 BB por decisión en bruto aunque ganara 2,18 con tope. Se descartó.

## Validación independiente

Cada una de las tres versiones jugó los mismos 180.000 repartos. Hubo 10.000 por tamaño y régimen. Los perfiles sintéticos estables conservan su estilo durante 250 manos. Los cambiantes modifican el estilo cada 125 manos. Las identidades se renuevan cada 250. Los stacks son de 20, 50, 100 o 200 BB, también combinados. OpenSpiel usa fold, check/call, apuesta de pozo o all-in. Se comprueban acciones legales, conservación de fichas, pagos por capas y restauración de memoria cada 100 manos.

Diferencias de 074 en BB por 100 manos. Los intervalos aproximados del 95 % usan bloques de 250 manos y no se ajustan por comparaciones múltiples. El tope limita cada retorno a ±20 BB antes de restar. La última columna elimina el 0,1 % de repartos con mayor diferencia favorable frente a 073, una prueba de sensibilidad deliberadamente adversa.

| Rivales | Plazas | Manos | Contra 073 | Contra RC040 | Contra 073 con tope | Sin mejores diferencias |
|---|---|---:|---:|---:|---:|---:|
| Estables | 2 | 10000 | 0,00 [0,00 a 0,00] | -0,07 [-0,20 a 0,06] | 0,00 [0,00 a 0,00] | 0,00 |
| Cambiantes | 2 | 10000 | 0,00 [0,00 a 0,00] | 0,52 [-0,27 a 1,30] | 0,00 [0,00 a 0,00] | 0,00 |
| Estables | 3 | 10000 | -0,73 [-6,76 a 5,30] | 3,13 [-3,96 a 10,23] | 0,81 [-0,91 a 2,53] | -4,03 |
| Estables | 3-10 | 80000 | 1,42 [-4,24 a 7,07] | 32,92 [22,58 a 43,26] | 2,81 [1,64 a 3,98] | -10,77 |
| Cambiantes | 3 | 10000 | 2,29 [-3,04 a 7,62] | 3,90 [-2,75 a 10,54] | 0,71 [-0,51 a 1,93] | -1,44 |
| Cambiantes | 3-10 | 80000 | 6,48 [2,19 a 10,78] | 32,63 [24,19 a 41,07] | 3,50 [2,54 a 4,45] | -4,08 |
| Estables | 4 | 10000 | 1,23 [-5,73 a 8,19] | 102,52 [59,58 a 145,45] | 0,36 [-1,74 a 2,47] | -6,88 |
| Cambiantes | 4 | 10000 | 4,95 [-2,73 a 12,64] | 99,66 [64,51 a 134,81] | 2,48 [0,66 a 4,31] | -1,45 |
| Estables | 5 | 10000 | 10,88 [-3,06 a 24,81] | 29,36 [13,58 a 45,14] | 3,04 [0,45 a 5,63] | -3,70 |
| Cambiantes | 5 | 10000 | 5,08 [-6,97 a 17,12] | 28,14 [9,60 a 46,67] | 3,69 [0,62 a 6,75] | -6,09 |
| Estables | 6 | 10000 | 6,39 [-6,96 a 19,74] | 48,33 [14,61 a 82,05] | 5,90 [1,96 a 9,84] | -4,76 |
| Estables | 6-10 | 50000 | -0,01 [-8,42 a 8,40] | 25,67 [12,80 a 38,53] | 3,65 [1,96 a 5,35] | -13,07 |
| Cambiantes | 6 | 10000 | -1,09 [-18,76 a 16,57] | 26,82 [-0,03 a 53,67] | 3,41 [-0,34 a 7,17] | -13,18 |
| Cambiantes | 6-10 | 50000 | 7,91 [1,74 a 14,08] | 25,87 [16,06 a 35,68] | 4,22 [2,91 a 5,53] | -3,53 |
| Estables | 7 | 10000 | 7,84 [-15,11 a 30,79] | 49,40 [13,90 a 84,89] | 4,44 [0,12 a 8,76] | -6,39 |
| Cambiantes | 7 | 10000 | 14,61 [1,97 a 27,24] | 31,36 [6,30 a 56,42] | 5,86 [3,18 a 8,54] | 3,50 |
| Estables | 8 | 10000 | -2,40 [-15,98 a 11,19] | 13,44 [-7,34 a 34,23] | 2,15 [-1,09 a 5,40] | -11,42 |
| Cambiantes | 8 | 10000 | 10,21 [-3,82 a 24,23] | 33,05 [12,69 a 53,42] | 2,96 [1,00 a 4,92] | -2,35 |
| Estables | 9 | 10000 | -0,69 [-23,30 a 21,91] | 28,76 [2,57 a 54,94] | 4,80 [0,96 a 8,64] | -15,66 |
| Cambiantes | 9 | 10000 | 3,10 [-9,94 a 16,14] | 14,47 [-4,06 a 32,99] | 3,52 [0,78 a 6,27] | -5,91 |
| Estables | 10 | 10000 | -11,19 [-30,68 a 8,31] | -11,59 [-32,36 a 9,19] | 0,98 [-2,54 a 4,50] | -25,17 |
| Cambiantes | 10 | 10000 | 12,72 [2,05 a 23,40] | 23,66 [5,60 a 41,71] | 5,34 [2,11 a 8,57] | 0,66 |

## De dónde viene la diferencia frente a 073

Un ahorro positivo indica menos pérdidas. Una variación negativa en cobros indica que se dejaron de ganar fichas en manos ganadoras. Se cuentan también efectos posteriores sobre la memoria.

| Perfiles de 3 a 10 plazas | Retiros en flop | Retiros en turn | Ahorro en pérdidas BB/100 | Variación en cobros BB/100 |
|---|---:|---:|---:|---:|
| Estables | 562 | 236 | 21,69 | -20,27 |
| Cambiantes | 457 | 194 | 16,86 | -10,38 |

## Evidencia

- [train074](https://github.com/ProjectGenesisAssets2/genesis-equipment-assets/actions/runs/51597052004)
- [fit074](https://github.com/ProjectGenesisAssets2/genesis-equipment-assets/actions/runs/51597552615)
- [valid074](https://github.com/ProjectGenesisAssets2/genesis-equipment-assets/actions/runs/51597654751)
- [report074](https://github.com/ProjectGenesisAssets2/genesis-equipment-assets/actions/runs/51598171632)

El archivo [validation074.json](validation074.json) conserva métricas y parámetros. En scores, cada vector contiene casos, bloques, tamaños favorables, media bruta, media con tope, error agrupado y límite inferior de selección. Para reproducir, usar los scripts homónimos en scripts con las versiones de dependencias y SHARD de los flujos. Los flujos de agregación requieren sustituir el identificador del entrenamiento o validación si se vuelven a ejecutar. Los artefactos de cada tanda están sujetos a la retención de GitHub Actions.

## Decisión

Mantener 074 como candidata experimental. En mesas estables de 6 a 10 plazas el ahorro quedó prácticamente anulado por los cobros perdidos. Ante rivales cambiantes hubo una mejora agregada respecto de 073. Al excluir el 0,1 % más favorable el resultado cambia de signo en ambos regímenes. Conviene entrenar explícitamente el precio del pago antes de reemplazar la política.
