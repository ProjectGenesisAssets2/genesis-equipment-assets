# Dolly 2.0 · Fernandito · 20/12/2026

## Mano a mano con P02 congelado

[018](https://github.com/ProjectGenesisAssets2/genesis-equipment-assets/actions/runs/50532484179) y [019](https://github.com/ProjectGenesisAssets2/genesis-equipment-assets/actions/runs/50682632865) usaron 10.000 repartos cada uno, ambos asientos, fichas ficticias, stack 400 y ciega grande 2. Se verificaron los dos CSV de 20.000 manos, los saldos, los intervalos pareados y la separación de semillas. Los dos ensayos usaron repartos diferentes.

|Medida|018|019|
|---|---:|---:|
|Saldo en ciegas grandes|25.560,5|147.060,5|
|Ganado / perdido|1,112|3,324|
|Pérdidas del stack entero|994|217|
|BB/100|127,80|735,30|

019 ganó 210.347 BB brutas y perdió 63.286,5. IC95% de la ganancia menos 1,30 veces la pérdida por 100 manos [+579,53, +701,21]. Cumple el criterio contra P02 en estas condiciones. Saldos por asiento +91.760 y +55.300,5 BB. Los diez bloques dieron positivo. Pasaron 160 controles espejo y 640 controles de privacidad.

Se usó el actor 017 etapa 8 sin reentrenar. La función choose en scripts/dolly2_risk019.py recibe el estado de HoldemState, la acción propuesta y el menú de dolly2_fullgame_bridge. Usa cartas propias y públicas, costo y aportes. Se fijaron umbrales experimentales según la calle a partir de 011. Estima fuerza contra cartas uniformes con 512 muestras y enumera en river. Cambió 18.178 decisiones. No se aisló cuánto aporta cada cambio ni se demostró que la red aprendiera por sí sola estas reglas. No generalizar a otros rivales, stacks o mesas.

## Piloto multijugador independiente

[020](https://github.com/ProjectGenesisAssets2/genesis-equipment-assets/actions/runs/50682723557) y [021](https://github.com/ProjectGenesisAssets2/genesis-equipment-assets/actions/runs/50682857795) son políticas tabulares de aprendizaje por retorno. Se excluyen retirados y se conservan all-in. La 021 clasifica la fuerza en relación con la participación media entre los jugadores activos. Cada versión se entrenó con 4.000 manos por tamaño y las mismas semillas. Los rivales pasan o igualan con probabilidad 0,5 y en el resto eligen uniformemente una acción legal. El control siempre pasa o iguala.

En las primeras 1.000 manos compartidas con 020, la 021 empeoró con tres jugadores. En los otros tamaños el intervalo de la diferencia incluye cero. Las siguientes 4.000 manos nuevas por tamaño dieron estos promedios en BB por mano e intervalos normales del 95% sin ajuste por comparaciones múltiples.

|Jugadores|Saldo medio|IC95%|Diferencia frente al control e IC95%|
|---|---:|---|---|
|2|15.895|12.462 a 19.327|16.983 [12.737 a 21.228]|
|3|12.851|8.672 a 17.029|12.812 [6.682 a 18.942]|
|4|10.151|5.092 a 15.209|4.792 [-2.882 a 12.465]|
|5|15.022|9.076 a 20.968|14.37 [5.646 a 23.093]|
|6|10.024|2.914 a 17.133|3.091 [-6.51 a 12.691]|
|7|11.749|3.874 a 19.623|2.521 [-8.061 a 13.104]|
|8|6.691|0.356 a 13.026|7.253 [-4.981 a 19.486]|
|9|2.613|-5.763 a 10.989|0.333 [-11.579 a 12.245]|
|10|5.934|-1.639 a 13.506|1.497 [-12.043 a 15.038]|

Se comprobó la restauración de las memorias y los resultados de los pares. No hay superioridad demostrada para todas las mesas. El respaldo incluye las memorias de ambas variantes. TablePolicy en scripts/dolly2_table_policy.py carga la carpeta memory para 021 y recibe el tensor OpenSpiel del jugador, asiento, retirados y acciones legales FCPA. Es un adaptador de inferencia con comprobación sintáctica, pendiente de integración en Fernandito. Las pruebas de juego usaron directamente RelativeLearner. No se modificó main.
