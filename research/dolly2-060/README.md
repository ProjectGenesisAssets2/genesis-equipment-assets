# Dolly 060 · Evaluación experimental

La candidata seleccionada es 060_low. La comparación usa 16 bloques, 500 manos por bloque y rival, 5 rivales, posición alternada y repartos idénticos para las cuatro variantes. La unidad de rendimiento es BB/100. El intervalo del informe se calcula con las diferencias entre variantes por bloque frente a la 057. Los dos umbrales se compararon en esta muestra. Falta una confirmación independiente.

El módulo scripts/dolly_behavior060.py separa las reglas de river de las de tamaño. La clase New en scripts/test_risk060.py usa el modo low. Tras diez aperturas observables, revisa hasta 80 oportunidades del rival de abrir desde la ciega chica. Por debajo de 28 % de subidas usa la pauta de valor de 057 después del flop si la fuerza estimada es al menos 80 % y el aumento no supera tres pozos tras pagar. La fuerza es una estimación frente a cartas aleatorias. El ajuste controla subidas, no pagos.

Con 63 % y ciegas 100/200, una propuesta de abrir a 4000 se limita a 500 con pila de 4000. Sigue siendo posible ir all-in con pila corta. En el informe, extreme mide aumentos superiores a tres pozos para 060 y a cuatro para 056 y 057. mediumdeep cuenta all-in iniciados por 060 por más de un pozo con fuerza inferior a 80 %. river cuenta manos con intervención de las reglas del river.

La mejora conjunta de 23,98 BB/100 convive con una caída de 41,91 BB/100 frente a la 040 RC respecto a la 057. No se probó la 060 contra Slumbot ni en partidas completas multijugador. No se modificó Fernandito.

[Flujo y artefactos](https://github.com/ProjectGenesisAssets2/genesis-equipment-assets/actions/runs/51331794373)
