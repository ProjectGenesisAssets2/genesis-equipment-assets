# Dolly 073 · Candidata experimental multijugador

**Decisión.** Conservar RC040 en Fernandito. La 073 merece pruebas de integración en una copia. Falta comparar con la implementación real del cliente, revisar el tiempo de decisión y confirmar la estabilidad ante adversarios distintos. No se usaron partidas nuevas de Slumbot.

## Implementación

[Motor](../../scripts/dolly073.py) · [Adaptador](../../scripts/adapter073.py) · [Parámetros](policy073.json) · [Resultados por tamaño y ejecución](validation073.json)

- Parte de RC040 y usa un historial de hasta 48 manos observadas por identidad para un máximo de nueve rivales. Al salir del grupo activo se descarta el historial. Las tasas suavizadas de agresión, pago inicial y abandono, junto con la acción visible, modifican las señales de decisión. El asiento se actualiza antes de cada mano.
- Usa 64 muestras de un mazo común sin reemplazo. Ante señales de fuerza, aumenta la probabilidad de asignar al rival la mejor de dos combinaciones candidatas. Es una aproximación heurística. Calcula la equity frente a cada rival, y por separado la fracción esperada de cada pozo según los jugadores elegibles y los empates.
- El escenario de pago supone que los jugadores activos igualan el importe vigente hasta sus respectivos stacks. Respeta aportes de retirados y excluye importes que Dolly no puede ganar. La estimación neta por tramo descuenta solo el pago nuevo. No predice exactamente las apuestas futuras.
- También se consideran posición, jugadores pendientes, limps, fracción comprometida, probabilidad aproximada de presión y all-ins visibles. Solo se admite un cambio por mano. Se conserva la acción base si no hay una alternativa respaldada.
- Se compararon 145.977 alternativas en 98.352 manos seleccionadas de 180.000. La selección usó cinco particiones por grupos de 250 manos, con regresión regularizada sobre el cambio en fichas y el cambio limitado a ±20 BB por resultado. Dos tipos de intervención pasaron el filtro, ambos preflop frente a un costo donde RC040 se retiraba. La alternativa es pagar o subir el pozo. No hay una nueva política de apuestas postflop.

## Prueba emparejada

Se reiniciaron los stacks por mano. Cada escenario usó 10.000 repartos independientes por tamaño de mesa, con las mismas cartas y posiciones entre políticas. Los números son diferencias frente a RC040 en BB/100. Las bandas de incertidumbre aproximadas se calcularon por bloques de 250 manos. Las pruebas no representan torneos ni jugadores humanos.

| Asientos | Perfiles fijos | Perfiles cambiantes | Asientos y stacks aleatorios |
|---|---:|---:|---:|
| 2 | -0.17 | -0.06 | 0.10 |
| 3 | 5.50 | 2.03 | 7.18 |
| 4 | 130.70 | 82.96 | 54.61 |
| 5 | 25.55 | 2.27 | 9.69 |
| 6 | 11.23 | 14.60 | 37.62 |
| 7 | 41.51 | 32.19 | 21.37 |
| 8 | 32.93 | 41.32 | 26.52 |
| 9 | 19.52 | 7.57 | 22.04 |
| 10 | 13.04 | 17.37 | 5.83 |
| **6 a 10** | **+23,65** | **+22,61** | **+22,68** |
| **2 a 10** | **+31,09** | **+22,25** | **+20,55** |

En 6 a 10 asientos los intervalos fueron [12,92, 34,38], [14,83, 30,38] y [15,67, 29,68]. Al limitar cada resultado a ±20 BB, la ventaja en esas mesas bajó a +0,24 y +2,80 en las dos primeras series. La primera incluye cero. Gran parte de la ganancia provino de pozos grandes. El promedio positivo no acredita mejora en cada tamaño. En duelos hubo muy pocas intervenciones.

En las primeras 180.000 manos de evaluación hubo 485.348 decisiones y 6.442 intervenciones. De ellas 5.771 fueron pagos y 671 subidas. Hubo 289 intervenciones ante varios limps y solo 4 en situaciones con varias capas de aportes previstas. Aunque se comprobaron 3.191 manos con pozo secundario, no hay evidencia suficiente para atribuir una ventaja al cálculo por capas.

En mesas grandes con perfiles cambiantes el diferencial con memoria frente a la misma 073 sin historial fue −3,81 BB/100. En la prueba aleatoria fue +3,01, con intervalo que incluye cero. Reducir la memoria a 12 observaciones dio −0,54 frente a la de 48 en la prueba aleatoria de mesas grandes. No se sustituyó la ventana original.

## Uso experimental

Con las dependencias del flujo de validación y scripts en la ruta de Python, crear una instancia de Dolly073 por mesa y jugadora. Llamar a start con identidades únicas, D para la propia jugadora, stacks enteros positivos y ciega grande. Pasar a action solo cartas propias, mesa, índices retirados, aportes acumulados, menú legal y secuencia pública de la mano. Terminar con end, el saldo neto en fichas y el historial completo. El motor anfitrión conserva la responsabilidad de los importes, derechos de resubida y reparto. Los códigos 0, 1, 2 y 3 corresponden a retirarse, pasar o pagar, subir el pozo e ir all-in. Usar snapshot entre manos.

El adaptador Python se verificó contra el simulador en 11.250 repartos nuevos, 31.058 decisiones y 379 cambios. Las acciones y estados coincidieron. La equivalencia con el cliente de Fernandito sigue pendiente. OpenSpiel reparte fracciones para los empates y el reparto entero se comprobó por conservación. Revisar la prioridad de fichas impares del cliente antes de publicar.