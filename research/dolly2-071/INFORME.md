# Dolly 071 · Adaptación al limp

**Decisión.** Mantener la 071 como candidata de investigación. Conservar 066 como referencia y RC040 en Fernandito. La ventaja sobre 070 no está demostrada y el margen de no inferioridad frente a 066 no se acreditó para todos los perfiles. No hubo partida nueva contra Slumbot.

## Mecanismo y alcance

La 071 conserva las diez reglas de turn y river de la 070. Solo activa sus dos subidas preflop tras un limp si se cumplen tres condiciones. Deben haberse observado al menos 12 aperturas del rival desde la ciega chica, al menos el 67 % de las últimas 48 aperturas disponibles deben ser limps y la tasa suavizada de resubidas debe ser como máximo del 25 %. La tasa es (1 + resubidas) / (6 + respuestas observadas a una subida tras limp). En ausencia de respuestas vale 1/6. Solo usa acciones observadas en manos anteriores. La ventana se reinicia por sesión. No identifica al adversario por su nombre ni conoce sus cartas.

Los datos describen tendencias de apuesta. No se estima por separado la frecuencia de faroles. La regla puede tardar en detectar una trampa y está condicionada por las veces en que Dolly decide subir. No está validada para mesas de más de dos personas.

## Protocolo

Se corrigió la prueba de rotación de ciegas y se reinició el entrenamiento. Las ejecuciones finales usaron 40 bloques por serie, 20 minutos máximos por proceso, cartas y posiciones iguales entre versiones y memorias independientes. Se compararon cinco configuraciones en 200.000 repartos, con penalizaciones por riesgo de deterioro. Se congeló la elegida antes de medirla en otros 200.000 repartos y en 120.000 adicionales de sensibilidad. Son 520.000 repartos en total, sin multiplicar por las variantes evaluadas.

Las sesiones de estilo fijo duraron 200 o 1.000 manos. En los controles cambiantes el estilo varió cada 200 manos sin avisar al agente. El control sin las nuevas subidas usa la política de turn y river de 070 y conserva la memoria previa de 066. Desactivar la subida y aplicar siempre la subida son dos referencias distintas. La 070 completa representa la segunda.

## Diferencias de 071 en BB/100

| Prueba | Manos | vs. 066 | vs. 070 | vs. política sin las dos subidas |
|---|---:|---:|---:|---:|
| Seis perfiles fijos | 120.000 | +25,71 | −1,07 | +14,17 |
| Cambios de estilo | 40.000 | +23,29 | +0,28 | +11,51 |
| RC040 | 40.000 | +89,56 | −1,26 | +56,06 |
| Limp con trampas | 40.000 | +16,48 | −2,45 | −4,24 |
| Limp permisivo | 40.000 | +29,53 | −0,64 | +17,52 |
| Alternancia de ambos | 40.000 | +32,30 | −2,70 | +15,63 |

Los intervalos aproximados del 95 % usan bloques completos. En los seis perfiles fijos el intervalo de 071 menos 066 es +18,63 a +32,80, y el de 071 menos 070 es −2,66 a +0,52. Frente a 066 ganó 39 de 40 bloques, con 573 pérdidas de stack completo frente a 567 de 066. El promedio favorable no implica menos pérdidas extremas.

El perfil 2 estuvo prácticamente desactivado para las dos subidas nuevas, con 4 manos habilitadas y 0 intervenciones preflop en 20.800 manos. Su diferencia con 066 fue −0,53, intervalo −5,30 a +4,23. El perfil 6 también deja incertidumbre, con intervalo −12,42 a +26,51. El umbral propuesto del plan es −5. Frente a HoldemBot el cambio fue +4,74, intervalo −1,65 a +11,13. Estas son diferencias de rendimiento sobre los mismos repartos, no saldos absolutos.

En el control de trampas hubo 1.797 intervenciones preflop y en el permisivo 7.670. Al alternarlos, la diferencia frente a 070 fue −11,43 en las primeras 50 manos tras cada cambio y −2,63 en las últimas 50. Ambos intervalos incluyen cero. Son ventanas exploratorias y no manos adicionales.

**Siguiente prueba propuesta.** Comparar la ventana de 48 con un detector de cambios recientes y una estrategia que reduzca temporalmente las subidas ante evidencia de resubidas. Usar semillas nuevas. No seleccionar una regla a partir del identificador de perfil. Para 072, separar memoria por adversario y validar el cambio de asiento antes de activar una adaptación multijugador.

[Política y selección](policy071.json) · [Datos e identificadores de ejecución](validation071.json) · [Código](../../scripts/train071.py)