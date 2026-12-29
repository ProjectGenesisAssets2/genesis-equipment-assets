# Dolly 2.0 · evaluación independiente

**Candidata experimental recomendada para seguir midiendo: Downside.** Es el mismo estimador de ventaja que EV con una penalización por pérdidas durante el entrenamiento. En la réplica independiente superó a 076 en los dos regímenes sintéticos y ante un rival de diseño distinto. Superó a Final en la prueba de HoldemBot con asientos invertidos. La validación contra Slumbot queda abierta. Ningún candidato fue aprobado, integrado ni desplegado.

[Auditoría de arquitectura e historia](AUDIT.md) · [Protocolo de prueba](PROTOCOL.md) · [Hipótesis de riesgo](DOWNSIDE.md)

## Réplica con los dos objetivos congelados

Resultados en BB/100. El último campo es la diferencia emparejada de Downside menos 076 y su IC aproximado del 95 %. Las dos primeras filas desglosan la tercera. HoldemBot se midió en 5.000 mazos por ambos asientos. No se evaluó la versión contextual en esa prueba.

| Rivales | Manos por política | 076 | Final | Contextual | EV | Downside | Diferencia e IC |
|---|---:|---:|---:|---:|---:|---:|---:|
| Estables | 27000 | 623,22 | 379,13 | 376,85 | 949,78 | 684,88 | 61,65 [9,01 a 114,30] |
| Cambiantes | 27000 | 484,03 | 268,08 | 267,22 | 710,09 | 594,18 | 110,15 [68,53 a 151,78] |
| Primaria | 54000 | 553,62 | 323,60 | 322,04 | 829,93 | 639,53 | 85,90 [52,60 a 119,21] |
| Nuevo diseño | 27000 | 244,50 | 188,09 | 183,35 | 367,24 | 297,91 | 53,41 [23,53 a 83,30] |
| HoldemBot | 10000 | -83,00 | 12,60 | — | -37,71 | 86,44 | 169,44 [120,60 a 218,29] |

En la prueba primaria Downside mejoró un 15,52 % frente a 076. La estimación frente a Final fue 315,93 [277,38 a 354,47] y frente a contextual 317,49 [279,35 a 355,64]. En HoldemBot la diferencia frente a Final fue 73,84 [22,57 a 125,12]. El rival externo se mantuvo congelado. Sus resultados pueden depender de esa versión concreta.

| Prueba | Política | Neto BB | Ganadas | Perdidas | Pérdidas ≥30 BB | Stacks perdidos | Subidas all-in registradas |
|---|---|---:|---:|---:|---:|---:|---:|
| Primaria | 076 | 298956,42 | 586216,92 | 287260,50 | 2056 | 2395 | 8488 |
| Primaria | Contextual | 173899,58 | 373864,58 | 199965,00 | 1356 | 870 | 2178 |
| Primaria | Downside | 345344,71 | 523153,71 | 177809,00 | 1172 | 1431 | 8399 |
| Primaria | Final | 174745,08 | 378365,08 | 203620,00 | 1392 | 885 | 2215 |
| Primaria | EV | 448163,25 | 929568,25 | 481405,00 | 3553 | 4324 | 15694 |
| Nuevo diseño | 076 | 66014,08 | 175253,58 | 109239,50 | 747 | 934 | 4397 |
| Nuevo diseño | Contextual | 49503,83 | 124159,33 | 74655,50 | 506 | 391 | 708 |
| Nuevo diseño | Downside | 80435,83 | 170802,83 | 90367,00 | 588 | 702 | 4916 |
| Nuevo diseño | Final | 50783,33 | 125108,83 | 74325,50 | 497 | 426 | 730 |
| Nuevo diseño | EV | 99153,67 | 274713,67 | 175560,00 | 1256 | 1597 | 8478 |
| HoldemBot | 076 | -8300,50 | 45781,00 | 54081,50 | 319 | 56 | 0 |
| HoldemBot | Downside | 8644,00 | 37141,00 | 28497,00 | 91 | 57 | 1221 |
| HoldemBot | Final | 1259,50 | 45130,00 | 43870,50 | 145 | 54 | 0 |
| HoldemBot | EV | -3771,00 | 56146,00 | 59917,00 | 269 | 191 | 2345 |

Los stacks incluyen mesas de 20 BB. Perder un stack corto no siempre es perder ≥30 BB. Los all-in de los paneles sintéticos cuentan la casilla 3. En HoldemBot se cuenta el importe real. La primera métrica puede omitir subidas redimensionadas de los controles. Downside cambió 13.590 de 132.204 decisiones en la prueba primaria y 6.238 de 30.757 frente a HoldemBot. La intervención mide diferencias con su propuesta 076, no con Final.

