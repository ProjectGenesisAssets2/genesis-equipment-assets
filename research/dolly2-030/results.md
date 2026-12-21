# Fernandito · Dolly 030

[Evaluación de 128.000 manos](https://github.com/ProjectGenesisAssets2/genesis-equipment-assets/actions/runs/50768877071) · [Prueba de persistencia](https://github.com/ProjectGenesisAssets2/genesis-equipment-assets/actions/runs/50768947390)

Se mantienen las estrategias 023 y 026. El nuevo selector estima el perfil del rival tras cada mano terminada, con distribuciones ajustadas en los dos escenarios fijos iniciales de 029. Para decisiones elegibles condiciona por fuerza inicial y modo elegido. Para las demás aprende de la magnitud del saldo. Limita la razón de verosimilitudes al intervalo [1/8, 8]. En cada categoría, si el diferencial estimado de saldo no supera un error estándar y la diferencia de riesgo alcanza dos puntos porcentuales, elige el modo con menor frecuencia de pérdida de 200 BB. La incertidumbre usada por esta regla es heurística.

## Resultados

16 sesiones de 2.000 manos por escenario, dos jugadores, 200 BB de fichas ficticias por mano. Mismo reparto para ambas estrategias cuando difieren. Cada selector se actualiza únicamente con su resultado. Se usa el mismo orden de columnas en los archivos de saldos y pérdidas completas, 023, 026, 029 y 030. Intervalos t del 95 % de diferencias por sesión sin ajuste por comparaciones múltiples.

| Rival | 029 en BB | 030 en BB | Diferencia BB/100 e intervalo | Pérdidas completas 029 / 030 |
|---|---:|---:|---:|---:|
| HoldemBot | 33.726,5 | 31.794,5 | −6,04 [−21,79 a 9,72] | 375 / 355 |
| Simulado 4 | 16.811 | 17.737 | +2,89 [−1,93 a 7,72] | 155 / 154 |
| Alternancia irregular | 28.081 | 37.099 | +28,18 [17,15 a 39,22] | 223 / 215 |
| Simulado 1 | 73.109 | 94.850 | +67,94 [33,05 a 102,83] | 318 / 179 |

En conjunto, +19,61 % de saldo y −15,69 % de pérdidas completas respecto de 029. El perfil 1 aporta 21.741 de las 29.753 BB adicionales y 139 de las 168 pérdidas evitadas. Participó en el entrenamiento de 026. Los escenarios fijos simulados dieron el mismo saldo que 026. Sin ventaja demostrada contra HoldemBot. No se probó 030 contra Slumbot ni en mesas de más de dos jugadores.

En la alternancia entre HoldemBot y el simulado 4, los cambios se hicieron tras 317, 782, 1.119 y 1.625 manos sin avisar al selector. Durante las primeras 100 manos tras cada cambio hubo 1.243 decisiones elegibles. La coincidencia con el modo fijo que ganó más en el escenario correspondiente fue 27,59 % para 029 y 85,36 % para 030. Es una medida de adaptación al estilo, no de aciertos por mano. El saldo de esas 6.400 manos pasó de 2.494,5 a 5.247,5 BB.

## Coste del control de riesgo

Al reconstruir la misma secuencia con la regla de riesgo desactivada, el saldo subió de 181.480,5 a 187.017,5 BB y las pérdidas completas de 903 a 946. La regla evitó 43 pérdidas a un coste observado de 5.537 BB. Comparación exploratoria, sin validación independiente de esa variante. Conservar 029 como referencia.

## Reproducibilidad

Extraer result029 y result030 en carpetas homónimas y ejecutar scripts/audit030.py desde la raíz con NumPy. Se verificaron los perfiles, los 128.000 índices, las decisiones y las probabilidades, las pérdidas, los saldos y los intervalos. SHA-256 de result030/sessions.json `177f49ec606cecca12f3e31c547c29c6cc18e82d15903f63991f6d68a8a1eadb`.

El adaptador scripts/session030.py pasó 500 manos adicionales con 1.657 decisiones, alternando asientos y verificando restauración, equivalencia de escala y sustitución de una carta oculta. Integración con la aplicación pendiente. No se modificó main.
