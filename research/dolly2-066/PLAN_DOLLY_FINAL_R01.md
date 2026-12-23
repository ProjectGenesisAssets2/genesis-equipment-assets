# Dolly Final · Plan integral de entrenamiento R01

23 de diciembre de 2026 · Fernandito · Texas Hold’em con fichas virtuales

**Decisión propuesta.** Conservar RC040 en el juego. Partir de 066 congelada, comparar cada candidata contra su versión anterior y mantener 066 como control común. La etiqueta Final se reserva para una candidata que pase las pruebas del juego y reciba aprobación de Gabriel. Este documento propone experimentos y umbrales. No certifica resultados futuros.

## 1. Qué tiene que aprender

Maximizar las fichas netas a largo plazo frente a rivales variados. Perder barato significa evitar comprometer fichas cuando continuar tiene menor valor esperado que retirarse. Ganar caro significa elegir el tamaño que más rinde considerando cuánto paga, resube o se retira el rival. No premiar por porcentaje de manos ganadas, cantidad de folds ni cantidad de all-ins.

### Punto de partida comprobado

[Resultados de 25.000 manos](bench5k.json) · [Auditoría](https://github.com/ProjectGenesisAssets2/genesis-equipment-assets/actions/runs/51459505041) · [Modelo 066](../../scripts/train066.py) · [Política 066](policy066.json)

Cada fila contiene 5.000 manos. Se normalizan 100 F por ciega grande. BB/100 expresa ciegas grandes netas por 100 manos. Los intervalos son aproximados, calculados sobre 25 sesiones de 200 manos.

| Jugadora | Rival | Neto F | BB/100 | Intervalo 95 % |
|---|---|---:|---:|---:|
| 066 | RC040 | +2.188.600 | +437,72 | +340,47 a +534,97 |
| 066 | HoldemBot | +380.500 | +76,10 | +3,47 a +148,73 |
| 066 | Slumbot | −148.421 | −29,68 | −67,97 a +8,60 |
| RC040 | HoldemBot | −525.600 | −105,12 | −183,05 a −27,19 |
| RC040 | Slumbot | −306.600 | −61,32 | −113,63 a −9,01 |

Las dos series de Slumbot usaron repartos distintos. La superioridad sostenida frente a Slumbot sigue abierta. Verificar también el rendimiento de RC040 en su adaptador de comparación frente a la implementación de Fernandito antes de extrapolar el duelo.

**Descomposición del saldo de 066 frente a Slumbot.** Las 34 manos en que Dolly inició el all-in sumaron +11.594 F, incluidas las victorias por abandono. Las cinco manos donde pagó y ganó o perdió las 20.000 F completas sumaron −60.000 F. Las restantes sumaron −100.015 F. Estas cifras describen manos enteras. Para atribuir un error a una decisión hay que comparar alternativas desde ese instante. Los folds sin cartas reveladas quedan sin etiqueta de victoria o derrota hipotética.

## 2. Experimentos en orden

Cada fila es una candidata experimental. Si falla, conservar el último control aprobado. Volúmenes iniciales propuestos, ampliables con un diseño nuevo si faltan ejemplos. Una sesión corta nunca elige por sí sola la versión ganadora.

| Etapa | Pregunta | Trabajo y evidencia para avanzar |
|---|---|---|
| 067 · Auditoría | ¿La jugada enviada es la que eligió el cerebro? | Reprocesar las 5.000 manos de 066 contra Slumbot si siguen disponibles. Reconstruir por calle propuestas, modificaciones y acción final. Verificar posiciones, unidades, apuesta mínima, stack efectivo, empates y saldo. Desglosar las 34 iniciativas, los pagos y los pozos intermedios. Guardar casos de regresión. |
| 068 · Defensa | ¿Cuándo pagar o retirarse? | 200.000 repartos base. Comparar equity uniforme, modelo 066 y modelo condicionado por secuencia y tamaño de apuestas. Separar all-in preflop, pagos que cierran la acción y decisiones con apuestas futuras. Medir calibración y valor de los folds ante rivales que farolean poco y mucho. |
| 069 · Ataque | ¿Cuándo empujar todas las fichas y cuándo cobrar menos? | 200.000 repartos base. Comparar check, call, fold y apuestas legales de ¼, ½, ¾, 1 y 1,5 pozos, más all-in. Eliminar tamaños duplicados y montos que excedan el stack efectivo. Medir ganancias de apuestas pagadas, abandonos inducidos, costo de resubidas y valor perdido por apostar de menos. |
| 070 · Mano completa | ¿En qué calle empezó el error? | 200.000 repartos base. Analizar apertura, defensa de ciegas, limp, 3-bet, 4-bet, proyectos, valor fino y faroles. Desde cada pozo grande retroceder hasta el primer desvío con evidencia. Incluir una muestra aleatoria de pozos chicos y medianos. Comparar con 068 y 069 por separado y combinadas. |
| 071 · Adaptación | ¿Mejora ante rivales nuevos y cambios de estilo? | 200.000 repartos base. Liga contra versiones congeladas y perfiles diversos. Reservar familias completas de rivales para validación. Comparar memoria activada y desactivada, cambios de asiento, rival y estilo, y sesiones de 200 y 1.000 manos. |
| 072 · Multijugador | ¿Funciona con 2 a 10 participantes? | Primera barrida de 10.000 manos por tamaño de mesa. Ampliar las configuraciones críticas según precisión. Rotar posiciones, probar stacks de 20, 50, 100 y 200 BB, stacks desiguales, pozos secundarios, empates, abandonos y jugadores sin fichas. Validar los derechos de resubida. |
| RC Final · Examen | ¿Se puede usar en Fernandito? | Congelar política, parámetros de memoria, código, adaptador y lista de pruebas. Ejecutar el examen independiente del apartado 5. Preparar integración de prueba con retorno inmediato a RC040. |

### Primer entregable de 067

1. Recuperar registros de la [serie 066](https://github.com/ProjectGenesisAssets2/genesis-equipment-assets/actions/runs/51436065752) y del [control RC040](https://github.com/ProjectGenesisAssets2/genesis-equipment-assets/actions/runs/51436490673). Si vencieron, conservar los agregados y obtener registros nuevos identificados por separado. Nunca reconstruir cartas ocultas como si fueran observadas.
2. Registrar por decisión la mano, asiento, calle, pozo antes de actuar, compromiso previo, costo, stack efectivo, tamaños legales, propuesta original, módulo que cambia la acción, equity, precio, acción final y neto. Omitir tokens y credenciales.
3. Comprobar si los módulos posteriores al control de tamaño pueden anularlo. Verificar que una propuesta de 4.000 con ciegas 100/200 respete contexto y stacks. Incluir el caso de 63 % de equity con stacks profundos y cortos. Separar iniciar un all-in de pagar uno.
4. Probar que cambiar cartas ocultas o futuras no cambie la decisión con la misma información visible y semilla de política. Exigir repetición exacta de acciones, cero infracciones y conservación de fichas.
5. Entregar un listado ordenado por frecuencia multiplicada por pérdida esperada evitable, con incertidumbre y tamaño muestral. Si una categoría carece de datos, marcarla pendiente. Si aparece un error de implementación, repararlo y repetir la línea base afectada antes de atribuir ganancias al aprendizaje.

## 3. Método de aprendizaje por decisión

- Evaluar el valor esperado (EV) desde el instante de decisión. Las fichas ya comprometidas quedan fuera del costo adicional. Retirarse vale 0 desde ese punto. Si pagar cierra la acción en un duelo sin comisión, EV de pagar = equity × (pozo antes de pagar + costo) − costo. La equity incluye la fracción de empates. Con más apuestas futuras, usar continuaciones simuladas. En mesas múltiples calcular por pozo elegible.
- Para cada estado seleccionado, clonar la partida y comparar acciones legales con las mismas muestras de cartas y azar del rival. Empezar con 64 continuaciones por alternativa y ampliar hasta 512 en decisiones cercanas o de alto impacto. Simular la reacción del adversario a cada monto. Nunca reutilizar como respuesta cierta la acción que tomó ante otro tamaño.
- En simulación, separar el evaluador que conoce el resultado de la política que solo recibe datos visibles. Generar combinaciones rivales compatibles con bloqueadores y acciones anteriores. Con pocos datos acercar la estimación al promedio poblacional. Registrar la incertidumbre y conservar la decisión de referencia cuando la evidencia resulte insuficiente.
- Incluir ganancias, pérdidas, empates y manos abandonadas. Si se sobremuestrean casos raros, ponderar de nuevo por frecuencia real para estimar rendimiento. Una mano completa cuenta una vez en el saldo. No sumar como ahorros independientes los cambios de varias calles de la misma mano.
- Entrenar fuera de línea. En evaluación permitir únicamente la memoria prevista dentro de cada sesión, con reinicio entre rivales independientes. Guardar política y memoria por separado. Comparar modelos simples antes de ampliar la red. Medir el beneficio marginal de cada módulo desactivándolo por separado.

## 4. Protocolo común y recursos

- Trabajar en ramas de investigación con GitHub Actions y un máximo de 20 minutos por proceso. Fragmentar por sesión y semilla. Guardar prefijos completos al interrumpirse. Verificar la coincidencia del prefijo y reanudar sin duplicar manos. Respetar la capacidad del servicio externo y detenerse ante límites del proveedor.
- Mantener conjuntos separados por semilla, sesión y perfil para entrenamiento, selección y examen. Los 25.000 repartos anteriores son material de diagnóstico. Reservar el examen antes de ajustar reglas. Si el examen motiva cambios, usar otro examen para certificar la siguiente candidata.
- Comparar políticas con repartos idénticos, alternancia de posiciones y memoria independiente cuando se controla el simulador. Frente a Slumbot usar sesiones independientes e intercaladas entre versiones. Registrar resultados separados por adversario, posición y tamaño de mesa.
- Guardar CSV de manos y decisiones, JSON de parámetros y resúmenes, versiones de dependencias, identificadores de ejecución y semilla. Registrar manos válidas, descartes y motivo, duplicados, fallos, tiempo y memoria. Separar repartos originales de continuaciones simuladas.
- Informar BB/100 sin recorte, saldo en F, ganancia y pérdida brutas, bloques de 1.000, resultado sin extremos como diagnóstico, all-ins iniciados y pagados, dinero ya comprometido y calibración por calle. Comparar error cuadrático de probabilidades en estados con resultado verificable. Reportar por separado los escenarios donde se desconoce el desenlace.

## 5. Criterios propuestos de promoción

**Selección interna.** Ejecutar primero 1.000 manos de funcionamiento por entorno. Después comparar cada candidata con el control en 100.000 repartos nuevos compartidos por ambos, estratificados por rival y asiento. Usar intervalos del 95 % por sesiones completas, emparejadas cuando corresponda. Exigir mejora en el objetivo principal predefinido con límite inferior positivo y descartar regresiones relevantes en controles. Margen inicial de no inferioridad propuesto de 5 BB/100 por control clave. Si el intervalo incluye pérdidas mayores, clasificar como inconcluso. Corregir comparaciones múltiples cuando se seleccionen varias candidatas.

**Examen de la candidata congelada.** Repetir como mínimo los cinco cruces de 5.000 manos con partidas nuevas, más un duelo directo con 066. Los cinco cruces originales comparan candidata y RC040 entre sí y a ambas frente a HoldemBot y Slumbot. Para evaluar mejora sobre 066 frente a rivales externos, correr también 066 contra ambos en el mismo protocolo. Son ocho cruces y 40.000 manos de referencia. Fijar el tamaño confirmatorio antes de jugar, usando la variabilidad de los pilotos y el efecto mínimo relevante. Si el tamaño disponible queda corto, informar incertidumbre. No detener el examen tras una racha favorable.

**Dos decisiones distintas.**

- Para afirmar que supera a Slumbot, exigir límite inferior del 95 % mayor que cero en BB/100 sobre una prueba externa independiente y repetir en otra tanda prefijada. Una victoria aislada no alcanza.
- Para reemplazar RC040, exigir ventaja directa reproducible, controles externos sin regresión relevante, pruebas de 2 a 10 jugadores completas, ausencia de acciones ilegales, cero descuadres, paridad entre el simulador y el adaptador del juego, y aprobación de Gabriel. Si solo se validan duelos, mantener el alcance limitado a duelos. No presentar una victoria en duelos como validación multijugador.

**Integración.** Medir latencia mediana y percentiles 95 y 99, memoria y bloqueos en el entorno de Fernandito frente a RC040. Fijar el presupuesto de respuesta con esa medición antes de la prueba de aceptación. Ensayar en una copia con selector de versión, identidad de IA visible, fichas sin valor real y restauración de RC040 probada. No cambiar la versión pública durante la investigación.

**Salida de cada etapa.** Publicar una tabla de resultados, el checkpoint, los casos donde empeoró y una decisión explícita entre avanzar, conservar el control o investigar datos insuficientes. El primer trabajo es 067. La cantidad de manos por sí sola no autoriza una promoción.
