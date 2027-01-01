# Dolly ACPC · aprendizaje de las partidas históricas de Slumbot

**Decisión experimental.** Conservar la candidata y la referencia robusta. El modelo entrenado mejora el saldo frente a G5 y a Dolly Final, pero retrocede frente a HoldemBot. Todavía pierde fichas en el enfrentamiento principal contra G5. Ninguna prueba nueva contactó a Slumbot. Las campañas originales y el despliegue siguen separados.

[Protocolo registrado](PROTOCOL.md) · [Política](../../scripts/dolly_acpc.py) · [Variables](../../scripts/acpc_features.py) · [Ajuste](../../scripts/acpc_fit.py) · [Pesos 1](weights-0.json) · [Pesos 2](weights-1.json) · [Auditoría](../../scripts/acpc_reconcile.py)

## Prueba contra rivales independientes

Control = Dolly 2.1 robusta. Candidata = Dolly ACPC. Las cifras de rendimiento son BB/100. Cada política jugó 25.000 manos. Hubo 12.500 mazos distintos, cada uno jugado con las dos orientaciones y las dos políticas. Las cifras del duelo contra Final se obtuvieron enfrentando a cada política a la misma Final.

| Rival | Manos por política | Control | Candidata e IC 95 % | Diferencia emparejada e IC 95 % |
|---|---:|---:|---:|---:|
| [G5](paired-g5.csv) | 5.000 | −128,96 | −21,30 [−61,19 a +18,59] | +107,66 [+39,30 a +176,02] |
| [HoldemBot](paired-holdem.csv) | 10.000 | +110,87 | +24,92 [−1,49 a +51,32] | −85,95 [−143,05 a −28,86] |
| [Dolly Final](paired-final.csv) | 10.000 | −49,27 | +24,83 [+2,56 a +47,10] | +74,10 [+25,18 a +123,02] |

G5 era el contraste principal. Los otros dos son secundarios, sin corrección por comparaciones múltiples. Intervalos t bilaterales por bloque de 100 mazos. Cada bloque incluye ambas orientaciones y reinicia la memoria. Los rivales pueden responder de manera diferente según la historia. Las diferencias se calculan antes de redondear. Los intervalos describen la variación de estos bloques bajo políticas fijas y no abarcan la incertidumbre por volver a entrenar.

| Rival | Política | Ganado BB | Perdido BB | Neto BB | Pérdidas ≥30 BB | Stacks perdidos |
|---|---|---:|---:|---:|---:|---:|
| G5 | Robusta | 6.693,82 | 13.141,65 | −6.447,83 | 35 | 21 |
| G5 | ACPC | 14.590,14 | 15.654,94 | −1.064,80 | 76 | 5 |
| HoldemBot | Robusta | 48.205,00 | 37.118,00 | +11.087,00 | 140 | 83 |
| HoldemBot | ACPC | 32.567,67 | 30.076,16 | +2.491,51 | 146 | 23 |
| Final | Robusta | 18.877,00 | 23.804,00 | −4.927,00 | 95 | 73 |
| Final | ACPC | 29.925,33 | 27.442,33 | +2.483,00 | 108 | 8 |

Contra G5 la candidata recuperó 5.383,03 BB en el saldo, pero perdió 2.513,29 BB más en términos brutos. Contra HoldemBot bajaron las pérdidas brutas en 7.041,84 BB y las ganancias brutas en 15.637,33 BB. El recorte de los pozos ganados explica aritméticamente el retroceso de 8.595,49 BB. En todos los cruces se perdieron menos stacks completos y más manos de al menos 30 BB. Los [resultados por bloque](blocks.csv) y [por posición](summary.json) conservan ese detalle.

## Qué aprendió y de dónde

