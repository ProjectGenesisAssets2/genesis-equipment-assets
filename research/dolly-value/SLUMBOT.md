# Dolly 2.0 · resultados contra Slumbot y diagnóstico de los pagos

El [informe previo](../dolly-ev/README.md) dejó abierta la campaña externa. Se recuperaron los archivos de los tres informes en GitHub y se comprobó cada SHA-256. Hay 100 manos por sesión. Referencia y EV llegaron a 100 sesiones. Downside se interrumpió en 99 sesiones completas. Las cifras de Downside describen exclusivamente esas 9.900 manos.

| Versión y ejecución | Informe | Sesiones | Neto BB | Ganado | Perdido | BB/100 e IC 95 % por sesión | Diferencia con referencia e IC 95 % |
|---|---|---:|---:|---:|---:|---:|---:|
| [Final](https://github.com/ProjectGenesisAssets2/genesis-equipment-assets/actions/runs/52353009957) | [slumbot10k-report](https://github.com/ProjectGenesisAssets2/genesis-equipment-assets/actions/runs/52353009957/artifacts/18144215114) | 100 | −3.681 | 28.639,5 | 32.320,5 | −36,81 [−66,99 a −6,63] | — |
| [EV](https://github.com/ProjectGenesisAssets2/genesis-equipment-assets/actions/runs/52599889120) | [ev-external-report](https://github.com/ProjectGenesisAssets2/genesis-equipment-assets/actions/runs/52599889120/artifacts/18232777492) | 100 | −4.660 | 32.212 | 36.872 | −46,60 [−93,85 a +0,65] | −9,79 [−65,57 a +45,99] |
| [Downside, parcial](https://github.com/ProjectGenesisAssets2/genesis-equipment-assets/actions/runs/52600904444) | [ev-external-report](https://github.com/ProjectGenesisAssets2/genesis-equipment-assets/actions/runs/52600904444/artifacts/18291639498) | 99 | −7.088 | 16.663 | 23.751 | −71,60 [−108,83 a −34,36] | −34,79 [−82,43 a +12,86] |

| Versión | Pérdidas ≥30 BB | Stacks de 200 BB | Intervenciones | Porcentaje |
|---|---:|---:|---:|---:|
| Final | 100 | 12 | 498 de 42.888 | 1,16 % |
| EV | 172 | 76 | 6.810 de 33.430 | 20,37 % |
| Downside, parcial | 70 | 35 | 6.163 de 30.397 | 20,28 % |

Se recalcularon intervalos t sobre resultados por sesión y diferencias de Welch para muestras independientes. En [archives.json](archives.json) figuran también los intervalos con el factor aproximado de los informes originales. La diferencia de Downside es descriptiva y la sesión faltante no vale cero. La frecuencia de intervención describe cambios de propuesta según cada controlador. No mide su utilidad.

El [trabajo slumbot (95)](https://github.com/ProjectGenesisAssets2/genesis-equipment-assets/actions/runs/52600904444/job/163204296028) aparece cancelado. El último paso iniciado fue la instalación de dependencias con pip y PyTorch. No consta el comienzo del juego ni hay manos verificadas de ese trabajo. La descarga del log devolvió BlobNotFound. El registro de pasos permite localizar el corte, pero no atribuir la causa a la biblioteca o al servidor. No se reanudó la campaña.

## Qué perdió Downside

En el botón perdió 5.033 BB y en la ciega grande 2.055 BB. Desde el botón se retiró 888 veces, completó 3.947, abrió a 3 BB en 15 y a 200 BB en 100. No abrió a 2 BB. En todas las calles, las 1.334 manos con subida all-in sumaron +2.991 BB, con fuerte selección por cartas. No se puede deducir que subir con todo tenga ese valor frente a las otras jugadas.

| Después de completar la ciega | Manos | Neto observado BB |
|---|---:|---:|
| El rival pasó | 2.228 | −680 |
| El rival subió y Dolly se retiró | 182 | −182 |
| El rival subió y Dolly pagó | 1.537 | −3.435 |
| Total | 3.947 | −4.297 |

Las 1.719 subidas fueron a 3 BB. Al enfrentarlas, Dolly ya había invertido 1 BB. Pagar costaba 2 BB y llevaba el pozo a 6 BB. El umbral de un tercio solo corresponde al caso sin más apuestas y con realización total de la equity. Hay tres calles por jugar. La etiqueta que importa es el resultado terminal después de pagar menos el resultado cierto de retirarse.

Si en cada uno de esos 1.537 pagos Dolly se hubiera retirado de inmediato, el coste habría sido 1.537 BB. Eso representa 1.898 BB menos de pérdida con los historiales fijos. Son 19,17 BB/100 [3,95 a 34,39] sobre las 99 sesiones. El saldo resultante sería −52,42 BB/100, aún por debajo de −36,81. Si se sustituyeran en cambio las 3.947 aperturas pasivas por retiradas desde el botón, el saldo sería −48,13 BB/100. Los dos cálculos se superponen y no se suman. Son diagnósticos retrospectivos seleccionados al mirar las pérdidas. No predicen el comportamiento del adversario ni la memoria que habría resultado en manos posteriores.

De esos 1.537 pagos, Dolly terminó retirándose en 473 flops, 247 turns y 156 rivers. El rival se retiró 178 veces y 483 llegaron a mostrar las cartas. El saldo en estas últimas fue −1.368 BB. La pérdida abarca tanto manos abandonadas como manos que llegaron al final. El resultado de una mano abandonada no permite saber si pagar una apuesta posterior habría sido mejor.

## Por qué los rivales sintéticos enseñan otra cosa

En mesas de dos jugadores con 200 BB se aisló la misma secuencia de completar, enfrentar 3 BB y pagar. El valor incremental observado por pago es el neto final más la ciega ya aportada. Se midió con la misma política Downside.

| Origen | Pagos | BB por pago frente a retirarse | Aporte por 100 manos del grupo e IC 95 % |
|---|---:|---:|---:|
| Entrenamiento sintético profundo | 1.265 | +5,13 | +21,62 [+12,60 a +30,64] |
| Calibración sintética profunda | 421 | +3,87 | +16,29 [+1,28 a +31,30] |
| Slumbot parcial | 1.537 | −1,23 | −19,17 [−34,39 a −3,95] |

Como sensibilidad se agruparon pares, cartas del mismo palo y de distinto palo por rango inicial. Con 138 clases comunes entre calibración y archivo se cubrieron los 421 pagos sintéticos y 1.382 del archivo. Se ponderó cada clase por n₁n₂/(n₁+n₂), idéntico para ambos grupos. Las medias quedaron en +4,24 y −1,91 BB por pago. Limitando el aporte individual a ±20 BB como control de extremos, quedaron en +0,50 y −0,81. La diferencia de signo persiste. No se igualaron ni el rango privado rival, ni los tableros, ni las acciones posteriores ni la historia de cada mesa. El análisis por clases es exploratorio y tiene celdas pequeñas.

La medición demuestra una diferencia de rentabilidad entre entornos. No identifica por sí sola qué parte corresponde al rango que sube, a los faroles posteriores, a la frecuencia con que el rival paga apuestas grandes o a la selección de cartas. Una regla fija de retirada destruiría valor en los sintéticos. Para evaluar una respuesta aprendida hace falta variar esas conductas por separado y medir el coste cuando el rival cambia.

[Desglose de ciegas](gaps.json) · [Rangos comunes y pagos](line.json) · [Acciones observadas](observed.json) · [Verificador de sesiones](../../scripts/value_archives.py) · [Cálculo por clases](../../scripts/value_line.py)
