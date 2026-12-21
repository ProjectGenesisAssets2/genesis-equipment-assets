# Fernandito · Dolly 032 y prueba 033

[Entrenamiento y evaluación](https://github.com/ProjectGenesisAssets2/genesis-equipment-assets/actions/runs/50782573596) · [Diagnóstico](https://github.com/ProjectGenesisAssets2/genesis-equipment-assets/actions/runs/50783553925) · [Slumbot](https://github.com/ProjectGenesisAssets2/genesis-equipment-assets/actions/runs/50783050141)

## Revancha

Dolly 032 jugó 200 manos consecutivas contra el servidor de Slumbot con memoria inicial vacía, 100 por posición y 200 ciegas grandes por mano. Ganó 107, perdió 91 y empató 2. Ganancias brutas de 52.700 fichas y pérdidas de 41.150. Neto +11.550 (+115,5 BB). Saldo en ciega chica +15.250 y en grande −3.700. Se reprodujeron las 690 decisiones y se verificaron las actualizaciones de memoria, apuestas y liquidaciones compatibles con el historial. Los resultados al mostrar cartas provienen del servidor.

La mano 32 con A♠ A♣ aportó 20.000 fichas al ir all-in antes del flop. Las demás sumaron −8.450. Intervalo t orientativo del 95 % de −152,52 a +268,02 BB/100 alrededor de +57,75, suponiendo independencia entre manos pese a la adaptación. La muestra no acredita una ventaja estable ni permite comparar directamente con 031 por los repartos diferentes.

Slumbot se retiró 93 veces. Dolly se retiró 64 veces. La tabla modificó 124 acciones en 93 manos. Estas sumaron −10.100. En 89 el primer cambio ocurrió en el turn (−9.500). Es un grupo seleccionado por la situación y las cartas. Se desconoce el resultado alternativo de esas manos.

## Entrenamiento

Se conserva el modelo 030 y se agrega una tabla aprendida en 32.000 repartos contra cuatro rivales simulados. Se compararon continuaciones desde las decisiones originales con los mismos repartos y azar por turno. Se eligieron cambios con al menos 120 repartos y mejora media superior a dos errores estándar como filtro de entrenamiento. Siete reglas pasan de check a apuesta de aproximadamente medio pozo en turn o river y una permite pagar en river. No hubo modificación de pesos neuronales.

Evaluación con 16 sesiones de 1.000 manos nuevas por rival. Las dos versiones parten de las mismas cartas y mantienen memorias propias. Saldos en BB. Diferencia en BB/100 con intervalos t por sesión del 95 % sin ajuste por comparaciones múltiples.

| Rival | 030 | 032 | Diferencia e intervalo |
|---|---:|---:|---|
| HoldemBot | 26.666 | 29.856 | +19,94 [8,88 a 30,99] |
| Simulado 1 | 43.684 | 36.812 | −42,95 [−71,15 a −14,75] |
| Simulado 2 | 21.495,5 | 26.110,5 | +28,84 [19,84 a 37,85] |
| Simulado 4 | 9.667 | 15.230 | +34,77 [28,02 a 41,52] |

Neto conjunto +108.008,5 frente a +101.512,5. Pérdidas de la pila completa 454 frente a 437. Las estrategias simuladas participaron en entrenamiento con otros repartos. En el diagnóstico del perfil 1, quitar las apuestas nuevas del turn elevó el saldo a 45.185 y redujo las pérdidas completas de 117 a 101. Es una exploración sobre los mismos repartos y requiere confirmación independiente. Conservar 030 y 032 por separado. Sin pruebas multijugador ni cambios en main.

## Verificación

Extraer model032, result032, result032-diagnose y live033 en carpetas homónimas. Ejecutar scripts/audit032.py, scripts/audit_variants032.py y scripts/audit033.py desde la raíz. SHA-256 de all.json `f4f15d01776c1d7330649660137e7d442448d940f9959b523739a039cce75f9e` y de live033.json `8a2a0b4a093e7eb02f8871e5df79a61e88999f697708958f7e04ef858bd116f0`.
