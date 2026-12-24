# Dolly 075 · Cuánto cuesta pagar

**Decisión experimental**. Se conserva RC040 en Fernandito. La 075 recuperó cobros ante perfiles estables frente a la 074. Con perfiles cambiantes el efecto fue indistinguible de cero. Sigue sin demostrarse una ventaja general de 075 sobre 073.

## Intervención

Se reutilizaron los parámetros [entrenados en 074](../dolly2-074/INFORME.md). En esta etapa se agregó una regla explícita sin volver a entrenar. Si la 074 iba a convertir un pago en retiro, 075 compara la menor equity estimada entre las capas proyectadas con el costo de pagar dividido por el pozo tras el pago. El pozo incluye las contribuciones actuales limitadas al stack efectivo de Dolly, sin contar pagos futuros. Si la equity alcanza el precio, mantiene el pago y permite seguir evaluando decisiones posteriores. La equity es aproximada y no incluye el costo de apuestas futuras.

## Prueba

180.000 repartos nuevos en OpenSpiel, cada uno jugado por 075, 074, 073 y RC040 contra los mismos rivales sintéticos. Se usaron 90.000 repartos por régimen, con 10.000 por tamaño de mesa. El grupo de dos plazas es un control sin intervenciones. Se mantuvieron la rotación de asientos, los stacks y el procedimiento de validación de 074. Los grupos de 6 a 10 están incluidos en los de 3 a 10.

Diferencias de rendimiento de 075 en ciegas grandes por 100 manos frente a cada versión, con intervalos aproximados del 95 % entre corchetes, agrupados por bloques de 250 manos, sin ajuste por comparaciones múltiples. Son diferencias entre versiones frente a rivales comunes, no ganancias absolutas ni duelos directos. La columna de pagos cuenta manos en las que se evitó al menos un retiro de la regla de 074.

| Perfiles | Plazas | Pagos recuperados | Frente a 074 | Frente a 073 | Frente a RC040 |
|---|---|---:|---:|---:|---:|
| Estables | 2 | 0 | 0,00 [0,00 a 0,00] | 0,00 [0,00 a 0,00] | 0,31 [-0,30 a 0,92] |
| Cambiantes | 2 | 0 | 0,00 [0,00 a 0,00] | 0,00 [0,00 a 0,00] | 0,82 [-0,85 a 2,50] |
| Estables | 3 | 1 | -0,07 [-0,21 a 0,07] | -2,46 [-7,74 a 2,82] | 0,98 [-10,78 a 12,74] |
| Estables | 3-10 | 70 | 1,95 [0,04 a 3,86] | 2,19 [-3,86 a 8,24] | 35,18 [23,87 a 46,49] |
| Cambiantes | 3 | 1 | -0,07 [-0,21 a 0,07] | 1,02 [0,31 a 1,74] | -0,99 [-5,39 a 3,40] |
| Cambiantes | 3-10 | 30 | -0,02 [-0,48 a 0,44] | 2,52 [-2,11 a 7,14] | 33,04 [23,73 a 42,34] |
| Estables | 4 | 1 | -0,06 [-0,18 a 0,06] | -1,07 [-13,02 a 10,87] | 112,54 [61,74 a 163,34] |
| Cambiantes | 4 | 2 | -0,10 [-0,24 a 0,04] | -5,87 [-20,47 a 8,73] | 94,19 [54,05 a 134,33] |
| Estables | 5 | 8 | 1,36 [-0,57 a 3,30] | -7,19 [-27,51 a 13,13] | 13,82 [-10,61 a 38,26] |
| Cambiantes | 5 | 3 | 1,11 [-2,14 a 4,37] | -0,10 [-12,64 a 12,44] | 23,01 [-1,09 a 47,11] |
| Estables | 6 | 7 | -0,46 [-0,89 a -0,03] | 26,18 [11,39 a 40,97] | 56,42 [26,48 a 86,35] |
| Estables | 6-10 | 60 | 2,87 [-0,16 a 5,90] | 5,65 [-2,73 a 14,04] | 30,82 [17,91 a 43,73] |
| Cambiantes | 6 | 4 | -0,19 [-0,38 a -0,00] | 10,82 [-2,30 a 23,94] | 55,17 [30,07 a 80,27] |
| Cambiantes | 6-10 | 24 | -0,22 [-0,57 a 0,12] | 5,02 [-1,29 a 11,33] | 29,62 [18,91 a 40,33] |
| Estables | 7 | 17 | 4,75 [-2,48 a 11,99] | 6,59 [-15,37 a 28,56] | 47,32 [11,61 a 83,03] |
| Cambiantes | 7 | 6 | -0,13 [-0,64 a 0,39] | -8,18 [-29,89 a 13,54] | 35,84 [3,30 a 68,37] |
| Estables | 8 | 12 | 1,18 [-3,89 a 6,25] | -2,38 [-22,83 a 18,07] | 30,41 [2,61 a 58,21] |
| Cambiantes | 8 | 4 | -0,73 [-1,70 a 0,23] | 7,80 [-1,90 a 17,50] | 32,64 [10,81 a 54,47] |
| Estables | 9 | 11 | 0,96 [-1,51 a 3,43] | 0,94 [-15,00 a 16,87] | 22,91 [-2,99 a 48,82] |
| Cambiantes | 9 | 5 | -0,42 [-0,86 a 0,01] | 6,30 [-6,37 a 18,97] | 8,31 [-10,55 a 27,17] |
| Estables | 10 | 13 | 7,93 [-4,11 a 19,97] | -3,06 [-21,99 a 15,86] | -2,96 [-23,24 a 17,32] |
| Cambiantes | 10 | 5 | 0,35 [-0,87 a 1,58] | 8,35 [-1,37 a 18,06] | 16,13 [-0,18 a 32,45] |

## Interpretación

- En 80.000 manos con perfiles estables de 3 a 10 plazas, se recuperaron 2,42 BB/100 de cobros y se perdieron 0,47 BB/100 adicionales frente a 074. El margen neto de +1,95 apenas excluye cero. Al limitar cada retorno a ±20 BB quedó +0,47.
- Con perfiles cambiantes hubo apenas 30 manos con pagos recuperados en 80.000. El efecto neto fue −0,02 BB/100 y con tope fue −0,12.
- Frente a 073, al excluir el 0,1 % de diferencias más favorables, el resultado se vuelve negativo en ambos regímenes. Los resultados por tamaño también varían. El promedio contra RC040 incluye una ventaja importante en cuatro plazas.
- La próxima prueba debería reunir más decisiones cercanas al precio de pago, registrar las apuestas posteriores y medir por separado qué pasa cuando quedan jugadores por hablar. Reservar repartos nuevos para confirmar los resultados. No extrapolar a Slumbot o HoldemBot.

## Reproducción

[Implementación](https://github.com/ProjectGenesisAssets2/genesis-equipment-assets/blob/fd6590752b15d7e5f196b8810c81dc0f9a42c5e1/scripts/dolly075.py) · [Validación](https://github.com/ProjectGenesisAssets2/genesis-equipment-assets/actions/runs/51598348599) · [Agregación](https://github.com/ProjectGenesisAssets2/genesis-equipment-assets/actions/runs/51598926820) · [Métricas](validation075.json)

Los scripts valid075.py y report075.py se ejecutan con los flujos homónimos de la rama research-dolly074. Para repetir la agregación sobre otra ejecución se debe cambiar el identificador de descarga del flujo. Los registros por mano dependen de la retención de artefactos de GitHub.
