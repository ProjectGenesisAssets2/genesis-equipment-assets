# Dolly Final · Auditoría 067 y ensayo 068

**Decisión.** Mantener 066 como referencia y RC040 en Fernandito. La 068 queda disponible para investigación. La propuesta 069 de estudiar tamaños y all-ins debe partir de la 066.

## Reconstrucción de la muestra histórica

Se reprodujeron 16.944 decisiones de 066 y 21.668 de RC040 en 10.000 manos originales contra Slumbot. Coincidieron las jugadas y los saldos de −148.421 F y −306.600 F. El registro de cada decisión está en decisions067.csv dentro del [artefacto de auditoría](https://github.com/ProjectGenesisAssets2/genesis-equipment-assets/actions/runs/51490102493), sujeto a la retención de GitHub. Los [totales](../dolly2-067/audit.json) quedan en la rama.

Se comprobaron las reglas de tamaño para 63 % de equity, stacks cortos y profundos y 32 pares de estados preflop con las mismas cartas propias en repartos independientes. Es una prueba parcial de información oculta. Las 863 acciones finales distintas de la salida del módulo 060 incluyeron cero subidas finales fuera de los límites de ese control en esta muestra. Los 21 cambios a retirada de 066 no tienen desenlace alternativo observado.

Las 34 iniciativas de all-in sumaron +11.594 F. Los cinco pagos de all-in sumaron −60.000 F. Entre las 4.961 manos restantes, 1.007 con saldo absoluto de 600 a menos de 4.000 F explicaron −64.000 F. El saldo de la mano no mide el error de cada jugada.

En cada mano se analizó una sola vez la primera decisión en que Dolly continuó ante un costo de 6 BB o más. Se comparó retirarse en ese instante con el saldo final real. En los 28 pagos de river de ese grupo, retirarse siempre habría aportado +17.534 F en conjunto. Fue una hipótesis exploratoria elegida entre varias categorías. No permite determinar si habría sido mejor apostar menos en calles anteriores.

## Validación independiente

Se entrenó con 200.000 repartos de simulación y 19.041 observaciones. La 068 agregó señales de subidas por jugador y calle, posición y exposición previa. Solo pudo cambiar pagos o retiradas derivados de propuestas de pago de 6 BB o más en el river. Las demás decisiones conservaron la política de la 066. La validación usó 100.000 manos compartidas, seis perfiles y veinte bloques con memorias independientes. No se jugó otra serie en Slumbot.

| Indicador | Resultado |
|---|---:|
| Cambio de la 068 frente a 066 | −0,531 BB/100 |
| Intervalo aproximado del 95 % | −2,506 a +1,444 BB/100 |
| Error de Brier en 7.521 decisiones caras de river, 066 → 068 | 0,145048 → 0,141953 |
| Nuevas retiradas / nuevos pagos | 77 / 37 |
| Ganancia directa / costo directo de los cambios | +2.788 / −3.402 BB |
| Cambio total del saldo, incluida adaptación posterior | −531 BB |
| Retirarse en los 546 pagos comparables de la 066, manteniendo su historial | −10,027 BB/100 |

El error de predicción bajó en promedio, pero el saldo no mostró una mejora concluyente. La retirada sistemática perdió valor en los escenarios simulados. Falta estudiar si la información del nuevo modelo ayuda en umbrales concretos. La evidencia procede de simulación y no estima por sí sola el efecto contra Slumbot.

[Resultados por perfil y ejecuciones](validation.json) · [Parámetros experimentales](policy068.json) · [Plan](../dolly2-066/PLAN_DOLLY_FINAL_R01.md)