La fuente es [Juho Kim, University of Toronto, A Dataset of Poker Hand Histories, v3, 2025](https://zenodo.org/records/17136841), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). [Atribución](NOTICE.txt) · [Selección](records.json) · [Huellas por archivo](sha.json) · [Series y partición](series.csv). Se seleccionaron registros del participante Slumbot_2pn_2017 en el torneo ACPC de ese año. No se usaron los pesos del sitio web ni los registros de evaluación de Dolly.

Las 203 series contienen 609.000 manos registradas contra 14 rivales. Hay 87 grupos de 3.000 repartos de cartas privadas porque el torneo reutilizó series. Los grupos se mantienen íntegros. Se verificaron orden de turnos, cartas, ciegas, contribuciones y saldo terminal de cada mano. El validador usa las dos manos privadas para comprobar los pagos. El clasificador solo ve la perspectiva del actor y las acciones públicas anteriores a su elección.

| Partición | Grupos | Series | Manos registradas | Decisiones de Slumbot |
|---|---:|---:|---:|---:|
| Ajuste | 67 | 158 | 474.000 | 1.299.470 |
| Prueba reservada | 20 | 45 | 135.000 | 369.060 |

Se entrenó un clasificador XGBoost de 92 rondas para inferir la distribución de ocho acciones en todas las calles. Las subidas se representan mediante fracciones del pozo después de igualar y el resto del stack. En ejecución se quitan acciones ilegales, se ajustan los importes a los límites legales, se acumula la masa de las opciones equivalentes y se sortea una acción. La semilla de esa mezcla es independiente del reparto. El modelo de imitación no consulta etiquetas de rentabilidad, no realiza búsqueda de equilibrio y no aprende en línea de la identidad rival.

En la reserva, el promedio por grupo de aciertos de la clase más probable llegó a **83,71 %**, frente a **64,48 %** para las frecuencias de ajuste por calle, asiento y existencia de precio. La pérdida logarítmica bajó de 0,881 a 0,404. La diferencia fue −0,476 [−0,503 a −0,449]. Predecir la clase más probable difiere de jugar sorteando la distribución. [Métricas](imitation.json) · [Detalle de la reserva](imitation.csv).

En las 67.500 aperturas de la reserva, el participante de 2017 subió a 2 BB en 60.732 y se retiró en 6.768. La muestra no enseña cómo habría respondido después de completar la ciega desde el botón. En los cruces nuevos la frecuencia de completar bajó de 11.775 a 2 casos sobre 12.500 botones. La secuencia de completar, recibir una subida a 3 BB y pagar pasó de 1.203 a 0. Es un cambio de apertura. El modelo no demostró una mejor decisión de pago ante la misma subida. Cambiaron todas las calles a la vez, por lo que no se puede atribuir la diferencia de saldo solo a la apertura.

## Alcance y controles

En el agente experimental el aprendizaje nuevo se aplica únicamente a dos jugadores con 200 BB por asiento y una ciega divisible en dos fichas enteras. En las demás configuraciones conserva Dolly 2.1 robusta. Se verificaron 1.152 casos con 64 repartos estables y 64 cambiantes por tamaño de mesa de 2 a 10. Hubo 78 casos dentro del dominio nuevo y 1.074 que debían reproducir la política anterior. Se verificó la repetición determinista, la legalidad, el cierre de manos y la conservación de fichas. No se infiere una ganancia multijugador. [Pruebas](../../scripts/test_acpc.py) · [Resultados](regression.json).

Se compiló [G5 de código abierto](https://github.com/Nemandza82/g5-poker-bot/tree/cc51e81ceaf3e61887e84cabdc94f9be9b5792d8) con el modo HeadsUp, sus estadísticas públicas y semillas fijadas. El proyecto declara el segundo puesto en el ACPC heads-up de 2017. No se comprobó identidad binaria con el bot de torneo. El [adaptador](../../scripts/g5_match.py) comunica cartas propias, mesa, historial y las cartas mostradas al finalizar por confrontación. G5 y OpenSpiel tuvieron que cerrar cada sesión con saldos opuestos. En el primer control fallaron 17 de 25 trabajos. El adaptador leía una igualación del all-in como una subida. El control entero quedó descartado. Tras corregir el mensaje sin cambiar fichas ni semillas, se contabilizaron 29 traducciones en el control y 5 en la candidata. Los tres cruces definitivos completaron los 70 trabajos.

## Fuentes y reproducción

[Historial de trabajos](runs.json) · [Inventario de artefactos](evidence.json) · [Programa de cruces secundarios](../../scripts/acpc_other.py). El trabajo más largo registrado duró 390 segundos, incluida la primera prueba descartada. Ninguna ejecución disparó una campaña externa.

| Etapa | Commit | GitHub Actions | Estado |
|---|---|---|---|
| Inventario de Zenodo | [dccd05338](https://github.com/ProjectGenesisAssets2/genesis-equipment-assets/commit/dccd053387619553e699feca4db7ee3416473862) | [53049557417](https://github.com/ProjectGenesisAssets2/genesis-equipment-assets/actions/runs/53049557417) | success |
| Compilación de G5 | [bfe1446ea](https://github.com/ProjectGenesisAssets2/genesis-equipment-assets/commit/bfe1446eac07cc3132c45ddec80ed1791c26a780) | [53049697323](https://github.com/ProjectGenesisAssets2/genesis-equipment-assets/actions/runs/53049697323) | success |
| Selección de partidas | [637ccd729](https://github.com/ProjectGenesisAssets2/genesis-equipment-assets/commit/637ccd729a2922cda1d149af6dea98d118b2a484) | [53049793130](https://github.com/ProjectGenesisAssets2/genesis-equipment-assets/actions/runs/53049793130) | success |
| Prueba de la interfaz | [748fef892](https://github.com/ProjectGenesisAssets2/genesis-equipment-assets/commit/748fef8922c045e29d0957a22335f4684a8f0d82) | [53049923119](https://github.com/ProjectGenesisAssets2/genesis-equipment-assets/actions/runs/53049923119) | success |
| Liquidación y partición | [cb654e050](https://github.com/ProjectGenesisAssets2/genesis-equipment-assets/commit/cb654e050f97c85941e8b8a06c6253143eb164c8) | [53050235008](https://github.com/ProjectGenesisAssets2/genesis-equipment-assets/actions/runs/53050235008) | success |
| Control descartado | [685348f59](https://github.com/ProjectGenesisAssets2/genesis-equipment-assets/commit/685348f59dd96218e09d0b41318017b96578e625) | [53050364794](https://github.com/ProjectGenesisAssets2/genesis-equipment-assets/actions/runs/53050364794) | failure |
| Entrenamiento | [f3ce7b757](https://github.com/ProjectGenesisAssets2/genesis-equipment-assets/commit/f3ce7b75779df12256f5f18962e06e0a59dbee43) | [53050588275](https://github.com/ProjectGenesisAssets2/genesis-equipment-assets/actions/runs/53050588275) | success |
| Control corregido contra G5 | [e919c2ddd](https://github.com/ProjectGenesisAssets2/genesis-equipment-assets/commit/e919c2ddda5d4ee6e1131f4ccebcf1bb90584e2f) | [53050668071](https://github.com/ProjectGenesisAssets2/genesis-equipment-assets/actions/runs/53050668071) | success |
| Candidata contra G5 | [5efdb3d01](https://github.com/ProjectGenesisAssets2/genesis-equipment-assets/commit/5efdb3d017754624fd5b7b6888a026e144209f9d) | [53050916895](https://github.com/ProjectGenesisAssets2/genesis-equipment-assets/actions/runs/53050916895) | success |
| HoldemBot y Final | [051260634](https://github.com/ProjectGenesisAssets2/genesis-equipment-assets/commit/0512606344607d87d9bf3175be60e0b478589bdc) | [53050963769](https://github.com/ProjectGenesisAssets2/genesis-equipment-assets/actions/runs/53050963769) | success |
| Regresiones de 2 a 10 | [3d04518b8](https://github.com/ProjectGenesisAssets2/genesis-equipment-assets/commit/3d04518b8a4247675b0722de05c60addfa43c269) | [53148362761](https://github.com/ProjectGenesisAssets2/genesis-equipment-assets/actions/runs/53148362761) | success |
| Auditoría de los 70 ZIP | [ba6de2d7f](https://github.com/ProjectGenesisAssets2/genesis-equipment-assets/commit/ba6de2d7ff4664601e971b08605b69b18c8437c8) | [53148482563](https://github.com/ProjectGenesisAssets2/genesis-equipment-assets/actions/runs/53148482563) | success |

Para reproducir, usar otra rama de investigación con los filtros de rama de los flujos actualizados. Las dependencias, los límites de tiempo y los argumentos se encuentran en los archivos dolly-acpc de [.github/workflows](../../.github/workflows). Los ZIP de Actions caducan. Si ya no están disponibles, volver a crear la selección con phh_select.py y renombrar subset a raw. Ejecutar phh_prepare.py y acpc_fit.py en ese orden con scripts en PYTHONPATH. Comparar el SHA-256 de policy.json con model_sha256 en imitation.json. El modelo versionado se obtiene al concatenar en orden el campo model de los dos archivos de pesos, decodificar base64 y descomprimir gzip. La carga valida la huella. No usar pesos de una nueva ejecución como si fueran el artefacto congelado.

Los CSV emparejados permiten verificar la estadística sin los ZIP. Cada fila contiene el reparto, el asiento de Dolly, ambos saldos, acciones preflop, número de decisiones y traducciones de all-in. El asiento 1 es el botón. La notación r indica fichas totales aportadas y c indica igualar o pasar. Para cada rival, ordenar por reparto y agrupar de a 100 mazos conservando las dos posiciones. Sumar los saldos de cada política en el bloque y dividir por dos para obtener BB/100. Restar el control de la candidata dentro de cada bloque antes de calcular media e intervalo t. La reconciliación volvió a generar la huella de cada mazo a partir de la semilla, verificó los 70 ZIP y coincidió byte por byte con el cálculo independiente en los cinco archivos de resultados.