## Qué salió mal y qué cambió

La primera prueba dio 829,47 BB/100 con EV contra 571,86 de 076. Diferencia 257,61 [212,25 a 302,97]. En los 27.000 repartos con el rival nuevo la diferencia fue 79,51 [39,37 a 119,66]. EV perdió 4.227 stacks frente a 2.356 de 076 en la prueba primaria. Frente a HoldemBot rindió −12,54 frente a +8,42 de Final, con diferencia -20,96 [-112,29 a 70,37] y 201 stacks perdidos frente a 65. Se rechazó como mejora integral.

Se cambió una sola función objetivo, sin nuevos perfiles ni entrenamiento con manos de HoldemBot. Los resultados de la segunda campaña siempre usan BB reales del simulador. En la réplica Downside sacrificó 190,40 BB/100 frente a EV, reduciendo las pérdidas de stack de 4.324 a 1.431. Frente a Final perdió 546 stacks adicionales. En HoldemBot la diferencia de Downside respecto de EV fue 124,15 [49,88 a 198,42] BB/100 y -1,34 [-1,61 a -1,07] stacks perdidos por 100. Los 57 stacks perdidos frente a 54 de Final no permiten afirmar que el riesgo extremo sea menor que el de Final.

En la prueba de sensibilidad, al recortar cada resultado a ±20 BB, la diferencia primaria sobre 076 se reduce a −16,56 en el primer ensayo de EV y a +33,15 en la réplica de Downside. Si se eliminan unilateralmente las mejores diferencias del 1 % de los repartos, los valores son −32,41 y −123,06 respectivamente. Este último recorte introduce sesgo deliberado para medir la dependencia de resultados extremos. Los datos revelan sensibilidad al tamaño del pozo y a las estrategias rivales. La evidencia no cuantifica por sí sola el sobreajuste a todos los oponentes posibles.

## Los 27 paneles de la réplica

Cada celda muestra Downside menos 076 en BB/100 con IC del 95 %. Hubo 10 diferencias puntuales negativas. Cada panel incluye 12 bloques de 250. La multiplicidad limita las conclusiones por celda.

| Asientos | Estable | Cambiante | Nuevo diseño |
|---:|---:|---:|---:|
| 2 | 611,68 [475,84 a 747,53] | 513,27 [392,89 a 633,64] | 314,23 [216,89 a 411,57] |
| 3 | -21,73 [-156,59 a 113,13] | -89,68 [-199,19 a 19,84] | 80,50 [-5,76 a 166,76] |
| 4 | 27,53 [-87,34 a 142,41] | -21,74 [-152,91 a 109,43] | -8,38 [-87,24 a 70,49] |
| 5 | -99,88 [-214,13 a 14,38] | 12,70 [-126,17 a 151,57] | 56,84 [-31,15 a 144,83] |
| 6 | -166,19 [-375,76 a 43,38] | 58,50 [-76,48 a 193,48] | -90,50 [-157,97 a -23,03] |
| 7 | -86,34 [-331,92 a 159,25] | 179,89 [-1,84 a 361,62] | 95,74 [-25,11 a 216,58] |
| 8 | 223,95 [8,69 a 439,21] | 135,65 [44,71 a 226,60] | -13,25 [-126,66 a 100,15] |
| 9 | -13,58 [-172,09 a 144,92] | 80,01 [-121,38 a 281,39] | 22,28 [-96,52 a 141,09] |
| 10 | 79,44 [-109,69 a 268,57] | 122,79 [31,10 a 214,48] | 23,26 [-85,05 a 131,56] |

## Evidencia y reproducción

