# Dolly 2.0 — continuidad verificable del trabajo

Fecha: 18/12/2026. Simulador académico Fernandito, fichas ficticias no canjeables.
Repositorio: `ProjectGenesisAssets2/genesis-equipment-assets`.
Rama única: `research-dolly2-academic`. Main, P02 y modelos originales no modificados.

## Hallazgos matemáticos

1. **Ventajas contrafactuales y gradientes:** el recorrido instalado calcula correctamente Q(a) − V en la referencia exacta. Los estimadores Monte Carlo de los 12 conjuntos de información de Kuhn coinciden con sus referencias dentro de las tolerancias registradas. No se identificó un error de signo como causa del comportamiento anterior.
2. **Condicionamiento y ajuste insuficiente:** en el conjunto fijo de Texas, las etiquetas llegan a 450,42 fichas y las predicciones del control bruto solo a unas 7,5 tras 64 actualizaciones. El control exacto de Kuhn demuestra sensibilidad a un mero cambio de unidad de pago. Esto acredita un problema de ajuste numérico; no prueba, por sí solo, que toda decisión estratégica sea incorrecta.
3. **Sobreajuste:** aumentar las actualizaciones reduce el error de entrenamiento y aumenta el error en trayectorias separadas. La normalización aislada no resuelve la generalización. Las etiquetas de Texas son ventajas muestreadas ruidosas, no valores exactos de cada acción.
4. **Defecto independiente en lotes completos:** `ReservoirBuffer.shuffle()` de la dependencia mezcla cada campo por separado; además, la rama de lote completo usa capacidad en lugar del prefijo válido. Se corrigió con una única permutación y recorte a `len(buffer)`. Los ensayos anteriores usaron minibatches; este defecto no explica sus resultados.

## Cambios incrementales

- `scripts/dolly2_math_core.py`: fuerza de mano con información propia y pública, reparto de pozos secundarios, devolución de exceso no igualado, EV de igualar un all-in sin apuestas futuras. El modelo de cartas desconocidas es uniforme: no representa automáticamente el rango condicionado por las apuestas de P02.
- `scripts/dolly2_solver.py`: normalización de pagos, ajuste de lotes completos, probabilidades legales normalizadas y representación experimental de fuerza de mano. La variante `equity` sustituye las 104 identidades de cartas por características derivadas; mantiene la historia de apuestas.
- `scripts/dolly2_fullgame_bridge.py`: conserva las apuestas enteras originales del rival y traduce únicamente las cuatro acciones propias. No trunca historias silenciosamente: rechaza más de 23 eventos.

## Ejecuciones verificadas

| Ensayo | Evidencia | Resultado y alcance |
|---|---|---|
| 006 | https://github.com/ProjectGenesisAssets2/genesis-equipment-assets/actions/runs/50301164636 | 2 réplicas completadas; referencias exactas, gradientes y ajuste sobre datos congelados. Mismo hash de datos en runners Intel y AMD. Esto no demuestra identidad de pesos entrenados entre CPUs. |
| 007 | https://github.com/ProjectGenesisAssets2/genesis-equipment-assets/actions/runs/50301963865 | Pozos exactos y empates; 180 showdowns con stacks desiguales, 2–10 jugadores; 90 modificaciones de cartas ocultas sin cambiar entradas. |
| 008 | https://github.com/ProjectGenesisAssets2/genesis-equipment-assets/actions/runs/50302533672 | 6 ensayos heads-up completos y prueba de ejecución del solver por separado para 2–10 jugadores. Las pruebas multijugador son de cuatro iteraciones: no acreditan fuerza estratégica. |
| 009 | https://github.com/ProjectGenesisAssets2/genesis-equipment-assets/actions/runs/50303302161 | 512 manos de comparación entre motores; 1.477 tensores idénticos; 172 estados con apuestas intermedias válidas. Historia máxima observada: 20. |
| 010 | https://github.com/ProjectGenesisAssets2/genesis-equipment-assets/actions/runs/50368962118 | Prueba nueva contra P02 congelado; consultar el resultado agregado al final de este documento. |

## Resultado 008: rival sintético uniforme, no P02

4.096 manos por ejecución: 2.048 repartos y ambos asientos. Los seis ensayos comparten repartos.

| Semilla | Control normalizado, saldo BB | Variante equity, saldo BB | Diferencia BB/100 |
|---|---:|---:|---:|
| 918200 | 14.935,5 | 25.073,5 | +247,51 |
| 918201 | 13.728,5 | 17.779,0 | +98,89 |
| 918202 | 11.720,5 | 15.621,0 | +95,23 |

Media de diferencias: +147,21 BB/100. Bootstrap exploratorio cruzado por repartos y semillas, 5.000 réplicas: IC95% [-83,92; +389,88]. Solo hay tres semillas. La mejora observada en los tres controles es prometedora, pero el intervalo incluye cero. No contar los seis ensayos como seis conjuntos independientes de repartos.

Los CSV se descargaron y emparejaron por `pair`, `seat`, `deck_seed`. Sus sumas coinciden con los registros de Actions. `scripts/analyze_008.py` reproduce el análisis sin entrenar modelos.

## Restricciones que siguen vigentes

- Todos los entrenamientos y pruebas de juego se realizaron en GitHub Actions; límite de 20 minutos por job. Localmente solo edición, compilación sintáctica y análisis de evidencia ya generada.
- No se publicaron pesos ni se integró el candidato en el juego. Estos ensayos no generan pesos descargables; preservan hashes, semillas, código y resultados. Para una entrega de pesos debe establecerse almacenamiento privado antes de ejecutar el siguiente entrenamiento.
- Los modelos son específicos del número de jugadores. Compatibilidad de ejecución 2–10 no equivale a una estrategia entrenada y validada para todas las mesas.
- En las características del solver multijugador, la fuerza de mano de referencia usa el tamaño total de mesa, no el número de rivales aún activos. No usar la prueba de ejecución como certificación de ese modelo de decisión.
- El solver experimental utiliza stacks de 400 y ciega grande de 2. No generalizar sin pruebas a stacks/ciegas variables.
- La aceptación original contra P02 sigue siendo ganancia bruta/pérdida bruta ≥1,30, límite inferior IC95% de ganancia−1,30×pérdida positivo y ≥10.000 repartos pareados independientes, con legalidad y privacidad válidas. El piloto 010 tiene 1.024 repartos y una semilla nueva predeclarada, 923900: no es una prueba final de aceptación.
- No repetir 003–009 salvo regresión justificada por cambios. Consultar siempre ejecuciones activas antes de lanzar otro trabajo.

## Resultado 010

Pendiente de incorporación desde los registros reales de GitHub Actions. No interpretar esta línea como una ejecución exitosa ni como evidencia competitiva.
