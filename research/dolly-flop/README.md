# Dolly contra G5 · Dos pruebas de defensa en el flop

**Decisión experimental. Mantener Calibrada.** Dos candidatas redujeron la pérdida observada contra G5, con intervalos que incluyen perjuicio. No se demostró una mejora integral. No se modificó la versión desplegada. Los resultados de las dos variantes no se suman.

| Contraste frente al control respectivo | BB/100 de ventaja | IC 95 % emparejado | Cambios |
|---|---:|---:|---:|
| [Defensa amplia](g5.json) | +13,34 | [−24,19, +50,87] | 75 |
| [Conservar pagos](confirmation.json) | +1,87 | [−21,26, +25,00] | 49 |

[Modelo congelado](model.json) · [Código de la defensa](../../scripts/flop_policy.py) · [Bloques del primer ensayo](blocks.csv) · [Bloques del segundo ensayo](confirmation-blocks.csv) · [Control de los dos archivos](https://github.com/ProjectGenesisAssets2/genesis-equipment-assets/actions/runs/53293762179)

## Primer ensayo frente a G5

| 5.000 manos por versión | Calibrada | Defensa amplia |
|---|---:|---:|
| Neto, BB | −2.141,97 | −1.475,00 |
| Ganancias brutas, BB | 14.704,11 | 15.388,40 |
| Pérdidas brutas, BB | 16.846,08 | 16.863,40 |
| BB/100 | −42,84 | −29,50 |
| IC 95 % | [−86,61, 0,93] | [−79,66, 20,66] |
| Pérdidas de 30 BB o más | 77 | 84 |
| Pérdidas de 200 BB | 9 | 8 |
| Decisiones | 13.150 | 13.198 |
| Veces ante 8 en 12 en la secuencia | 212 | 124 |
| Abandono / pago / subida | 111 / 58 / 43 | 17 / 4 / 103 |

Diferencia de +666,97 BB, equivalente a +13,34 BB/100 con IC95 [−24,19, +50,87]. Mejor saldo en 11 de 20 bloques. La caída del número de oportunidades impide comparar las tasas de abandono como si la distribución de cartas al decidir fuese idéntica. Se examinaron todas las sesiones. Hubo 596 historias de apuestas distintas, 30 antes de la primera intervención en los bloques 4, 5 y 14. La causa de esas divergencias sigue abierta. Excluyendo solo esos tres bloques como análisis de sensibilidad se obtiene +13,93 [−30,70, +58,56]. Se mantuvieron en el contraste principal.

**Las 75 subidas nuevas.** Cuando G5 abandonó (35) generaron +490 BB. Cuando pagó (14) dejaron −317,33 BB y cuando volvió a subir (26) dejaron −955,99 BB. Son saldos finales brutos de esas manos, agrupados a posteriori por respuesta. El saldo total de −783,32 BB no mide la pérdida atribuible al cambio. Frente al control en esos mismos repartos y posiciones, la diferencia fue −60,32 BB. Los +727,29 BB restantes del cambio agregado aparecieron en otras manos. No se pueden atribuir todos al aprendizaje de G5.

- De 45 abandonos transformados en subidas, el neto de −191,33 BB superó las −270 BB del abandono inmediato por 78,67 BB. Su contribución estimada fue +1,57 BB/100 [−8,88, +12,02].
- Los 30 pagos transformados en subidas terminaron en −591,99 BB. La continuación exacta del pago en el mismo estado del rival se desconoce. En 16 de esas manos G5 resistió y Dolly perdió las 16. Esta observación generó la [segunda hipótesis](CONFIRM.md). El resultado del segundo ensayo se contrasta por separado.

## Segundo ensayo frente a G5

Se limitó la corrección a abandonos y se congeló la política antes de volver a jugar. Se cambiaron las semillas de ambos agentes y las barajas. [Datos](confirmation.json) y [20 bloques](confirmation-blocks.csv).

| 5.000 manos por versión | Calibrada | Conserva pagos |
|---|---:|---:|
| Neto, BB | −2.207,58 | −2.114,02 |
| Ganancias brutas, BB | 14.716,23 | 15.416,89 |
| Pérdidas brutas, BB | 16.923,81 | 17.530,91 |
| BB/100 | −44,15 | −42,28 |
| IC 95 % | [−82,82, −5,49] | [−85,28, +0,72] |
| Pérdidas de 30 BB o más | 93 | 94 |
| Pérdidas de 200 BB | 7 | 9 |
| Decisiones | 13.070 | 13.153 |
| Veces ante 8 en 12 en la secuencia | 188 | 149 |
| Abandono / pago / subida | 108 / 52 / 28 | 25 / 51 / 73 |

La diferencia fue +1,87 BB/100 con IC95 [−21,26, +25,00] y con IC97,5 [−25,02, +28,76]. De 20 bloques ganó 12, empató uno y perdió siete. Se detectaron 13 divergencias de historial anteriores a la intervención en el bloque 11. Sin ese bloque da +1,67 [−22,80, +26,14]. No se lo excluyó del resultado principal.

Se reemplazaron 49 abandonos por 47 subidas y dos pagos. Las 49 manos dejaron +124,43 BB. El abandono en esos estados daba exactamente −294 BB, una diferencia de +418,43 BB. Frente a las manos emparejadas del control la diferencia también fue +418,43 BB. La contribución por 100 manos fue +8,37 [−0,46, +17,20]. Ninguna intervención terminó con una pérdida de al menos 30 BB. En las 4.951 manos restantes la diferencia fue −324,87 BB. El saldo final de +93,56 BB frente al control es compatible con ruido y con efectos indirectos del historial.

## Qué cambió en el juego de G5

El [desglose por secuencia](breakdown.json) muestra el cambio más consistente. En el primer ensayo, después de la misma línea preflop en 336 manos por versión, G5 apostó 8 en 12 en 212 ocasiones contra Calibrada y en 124 contra la primera defensa. En el segundo ensayo, en 272 manos por versión, pasó de 188 a 149. La diferencia en apuestas de ese tipo por 100 manos de la sesión fue −1,76 [−2,63, −0,89] y −0,78 [−1,19, −0,37], respectivamente. Es un diagnóstico exploratorio. Cambia la mezcla de manos que afrontan la apuesta y la de manos donde G5 pasa. No se sabe cuántos faroles evitó Dolly.

En las 272 manos del segundo ensayo que siguieron esa línea, la pérdida pasó de −1.088,45 a −753 BB. En el resto pasó de −1.119,13 a −1.361,02 BB. La mejora parcial se diluye al medir todo el juego. Forzar una sola situación para entrenar no incluye el valor de que G5 cambie su siguiente apuesta. Hace falta evaluar conjuntamente la rama donde G5 pasa, la respuesta a la resubida y los efectos sobre decisiones posteriores. Una estimación a nivel de sesión sería más costosa y necesitaría sesiones de entrenamiento separadas de la evaluación. No hay base para aumentar otra vez la agresión general.

## Cobertura externa y regresiones

| Rival | Manos por versión | Calibrada | Defensa amplia | Diferencia |
|---|---:|---:|---:|---:|
| HoldemBot PPO | 10.000 | −3,70 | −3,70 | 0,00 |
| Dolly Final | 10.000 | +68,21 | +68,21 | 0,00 |

Las tasas se expresan en BB/100. No se llegó ni una vez a la secuencia exacta en estos dos cruces. La ausencia de diferencias es una prueba de conservación del comportamiento fuera del caso tratado. No mide la calidad de la decisión nueva frente a otros rivales.

En el [panel sintético](synthetic.csv) hubo 18.000 repartos por versión en 18 configuraciones, con 8 sesiones de 125 manos por combinación de tamaño y régimen de rival. Se ponderaron por igual los 18 estratos. Se estimó la incertidumbre por sesión y se combinaron las varianzas con grados de libertad de Welch. Se empleó el saldo del motor con división fraccional de pozos. Se verificó por separado el reparto entero. Las tasas altas corresponden a estos rivales y profundidades de stacks.

| Versión | BB/100 | IC 95 % | Defensa amplia menos versión |
|---|---:|---:|---:|
| 076 | 571,86 | [494,12, 649,60] | +84,48 [28,67, 140,28] |
| Final | 329,98 | [276,16, 383,81] | +326,36 [258,07, 394,65] |
| Contextual | 331,15 | [278,44, 383,86] | +325,20 [257,04, 393,35] |
| Calibrada | 656,34 | [576,99, 735,69] | 0,00 |
| Defensa amplia | 656,34 | [576,99, 735,69] | 0,00 |

La ventaja sintética sobre 076 ya estaba en Calibrada. Se registraron cero cambios de la defensa nueva. Hay además 1.152 casos de regresión en nueve tamaños de mesa con repetición desde el mismo estado guardado. En 1.074 casos fuera del dominio supervisado se comprobó la equivalencia explícita con Calibrada. Las pruebas de transferencia y regresión corresponden al primer ensayo. La segunda variante solo puede modificar un subconjunto de los casos que modificaría la primera desde el mismo estado.

## Qué se probó

El [protocolo](PROTOCOL.md) se fijó antes de jugar. El punto de partida es [Calibrada](../../scripts/dolly_policy.py) sobre 7690e0dd40eff485619e752e3be9789759f2d410. La variante preflop 2.2 se descartó por un deterioro de 24,33 BB/100 [en su propia prueba](../dolly22/README.md). En aquella prueba, tras abrir a 2, pagar a 6 y recibir una apuesta de 8 sobre un pozo de 12, Calibrada abandonó 119 veces de 210. Si el rival nunca gana al recibir resistencia, el equilibrio de su apuesta es 8/(12+8) = 40 % de abandonos. Esa cuenta aislada no indica qué manos conviene continuar.

[Defense](../../scripts/flop_policy.py) solo revisa la primera respuesta en esa secuencia con dos jugadores y 200 BB iniciales. Usa las cartas propias, el flop y la historia pública de apuestas. La actuación previa de Calibrada ya incluye memoria de aperturas. No se consulta la identidad del rival para activar el cambio. Se conserva la política previa en las demás situaciones, incluidas las subidas originales, las decisiones posteriores, otros stacks y las mesas de 3 a 10. La corrección es local y su efecto puede propagarse por la memoria del rival y el uso de números aleatorios. No se ha entrenado una nueva estrategia multiway.

[Generación](../../scripts/flop_data.py) y [ajuste](../../scripts/flop_fit.py). Se forzó el mismo punto de decisión en 64.000 barajas independientes. Se compararon igualar y subir hasta 22 BB en la calle con abandonar, siguiendo cada línea hasta el final. Las 6 BB comprometidas antes del flop se recuperan en la escala relativa al abandono. Subir requiere comprometer 28 BB en total. En un farol puro que pierde la subida completa cuando recibe resistencia, el umbral de abandono rival es 22/(22+20) = 52,38 %. Con posibilidad de ganar al showdown o de seguir apostando, importan los saldos terminales. El motor comprueba la legalidad y la suma cero.

Se ajustaron regresiones ridge sobre 45 variables visibles con intercepto libre. Las etiquetas se ponderan por la probabilidad aproximada de alcanzar el nodo según el modelo ACPC y tres supuestos de selección rival. Las probabilidades rivales incluyen todos los tamaños de subida o apuesta y no aíslan el precio exacto. Los tres ajustes comparten datos, oponente de continuación y familia de modelo. Las ponderaciones usan información del simulador solo durante el entrenamiento. La acción con mayor valor medio debe superar a la original por más del margen en los tres ajustes. Esta regla no exige que los tres elijan la misma mejor acción.

Se entrenó con 48.000 barajas y se eligió un margen de 2 BB entre cuatro opciones con otras 8.000. En las [8.000 reservadas](fit.json), las ganancias estimadas fueron 2,90, 4,63 y 5,57 BB **por situación forzada**, según la ponderación. Los tamaños efectivos fueron 1.575, 3.116 y 4.256. De 5.266 cambios, 5.217 fueron subidas. Los tres escenarios comparten las mismas barajas. El resultado interno puede reflejar explotación del modelo de continuación. No se usó G5 para ajustar pesos ni margen. La selección del problema sí estuvo motivada por una muestra anterior de G5.

## Comprobación de los antecedentes

- El [recuento histórico](historical.json) usa los [100 lotes originales](https://github.com/ProjectGenesisAssets2/genesis-equipment-assets/actions/runs/52353009957) marcados como verificados. 28.639,5 BB ganadas menos 32.320,5 BB perdidas dan −3.681 BB en 10.000 manos. Tasa −36,81 BB/100, IC aproximado por lote [−66,99, −6,63] bajo independencia de lotes. Hubo 100 pérdidas de 30 BB o más, 12 de 200 BB y 498 intervenciones por pago caro sobre 42.888 decisiones. La ausencia de intervención en el 98,84 % de los casos no cuantifica el valor de las alternativas. Este recuento no vuelve a ejecutar Slumbot.
- El [informe histórico sintético](context-historical.json) del [ensayo de 54.000 manos](https://github.com/ProjectGenesisAssets2/genesis-equipment-assets/actions/runs/52366238561) da 565,10, 334,72 y 336,60 BB/100 para 076, Final y Contextual. La ventaja de Contextual sobre Final fue 1,88 BB/100, IC aproximado publicado [−4,36, 8,12]. Fue negativa en rivales estables y positiva en cambiantes. El porcentaje relativo de 0,56 % no demuestra superioridad. Se cotejó el contenido de dolly076.py y dolly_final.py contra 4c879b6a82e7437f418e8636c839fe11c83953cc y dolly_context.py contra research-dolly-final-context. La prueba nueva usa el anfitrión común actual y sus propias semillas.

## Reproducción y alcance

Se usó exclusivamente GitHub Actions para las simulaciones. Los trabajos tienen un límite de 20 minutos, sin GPU. Los rivales externos se fijan por commit en los workflows. G5 usa cc51e81ceaf3e61887e84cabdc94f9be9b5792d8 y [el puente ACPC del proyecto](../../scripts/g5_build.sh), sin tablas preflop externas. La traducción del all-in cuando solo cabe igualar requiere confirmación del menú legal. La forma de compilar G5 y las divergencias entre sesiones limitan la extrapolación a otras instalaciones.

El [primer verificador](../../scripts/flop_verify.py) contrasta los saldos por posición, historias públicas, huellas de barajas, número de acciones, bloques y resultados. El motor comprueba la legalidad, la suma cero y el saldo declarado por G5 al cierre de cada sesión. Las semillas de la baraja no son entradas de la política. Los IC principales usan la t de Student bilateral sobre las diferencias entre versiones en cada bloque de sesiones con asientos invertidos. Las celdas de las tablas de diagnóstico son exploratorias y comparten observaciones. No se atribuye a la nueva decisión el saldo agregado de manos posteriores.

Los [CSV y JSON originales del primer panel](https://github.com/ProjectGenesisAssets2/genesis-equipment-assets/actions/runs/53292553373/artifacts/18462284717) tienen retención limitada. La rama guarda los resúmenes, las huellas de entradas, los bloques y los historiales de G5 como CSV comprimido en JSON. Para revalidar ambos historiales aun después de la caducidad, ejecutar en un directorio de trabajo limpio de GitHub Actions, Python 3.11, numpy 2.4.6 y scipy 1.17.1, el comando `python scripts/flop_confirm_verify.py --archive`. El comando escribe archivos en raw y report. La reproducción completa del entrenamiento requiere regenerar los lotes si caducaron y actualizar los identificadores de ejecución usados por las descargas en una rama aislada. Los scripts de simulación dependen de las versiones fijadas en cada workflow.

| Ejecución | Commit |
|---|---|
| [64.000 repartos](https://github.com/ProjectGenesisAssets2/genesis-equipment-assets/actions/runs/53227584806) | 4da4f091 |
| [Ajuste y validación](https://github.com/ProjectGenesisAssets2/genesis-equipment-assets/actions/runs/53291250035) | 5750ab55 |
| [Control G5](https://github.com/ProjectGenesisAssets2/genesis-equipment-assets/actions/runs/53291159561) | 34e45bee |
| [Candidata G5](https://github.com/ProjectGenesisAssets2/genesis-equipment-assets/actions/runs/53291326992) | 6f8e7aeb |
| [Transferencia y regresiones](https://github.com/ProjectGenesisAssets2/genesis-equipment-assets/actions/runs/53291326954) | 6f8e7aeb |
| [Sintéticos](https://github.com/ProjectGenesisAssets2/genesis-equipment-assets/actions/runs/53291426645) | 80bd51e2 |
| [Recuento Slumbot](https://github.com/ProjectGenesisAssets2/genesis-equipment-assets/actions/runs/53291780477) | 6e7e7003 |
| [Auditoría del primer ensayo](https://github.com/ProjectGenesisAssets2/genesis-equipment-assets/actions/runs/53292553373) | 32877c6e |
| [Segundo ensayo](https://github.com/ProjectGenesisAssets2/genesis-equipment-assets/actions/runs/53292672601) | bd7f7e63 |
| [Auditoría del segundo ensayo](https://github.com/ProjectGenesisAssets2/genesis-equipment-assets/actions/runs/53293691385) | 41383efc |
| [Reconstrucción de archivos](https://github.com/ProjectGenesisAssets2/genesis-equipment-assets/actions/runs/53293762179) | ea6fc67c |

Los intentos [de control](https://github.com/ProjectGenesisAssets2/genesis-equipment-assets/actions/runs/53227442524) y [de recuento](https://github.com/ProjectGenesisAssets2/genesis-equipment-assets/actions/runs/53291690421) que fallaron no produjeron resultados utilizables. Se corrigió la conversión de un campo heredado nulo y se recuperó por nombre el lote 0 que había quedado fuera de la primera página de 100 artefactos. Se mantuvieron todos los lotes y semillas.
