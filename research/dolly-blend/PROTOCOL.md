# Dolly · Protocolo previo de combinación

Punto de partida 401e3777733f42409ffd102479693fed0ab84a58. Una sola política experimental para simulación académica con fichas virtuales. No se toca el despliegue ni se inicia Slumbot. Se mantiene la ruta anterior fuera de la primera acción del flop en mesas de dos jugadores con 200 BB por asiento.

## Estimador

ACPC propone una jugada. Las dos correcciones congeladas, inicial (memory) y revisada (family), opinan sobre el mismo estado y exactamente la misma propuesta. Un único regresor ordena las alternativas que al menos una de las dos recomienda. Las propuestas idénticas se unifican. La estimación de ACPC es cero porque se modela la diferencia de saldo terminal respecto de esa jugada en unidades del bote tras igualar. Se mantiene la jugada original si ninguna alternativa tiene ventaja positiva. No se promedian importes.

El regresor usa el contexto público, cartas propias, historial observado antes de esta mano y puntuaciones de las dos correcciones. Nunca recibe el identificador del rival, el generador, la semilla, el desenlace ni cartas ocultas. El generador solo se anota para el análisis. Se entrenan 96.000 repartos nuevos en 384 sesiones, semillas 10100000000 + 10000 por lote + índice. Mismos cuatro entornos de entrenamiento que antes, por igual. Se conservan las propuestas anteriores congeladas. Hiperparámetros fijos. No se optimiza sobre los exámenes anteriores ni se elige por el nuevo examen.

## Comprobación

ACPC, inicial, revisada y mezcla juegan 35.000 manos cada una. Semillas reservadas desde 10200000000, 10300000000 y 10400000000. HoldemBot y Final usan 50 bloques de 100 mazos en ambas posiciones por rival. Estable, cambiante y generador reservado usan 20 sesiones de 250 manos por rival. Se conserva el historial propio en cada partida. Se realizan 128 regresiones por tamaño de 2 a 10 jugadores. Se verifican jugadas legales, saldos de fichas, coincidencia de mazos y asientos y separación de entrenamiento y examen.

Se publican netos, brutos, pérdidas de 30 BB o más, stacks, decisiones, coincidencias, cambios, BB/100 y diferencias emparejadas con IC t de 95 % por bloque. No se selecciona el mejor modelo retrospectivamente. El contraste de competencia principal es mezcla frente a ACPC contra HoldemBot. Para afirmar superioridad integral se exige además una ventaja frente a cada una de las tres referencias en la media de los cinco entornos ponderados por igual. Se calcula con varianzas de las diferencias por bloque, grados de libertad de Welch e intervalos bilaterales del 98,333 % por Bonferroni para esos tres contrastes. Se informa cualquier retroceso por configuración. No hay promoción automática.
