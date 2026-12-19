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
Resultado de 017 pendiente de completar en este documento.
