# Continuidad Dolly — 19 de diciembre de 2026

Base recibida del otro agente: commit e27fc1d068fa5352e8f4094580c6ca290a8323a9.
Los experimentos 013–016 de esa línea son diagnósticos, no políticas jugables.
El borrador local previo llamado 013 no llegó a publicarse; su ciclo de
aprendizaje se publica ahora como 017 para no reutilizar un identificador.

016 terminó sus nueve entrenamientos. El agregador falló porque rglob encontró
27 summary.json: nueve resúmenes propios y 18 heredados de 011/012. Se recuperó
usando exclusivamente dolly2-016-width-*/summary.json del run original
50500150628. No se repitió ninguna red. Recuperación: run 50505825373, éxito.

Resultado recuperado: selección por validación 512; RMSE medio de test en
fichas 158,114 (128), 157,624 (256), 157,124 (512). Son ventajas muestreadas de
una política uniforme: esa diferencia no demuestra fuerza de juego. No se
introduce simultáneamente un cambio de ancho en 017, para aislar la adaptación.

017: run 50505825414, commit cdc9ed93cb9a1786bce2d3a1708a2ae78f89e220.
4.096 manos nuevas de aprendizaje por retorno en fichas contra P02 congelado;
ocho actualizaciones de política con crítico. La versión inicial y la etapa 8
se prueban en 1.024 repartos nuevos con ambos asientos. Test separado, sin
seleccionar checkpoints por rendimiento de test. Una derrota no es por sí sola
una etiqueta de error; el estimador utiliza retorno menos valor esperado.

Almacenamiento: los estados aprendidos incluyen actor, crítico, optimizadores,
experiencias y generadores aleatorios. Los artefactos públicos contienen solo
checkpoints cifrados. La clave privada queda fuera del repositorio. La
restauración comprueba que los pesos coinciden con el modelo final.

No integrar en producción ni extrapolar a mesas de diez jugadores sin validar.
## Resultado comprobado de 017

El job alcanzó su límite de veinte minutos durante la evaluación final. El
entrenamiento sí completó las ocho tandas: 4.096 manos y 9.284 decisiones. Los
nueve checkpoints, inicial más ocho actualizaciones, se recuperaron del
artefacto 17318020902 (50.719.639 bytes). SHA-256 del ZIP verificado:
`e7fb9aac4d064ca47d278ab51867a7f70d750ca15e032bc51251da6eb80c0425`.

Los archivos se descifraron con la clave propia y se verificó el hash del actor
en cada etapa. Los nueve hashes son distintos. El inicial es exactamente el
de 010: `ff3008e38ed6a61ab9569bba7954e8ad95533a916ca0f394c29ce297f8212629`.
Actor final: `f89bb03d525d809b71eedd66807bc210ea51230ae72b00c9cac63fc8cd3b1d39`.

| Tanda de entrenamiento | Manos | Saldo BB |
|---|---:|---:|
| 1 | 512 | −6.035,5 |
| 2 | 512 | −1.718,5 |
| 3 | 512 | −3.388 |
| 4 | 512 | +1.586 |
| 5 | 512 | −1.950,5 |
| 6 | 512 | +1.316,5 |
| 7 | 512 | −1.437 |
| 8 | 512 | +2.940 |

Son manos de entrenamiento distintas, bajo políticas sucesivas. No constituyen
una comparación pareada ni prueban mejora independiente. No seleccionar la
tanda 8 por ser positiva: ya estaba fijada antes de ejecutar.

La evaluación inicial completó 2.048 manos / 1.024 repartos: −19.256,5 BB,
−940,26 BB/100, IC95% [−1.237,95; −642,57]. La primera evaluación final fue
interrumpida y no produjo CSV completo. Se completó posteriormente sin
reentrenar; consultar el resultado verificado más abajo. No confundir ese
saldo inicial con las manos distintas del piloto 010.

