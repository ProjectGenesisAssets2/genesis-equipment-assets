# Dolly 070 · Decisiones y saldo de la mano completa

24 de diciembre de 2026 · Fernandito

**Decisión de investigación.** Conservar 066 como control y RC040 en Fernandito. La 070 mejora el promedio, pero falla el control del perfil 2. Ninguna versión de esta etapa jugó una serie nueva contra Slumbot.

## Entrenamiento

Se jugaron 200.000 manos base y se evaluaron 781.451 continuaciones alternativas en 426.539 decisiones de 173.678 manos. Se muestreó una cuarta parte de los repartos para preflop y la primera decisión elegible en cada calle posterior. Al cambiar una acción se simuló la respuesta del rival y se jugó hasta el desenlace, manteniendo el reparto y la semilla. Cada prueba continuó con la 066. El entrenamiento permite aprender el resultado final de una decisión temprana, pero todavía no optimiza una secuencia de múltiples cambios simultáneos.

La variable de aprendizaje fue la diferencia de saldo terminal en BB. Se filtraron 282 combinaciones con al menos 120 observaciones. Se exigió media superior a 3,8 errores estándar por bloques, ganancia positiva al limitar los resultados a ±20 BB y apoyo de al menos tres perfiles y del 60 % de los perfiles con muestra suficiente. La política congelada permite el primer cambio seleccionado por mano.

Se seleccionaron dos ajustes preflop, cinco del turn y cinco del river. Las dos reglas preflop sustituyen el check de ciega grande tras un limp por una subida a 3 BB con equity uniforme del 50 % a menos del 60 %, o a 2 BB del 60 % a menos del 70 %. Las otras reglas ajustan las apuestas o el check según posición, fuerza y fichas ya comprometidas. Ninguna regla de flop pasó el filtro. En el control principal hubo 14.578 intervenciones preflop, 4.204 en turn y 2.106 en river.

## Comparación con cartas y posiciones idénticas

100.000 repartos frente a seis perfiles, incluido HoldemBot, y 20.000 aparte frente a RC040. Historial independiente para cada candidata. Diferencias en BB/100 respecto de 066. Intervalos aproximados del 95 % sobre 40 bloques emparejados.

| Política | Cambio promedio | Intervalo |
|---|---:|---:|
| Solo flop de 069 | +0,93 | −1,71 a +3,58 |
| Solo turn de 069 | +1,42 | −0,06 a +2,90 |
| 069 completa | +2,26 | −0,93 a +5,45 |
| 070 | +27,33 | +20,14 a +34,52 |

La 070 superó a la 066 en 35 de 40 bloques. Frente a la 069 ganó 25,07 BB/100 adicionales. En el control RC040 mejoró 104,78 BB/100 frente a 066. En las seis poblaciones, el diferencial al limitar los saldos a ±20 BB fue +4,34 BB/100. Los all-ins iniciados pasaron de 2.333 a 2.546. Las victorias de 200 BB pasaron de 1.257 a 1.372 y las pérdidas de 524 a 532. Al llegar al river había comprometido en promedio 8,59 BB frente a 7,16 BB de la 066. Las manos que llegan al river varían con la estrategia.

## Dónde falla

El control inicial del perfil 2 mostró −7,76 BB/100. Es un rival sintético del simulador, distinto del bot histórico p02. Para aislar la causa se hicieron 40.000 repartos nuevos por rival. Se probaron las cuatro estrategias sobre las mismas cartas y asientos. Cifras relativas a 066.

| Variante | Perfil 2 | HoldemBot |
|---|---:|---:|
| Solo preflop | −11,96 | −3,36 |
| Solo turn y river | −3,34 | −0,33 |
| 070 completa | −15,91 | −3,23 |

En el perfil 2 quitar las reglas preflop recuperó 12,57 BB/100, con intervalo de +6,71 a +18,44. La diferencia de la 070 completa ante HoldemBot es incierta, de −9,06 a +2,61. La alternativa sin preflop aún admite una caída de hasta 7,16 BB/100 ante el perfil 2 dentro de su intervalo, mayor que el margen propuesto de 5. No se promueve ninguna de las dos.

## Prueba adicional y siguiente paso

Se examinaron 461 situaciones seleccionadas de 48.000 repartos adicionales con 64 continuaciones por alternativa, dos acciones y ocho perfiles. Las 59.008 continuaciones mantuvieron las cartas privadas fijas en cada situación. Esta prueba de sensibilidad no representa 59.008 manos independientes. Los resultados por regla aparecen en el archivo de validación.

Para 071, ensayar si conviene subir frente a un limp según la frecuencia observada de limp, abandono, pago y resubida del rival. Partir del check de 066 con poca evidencia y validar con rivales desconocidos y cambios de estilo. Nunca usar el identificador real del rival como entrada.

[Resultados y ejecuciones](validation070.json) · [070 completa](policy070.json) · [070 sin preflop](policy070_post.json) · [Plan](../dolly2-066/PLAN_DOLLY_FINAL_R01.md)