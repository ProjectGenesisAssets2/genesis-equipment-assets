# Dolly 2.0 · Evaluación para Fernandito

Uso académico con fichas ficticias. BB representa una ciega grande. Los saldos de cada estrategia se suman sobre los mismos repartos por prueba. Las diferencias son descriptivas y dependen de los rivales, el tamaño de las pilas y el menú de apuestas.

## Qué cambió

Una mano perdida no demuestra que la alternativa fuera mejor. Para entrenar la 040 se volvió al primer turno de Dolly en 54.000 repartos, 6.000 por tamaño de mesa. Se comparó cada alternativa legal distinta de un nuevo all-in con la decisión base manteniendo cartas y semillas de rivales. La magnitud de aprendizaje es la diferencia de saldos en BB. Se exigieron al menos 60 observaciones por acción y una mejora media superior a dos errores estándar. Es un filtro de entrenamiento con selección múltiple, sin garantía estadística de superioridad.

Con pilas desiguales se limita cada aporte al máximo que Dolly podría disputar tras igualar. Para cada nivel del pozo se estima la proporción esperada contra los oponentes elegibles o que todavía podrían entrar. La suma ponderada se compara con el precio de igualar. La aproximación de cartas desconocidas uniformes puede fallar contra rangos fuertes. El valor de continuar depende también de las decisiones futuras.

## Historial verificado

| Prueba en Actions | Resultado observado |
|---|---|
| [037 contra Slumbot](https://github.com/ProjectGenesisAssets2/genesis-equipment-assets/actions/runs/50799767349) | 1.000 manos, 2.528 decisiones verificadas. −42.750 fichas, −42,75 BB/100. Ciega grande −43.450 y pequeña +700. Las cinco sesiones fueron negativas. |
| [034 contra 037](https://github.com/ProjectGenesisAssets2/genesis-equipment-assets/actions/runs/50800106622) | 80.000 repartos emparejados. 034 +138.052 BB y 037 +120.141,5 BB. Se mantiene 034 en el protocolo especializado de dos jugadores. La ejecución duplicada 50800268511 fue cancelada y excluida. |
| [038](https://github.com/ProjectGenesisAssets2/genesis-equipment-assets/actions/runs/50800013189) y [039](https://github.com/ProjectGenesisAssets2/genesis-equipment-assets/actions/runs/50800556880) | Las actualizaciones por resultados observados cedieron 628,5 y 13.905,17 BB frente a su control en 18.000 y 36.000 repartos respectivamente. |
| [040](https://github.com/ProjectGenesisAssets2/genesis-equipment-assets/actions/runs/50800868181) | 36.000 manos de evaluación separadas del entrenamiento. 038 fija +162.022,74 BB, 040 con memoria +249.194,21 y 040 fija +255.298,59. En dos asientos no hubo reglas aprendidas. |
| [040 con rivales nuevos](https://github.com/ProjectGenesisAssets2/genesis-equipment-assets/actions/runs/50801544570) | 16.000 manos. La 040 fija superó a la 038 en 45.717,83 BB en mesas mixtas y quedó 5.737,5 BB por debajo en mesas de rivales 038. El primer intento 50801470793 falló antes de lanzar trabajos por una coma extra en la matriz. |
| [041](https://github.com/ProjectGenesisAssets2/genesis-equipment-assets/actions/runs/50867143538) | 32.000 repartos. 041 +223.698,41 BB frente a +225.597,08 de la 040 fija. La señal de all-in activó la variante incluso en 4.847 manos de mesas de control, incluidas resubidas de manos fuertes. |
| [Paquete 040](https://github.com/ProjectGenesisAssets2/genesis-equipment-assets/actions/runs/50801387977) | Se comprobaron 45 archivos del manifiesto. 45.978 decisiones en el control de la API anterior y 35.351 en las mesas con pilas variables. |

Los archivos JSON adyacentes permiten revisar los totales. En tables040.json net corresponde a la variante con memoria y static a la 040 fija. En holdout040.json delta compara la 040 fija con la 038 en las dos mitades. En switch041.json y switch042.json cada fila contiene saldo de la variante, saldo 038, saldo 040, manos con modo 040, señales y decisiones cambiadas. Cada bloque tiene 1.000 manos por tamaño. Los datos individuales se conservan en los artefactos de cada ejecución durante el plazo de GitHub.

## Decisión final sobre la adaptación

[Prueba 042 en GitHub Actions](https://github.com/ProjectGenesisAssets2/genesis-equipment-assets/actions/runs/50867489585). Se alternaron bloques de 1.000 repartos por tamaño, de 3 a 10 jugadores, con pilas de 34 a 329 BB. En las mesas mixtas algunos rivales igualaban o pasaban con un 82 % de probabilidad y en el resto de sus turnos elegían al azar entre acciones legales. Ello favorece saldos muy altos que no se deben extrapolar a rivales expertos.

| Rivales | Repartos | 038 fija | 040 fija | 042 adaptativa |
|---|---:|---:|---:|---:|
| Solo 038 | 16.000 | −3.479,25 | −9.409,75 | −8.560,17 |
| Mixtos | 16.000 | +143.925,83 | +247.544,54 | +240.470,04 |
| Total en BB | 32.000 | +140.446,58 | +238.134,79 | +231.909,88 |

El criterio de activación de 042 exigía un all-in de al menos 15 BB sin otra contribución mayor que la ciega grande. Se observaron 84 señales incluso en los bloques de solo 038. Al revisar las tablas de 4, 5 y 7 jugadores, hay contextos preflop de precio 2 que prefieren el all-in. El precio puede alcanzar ese nivel al pagar la ciega sin subidas previas. El detector no distingue de forma fiable a esos rivales.

Se elige la 040 fija para ensayar la integración en mesas mixtas. 041 y 042 permanecen experimentales. Las decisiones de la 040 se entrenaron por simulación. El puente no actualiza sus pesos en vivo. La 034 se conserva para el protocolo separado de mano a mano. La 040 multijugador no se enfrentó a Slumbot. La prueba 037 no permite atribuir causalmente la pérdida a una sola jugada o posición.

## Alcance técnico

El paquete es para el servidor de pruebas. El anfitrión debe suministrar acciones legales, llevar el turno y liquidar fichas. No se probaron tamaños de apuesta arbitrarios, ni el funcionamiento de una mesa dentro de la aplicación. El portal de desarrollo de Fernandito describe gestión de fichas sin partidas. No se modificaron el portal, sus saldos ni main.

## Paquete elegido

[GitHub Actions](https://github.com/ProjectGenesisAssets2/genesis-equipment-assets/actions/runs/50867846239) · [Dolly040RC](https://github.com/ProjectGenesisAssets2/genesis-equipment-assets/actions/runs/50867846239/artifacts/17465383828) · [Guía](README.md)

Se descargó y verificó el ZIP con SHA-256 83e6c38f1ddccacdfd6e8c54d0c978b4c70ec01ac3a935b90f55174e30a39325. Coincidieron los 48 archivos del manifiesto. La ejecución aislada comprobó 2.700 manos de 2 a 10 jugadores, 35.068 decisiones legales, conservación de fichas y restauración entre manos. El puente JSON rechazó dos cartas idénticas y el campo de cartas rivales, devolvió una acción legal y recuperó el estado en otro proceso. Las partidas completas se jugaron por la API Python. El puente se verificó con una secuencia corta.

Para reconstruir el paquete desde el commit 8a2b52686e19cdd38867312379e0432649765fa3 se ejecuta python scripts/package_rc040.py. Los datos de la prueba están en check_rc040.json.