| Etapa | Commit | GitHub Actions |
|---|---|---|
| Inventario | [5b9b9dba40fc](https://github.com/ProjectGenesisAssets2/genesis-equipment-assets/commit/5b9b9dba40fca5baaf995c53f499addeb1d43c25) | [52598851149](https://github.com/ProjectGenesisAssets2/genesis-equipment-assets/actions/runs/52598851149) |
| Generación | [8c44b6b21b66](https://github.com/ProjectGenesisAssets2/genesis-equipment-assets/commit/8c44b6b21b668d77b9f14837dd7e8c285a221ef4) | [52599044044](https://github.com/ProjectGenesisAssets2/genesis-equipment-assets/actions/runs/52599044044) |
| Ajuste EV | [4814ed15cfc3](https://github.com/ProjectGenesisAssets2/genesis-equipment-assets/commit/4814ed15cfc3ae2f0a17b7f2129253067ed11710) | [52599419426](https://github.com/ProjectGenesisAssets2/genesis-equipment-assets/actions/runs/52599419426) |
| Prueba EV | [fb713b2686c2](https://github.com/ProjectGenesisAssets2/genesis-equipment-assets/commit/fb713b2686c2bf0f983e850e5de584ba81788353) | [52599763669](https://github.com/ProjectGenesisAssets2/genesis-equipment-assets/actions/runs/52599763669) |
| Ajuste Downside | [6ca619d4eb91](https://github.com/ProjectGenesisAssets2/genesis-equipment-assets/commit/6ca619d4eb917bed5dd06576a2da9bfd6d22f5fa) | [52600239268](https://github.com/ProjectGenesisAssets2/genesis-equipment-assets/actions/runs/52600239268) |
| Réplica | [5c237e552466](https://github.com/ProjectGenesisAssets2/genesis-equipment-assets/commit/5c237e5524660fa7208b228e8d6826105f7853c4) | [52600442115](https://github.com/ProjectGenesisAssets2/genesis-equipment-assets/actions/runs/52600442115) |
| Slumbot EV | [6a8511422fce](https://github.com/ProjectGenesisAssets2/genesis-equipment-assets/commit/6a8511422fce9d7ea85cad012499e10b9258882e) | [52599889120](https://github.com/ProjectGenesisAssets2/genesis-equipment-assets/actions/runs/52599889120) |
| Slumbot Downside | [aae70cb627b6](https://github.com/ProjectGenesisAssets2/genesis-equipment-assets/commit/aae70cb627b60ca00ed8eca07dc766b656a116fa) | [52600904444](https://github.com/ProjectGenesisAssets2/genesis-equipment-assets/actions/runs/52600904444) |

* [Primera prueba CSV](ev/results.csv) · [JSON](ev/results.json) · [Sensibilidad](ev/tails.json). La clave ev designa EV.
* [Réplica CSV](downside/results.csv) · [JSON](downside/results.json) · [Sensibilidad](downside/tails.json). La clave ev designa Downside y original designa EV. Paneles 0–8 estables, 9–17 cambiantes, 18–26 nuevos, ordenados por número de plazas de 2 a 10.
* [Código](../../scripts) · [Modelo EV](../../ev-model.json) · [Modelo Downside](../../ev-downside.json). SHA-256 de EV `ea4d80ece3d462cc2265d1da329f5b2fd37c8c5ca2550131a80adb175ccd12e9` y de Downside `585fca6ccdbe7cb51805d87775fde0c50d22d9149fdd5449dba917af5d0a70b5`.
* El workflow dolly-ev.yml de cada commit conserva sus versiones y matrices. El commit de réplica incluye ambos JSON. Para repetir el ensayo sintético desde Actions se puede volver a ejecutar la réplica, sin tocar la publicación. Para regenerar etiquetas, ejecutar ev_generate.py en los 18 índices SHARD del commit de generación. Reunir train-0.json a train-17.json y ajustar con ev_fit.py o ev_fit_downside.py en carpetas separadas. Ambos exportan ev-model.json. Para la segunda versión renombrarlo a ev-downside.json y comprobar la huella correspondiente. Los workflows de ajuste apuntan a los artefactos originales, sujetos a retención. Usar los nuevos identificadores al regenerarlos.
* Se usaron 40.500 manos de ajuste y 13.500 de desarrollo. Hubo 108.802 decisiones de ajuste. Primer ensayo de 324.000 manos sintéticas más 30.000 frente a HoldemBot. Réplica de 405.000 más 40.000. Son 799.000 trayectorias evaluadas, no 799.000 mazos independientes. En cada campaña se verificaron las huellas de los 37 archivos de paneles y HoldemBot. La recomputación de los agregados difirió del informe de Actions en menos de 0,000000002 por redondeo.
* La integridad se comprueba con pruebas de regresión, legalidad y reapertura, igualdad de mazos, ciclo de vida, repetición determinista, balances de OpenSpiel y liquidación por capas. La semilla cambia entre ajuste, pruebas, regresiones y réplica. Las pruebas de robustez se recalculan con ev_tail.py junto a los 27 CSV.
* Slumbot es anónimo y secuencial. Objetivo de 100 sesiones por modelo, replay completo y contraste independiente con el histórico. Cada trabajo tiene tope de 20 minutos. La segunda campaña exige el éxito de la primera. Consultar ev-external-report en las ejecuciones. No inferir resultados de sesiones incompletas.
