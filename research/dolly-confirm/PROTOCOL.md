# Confirmación independiente de Dolly Calibrada

Se congela la candidata del commit de1fa17b5012598d8154b075a852c6e62f377e92. El ensayo solo añade instrumentación, semillas y comprobaciones en una rama independiente. No se reentrenan pesos ni se modifica el despliegue. Las partidas son simulaciones con fichas virtuales. No se contacta a Slumbot.

## Criterios fijados antes de observar la réplica

Se repiten los criterios del [examen previo](../dolly-calibration/PROTOCOL.md). El objeto de validación es la mejora de la decisión del flop frente a la mezcla anterior en dos asientos con 200 BB iniciales. La versión candidata sigue siendo la misma para 2 a 10 asientos.

1. Contra HoldemBot, el límite inferior del IC bilateral del 95 % de la diferencia emparejada en BB/100 respecto a la mezcla debe ser positivo.
2. Contra Final, el mismo límite debe ser mayor que −10 BB/100, margen previamente fijado.
3. Exigir los dos resultados para dar por confirmada la mejora específica. Exigir también integridad de todos los lotes y regresiones. No se combinan manos con el estudio anterior para tomar la decisión.
4. Por separado, para afirmar superioridad global en el panel original, exigir además límites inferiores positivos frente a ACPC, inicial, revisada y mezcla en la media con el mismo peso para cada uno de los cinco entornos. Se usan intervalos bilaterales de Welch al 98,75 % por Bonferroni. Un saldo absoluto positivo con intervalo que contenga cero no demuestra que la política sea ganadora.
5. G5 es una prueba externa de transferencia, fuera de la estimación original. Se informan los dos saldos y la diferencia con IC del 95 %. Una diferencia con límite superior menor que cero será una regresión externa y desaconsejará cerrar la candidata como opción general. Un intervalo que incluye cero no prueba equivalencia. El estudio no acredita nivel humano ni despliegue.

## Muestras fijas y separación

* HoldemBot, 300 bloques de 100 barajas intercambiando posiciones. Se duplican los bloques del primer estudio para ganar precisión. Final, 50 bloques con idéntico diseño. Estable, cambiante y reservado, 20 sesiones de 250 por entorno. Las cinco versiones juegan los mismos repartos y asientos en cada bloque. Semillas desde 12200000000, 12300000000 y 12400000000 respectivamente. Regresiones en nueve tamaños.
* G5, 25 bloques de 100 barajas en ambas posiciones, 5.000 manos por política, calibrada y mezcla previa. Semillas desde 12600000000. Se reinicia la instancia de G5 por bloque, asiento espejo y política, con la misma semilla para ambas políticas. Se conserva el adaptador histórico del rival y se verifica el saldo final de cada sesión con su proceso independiente.
* El IC se calcula sobre el saldo medio por bloque y la diferencia se forma dentro de cada bloque. El rival puede adaptar sus decisiones al historial de su sesión. No se excluyen semillas desfavorables. Si falla infraestructura se repara el ensayo conservando exactamente la muestra, los modelos y los límites de decisión. Los artefactos CSV y JSON se verifican contra sus huellas.
