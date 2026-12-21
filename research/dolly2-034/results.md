# Fernandito · Evaluación de 032 y candidata 034

## Dolly 032 frente a Slumbot

[GitHub Actions](https://github.com/ProjectGenesisAssets2/genesis-equipment-assets/actions/runs/50787482217) · 5 sesiones anónimas de 200 manos, cada una con memoria inicial vacía y 100 manos por asiento. Las 200 manos anteriores de 033 no se cuentan. Ciegas 50/100 y pila inicial de 20.000 fichas por mano. Se reprodujeron 3.412 decisiones, se verificaron las actualizaciones de memoria y se conciliaron las liquidaciones del servidor con el historial de apuestas.

| Sesión | Neto en fichas |
|---|---:|
| 1 | −28.950 |
| 2 | −800 |
| 3 | +17.200 |
| 4 | −28.950 |
| 5 | −4.700 |
| Total | −46.200 |

Las sesiones 1 y 4 tienen saldos idénticos pero historiales distintos. Solo en 11 de 200 posiciones coincidieron la secuencia de apuestas y el resultado. Hubo 511 victorias, 483 derrotas y 6 empates. Se ganaron 255.500 fichas y se perdieron 301.700. El rendimiento fue −46,2 BB/100 con intervalo t orientativo del 95 % entre −169,1 y +76,7 por sesiones, suponiendo independencia entre las cinco sesiones. Se ganó la pila completa 5 veces y se perdió 4. El resto de las manos sumó −66.200. La ciega pequeña aportó −35.500 y la grande −10.700.

En las 432 manos donde la regla de 032 cambió la decisión en el turn, el saldo fue −55.200. Las 241 en ciega grande sumaron −36.600 y las 191 en pequeña −18.600. Estos grupos dependen de la situación. No se conoce el resultado que habría obtenido pasar en esas mismas manos contra Slumbot.

## Dolly 034 en simulación

[Entrenamiento y evaluación](https://github.com/ProjectGenesisAssets2/genesis-equipment-assets/actions/runs/50787686242) · [Controles de sesión](https://github.com/ProjectGenesisAssets2/genesis-equipment-assets/actions/runs/50788312546)

Se entrenó una regresión regularizada con 13.477 comparaciones de apuesta de medio pozo y check en el turn sobre 40.000 repartos nuevos. Se usó la diferencia de retornos por unidad de pozo, acotada a ±4 en entrenamiento. Las entradas incluyen fuerza, posición, tamaño del pozo, subidas observadas y resultados previos. La 034 conserva la apuesta de 032 salvo cuando el modelo predice ventaja para el check. Sin cambios en los pesos del actor ni en main.

Validación de 80.000 repartos distintos de entrenamiento. Cada perfil tuvo 16 sesiones de 1.000 manos con las mismas cartas para ambas versiones y memorias separadas. Saldos en ciegas grandes. Diferencia en BB/100 con intervalos t del 95 % por sesión sin ajuste por comparaciones múltiples.

| Rival | 032 | 034 | Diferencia e intervalo |
|---|---:|---:|---|
| Simulado 0, fuera del ajuste de 034 | 26.188,5 | 25.935,5 | −1,58 [−4,12 a 0,95] |
| Simulado 1 | 48.031,5 | 52.827,5 | +29,98 [16,04 a 43,91] |
| Simulado 2 | 20.861,5 | 20.868,5 | +0,04 [−0,12 a 0,20] |
| HoldemBot | 31.335 | 31.436 | +0,63 [−4,65 a 5,92] |
| Simulado 4 | 18.943 | 18.923 | −0,13 [−0,61 a 0,36] |

Saldo total de 145.359,5 a 149.990,5 BB. Pérdidas completas de 486 a 474. La mejora se concentra en el simulado 1. Se cambió la apuesta por check en 4.796 de 26.812 oportunidades. En 500 manos adicionales se validaron 1.733 decisiones con memoria restaurada, cambio de denominación y sustitución de cartas ocultas. No se ha probado la 034 en vivo contra Slumbot ni en mesas de más de dos jugadores.

## Auditoría

Extraer cada artefacto en una carpeta de su mismo nombre. Ejecutar scripts/audit_long032.py y scripts/audit034.py desde la raíz. Huellas SHA-256

```
8d811c31e68d788afb7a81e6a81aa353e9faab928928726a7a053b660d6ac472  long032-0/hands.json
8c51340bd8ca95c0cf1bf717f76186dda66cd754880676de3bd365ec9186298f  long032-1/hands.json
7b3118bb11338e70e07388eaf12f7f017e7b11806cd54422735bcc04c48249e3  long032-2/hands.json
28b82973c37d1d7afe21847ff9dfd965d30c3edb5df97d6621b86b2ed07fe920  long032-3/hands.json
0f8d411da0a838f1fa8cd4afbcc1daaa2efae692717db099260d173fa67e484e  long032-4/hands.json
db23a035e9aa295e80db48e9cefea77805452546680ec9d5a9e2a51bf5c3c316  result034/all.json
```