La prueba de aprendizaje exacta elevó la probabilidad de la acción que siempre
paga +1 desde 0,5 a 0,5399148, redujo la de −1 a 0,4600851 y mantuvo cero masa
en acciones ilegales. Esto verifica el sentido de la actualización, no fuerza
de póker. No se certifica mejora contra P02 ni funcionalidad estratégica 2–10.

## Reanudar sin repetir el entrenamiento

Los checkpoints privados conservan actor, crítico, optimizadores, estados
aleatorios y experiencias. `actor-8.npz` contiene exclusivamente el actor
experimental final, extraído sin entrenar ni jugar localmente y con hash igual
al checkpoint. Gabriel autorizó publicar ese actor; quedó disponible en el
repositorio. La clave privada, los optimizadores y las experiencias completas
siguen privados.

Está preparado `scripts/dolly2_evaluate_saved_017.py` y su workflow manual:
carga el actor exacto, comprueba su hash y completa solo la evaluación de las
1.024 parejas originales. No reconstruye ni entrena modelos. Esa evaluación
ya terminó correctamente tras la autorización del usuario.

El límite de tiempo expuso una corrección operativa necesaria: entrenamiento
y evaluación deben ser jobs separados. No relanzar el workflow completo 017.
Conservar el protocolo de etapa 8; no sustituir por un checkpoint elegido con
el test. El informe 016 quedó corregido permanentemente con lectura exacta y
artefactos delimitados, ahora bajo ejecución manual para evitar repeticiones.

## Evaluación final completada y auditada

Run: https://github.com/ProjectGenesisAssets2/genesis-equipment-assets/actions/runs/50510367733
Commit de publicación autorizada: `96fd8f63fc712c9da2de6af5bd8c3461927f89aa`.
115,27 segundos de evaluación; cero actualizaciones de entrenamiento. El
actor cargado coincide con la etapa 8. Pasaron 128 comprobaciones de entradas
invariantes ante cambios de cartas ocultas; historia máxima: 22 eventos.

| Métrica, mismas 2.048 manos / 1.024 repartos | Inicial | Tras aprender |
|---|---:|---:|
| Saldo BB | −19.256,5 | −564,5 |
| BB/100 | −940,26 | −27,56 |
| IC95% BB/100 | [−1.237,95; −642,57] | [−282,95; +227,82] |
| Ganancias brutas BB | 34.097,5 | 24.561 |
| Pérdidas brutas BB | 53.354 | 25.125,5 |
| Ganancias / pérdidas | 0,6391 | 0,9775 |
| Pérdidas de stack completo | 217 | 107 |

Mejora pareada: **+912,70 BB/100**, IC95% **[+667,87; +1.157,52]**.
La diferencia favorece a la versión aprendida en este piloto. El rendimiento
absoluto final sigue siendo negativo y su intervalo incluye cero: no demuestra
victoria contra P02. Tampoco alcanza la razón objetivo de 1,30 ni los 10.000
repartos independientes de aceptación. Solo una semilla de aprendizaje, un
oponente congelado y heads-up; no extrapolar a diez jugadores.

El artefacto 17318134848 se descargó y su SHA-256 coincide con Actions:
`0ade2e7e2ef365abb8e445a524a6a2d3aad9c9f739bbc4d0db3ec3ad19dc8917`.
`scripts/audit_saved_017.py` recalculó los saldos y el intervalo desde los CSV,
verificó coincidencia de repartos/asientos y separación de semillas de
entrenamiento. El test no se utilizó para actualizar ni seleccionar pesos.

Estado: **aprendizaje jugando implementado y mejora observada verificada;
solución competitiva completa pendiente**. Conservar etapa 8 como candidato
experimental, sin integrar en producción. El siguiente trabajo debe partir
de sus pesos y usar nuevas manos de entrenamiento y evaluación; repetir el
test 017 para elegir cambios convertiría esta muestra en datos de validación.
