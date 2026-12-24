# Dolly 069 · Tamaños de apuesta y all-in

**Decisión.** Conservar 066 como referencia y 069 completa como candidata. RC040 sigue en Fernandito. La 069 mejoró el promedio, pero el perfil 2 no superó el margen de no inferioridad de −5 BB/100 del plan. No hubo una serie nueva en Slumbot.

## Entrenamiento

200.000 repartos simulados. Se evaluaron 266.529 alternativas en 58.525 decisiones de 53.841 manos, incluyendo 4.911 iniciativas de all-in. Para cada mano se comparó la primera oportunidad elegible y también cualquier all-in posterior, manteniendo cartas y semilla de respuesta. Los efectos de dos decisiones en la misma mano no se sumaron como ganancias. Cada alternativa tuvo una continuación por reparto durante el entrenamiento. Las 64 continuaciones por alternativa se reservaron para una muestra adicional de 240 situaciones.

El filtro exigió 120 ejemplos, una ganancia media superior a 3,5 errores estándar por bloques, saldo favorable al limitar resultados a ±20 BB y apoyo de al menos tres perfiles. De 162 combinaciones con muestra suficiente se seleccionaron dos. El primer cambio aplicable por mano tiene prioridad. Las franjas de equity usan la referencia frente a cartas aleatorias de la 066.

- En flop, ante una apuesta y con equity de 70 % a menos de 85 %, pagar en lugar de la resubida sin all-in propuesta, cuando el pago sea legal.
- En turn, ante una apuesta y con equity de 85 % a menos de 95 %, elegir una resubida de 1,5 veces el pozo después de igualar, cuando los límites lo permitan y la jugada original sea otra resubida sin all-in.

## Pruebas con política congelada

Cada prueba usa 100.000 repartos compartidos entre referencia y candidata, con seis perfiles, incluido HoldemBot, más 20.000 repartos aparte frente a RC040. Las dos pruebas usan semillas diferentes. Intervalos aproximados del 95 % sobre 20 bloques emparejados. Resultados positivos favorecen a la candidata sobre la 066.

| Cambio | Ambos ajustes | Solo turn |
|---|---:|---:|
| BB/100 frente a los seis perfiles | +3,4445 | +1,496 |
| Intervalo | +0,3816 a +6,5074 | −0,2163 a +3,2083 |
| BB/100 con saldo limitado a ±20 BB por mano | +0,923 | −0,036 |
| BB/100 ante RC040 | +4,965 | −2,195 |
| BB/100 ante HoldemBot | +5,9652 | −2,3861 |
| BB/100 ante perfil 2 | −6,247 | +3,735 |

En la primera prueba cambiaron 760 decisiones de flop y 564 de turn. Las iniciativas de all-in bajaron de 2.287 a 2.198, las pérdidas completas de 492 a 460 y las victorias completas de 1.243 a 1.231. El perfil 2 dio un intervalo de −16,1176 a +3,6236 BB/100. Es una señal de riesgo, sin evidencia concluyente de deterioro. Las dos pruebas no permiten atribuir la diferencia entre ellas exclusivamente al flop.

## Sensibilidad

En 36.000 repartos adicionales se seleccionaron 80 casos por grupo, con 64 respuestas por alternativa y cartas privadas fijas dentro de cada situación. Son 43.840 continuaciones, con ocho perfiles de respuesta. Algunos perfiles son deterministas. Estas respuestas no equivalen a repartos independientes ni estiman directamente el rango real de Slumbot.

El entrenamiento principal no generó all-ins nuevos admisibles desde las jugadas elegibles. Se examinó aparte el salto de pagar a ir all-in. Ganó valor en 32 de 80 casos y perdió 13,58 BB en promedio frente a pagar. En otros 80 casos de all-in original ninguna alternativa de menor tamaño obtuvo una media positiva en los casos aplicables. Los cambios elegidos de flop y turn dieron −5,97 BB en 44 situaciones y +5,24 BB en 36 respectivamente. No generalizar estas medias de una muestra seleccionada.

**Próximo control.** Comparar 066, 069, solo flop y solo turn en exactamente los mismos repartos. Priorizar el perfil 2 y separar manos por posición, precio de la resubida y proyecto. Preservar la 066 hasta resolver la incertidumbre.

[Datos y ejecuciones](validation069.json) · [Política](policy069.json) · [Plan](../dolly2-066/PLAN_DOLLY_FINAL_R01.md)