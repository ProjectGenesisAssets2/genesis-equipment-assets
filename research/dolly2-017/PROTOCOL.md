# Dolly 017 — aprendizaje de experiencias jugadas

Preregistro: 4.096 manos nuevas de entrenamiento contra P02 congelado, en ocho
tandas de 512. PPO con referencia de valor aprendida y recompensa en fichas,
normalizada por el stack inicial. No se etiqueta una derrota aislada como error.

Se conserva la red y representación de 010. Como 010 no guardó pesos, se
reconstruye una sola vez su inicialización con la semilla y configuración
originales; no es otro intento de buscar una semilla ganadora. El resultado
inicial se conserva como control sin actualizaciones.

Comparación antes/después en 1.024 repartos nuevos, ambos asientos, separados
del entrenamiento. Se evalúa obligatoriamente la etapa 8, sin seleccionar el
mejor checkpoint por su test. Los resultados de evaluación no entran en
gradientes. Se informa la diferencia pareada y su intervalo, incluso si empeora.
Una sola semilla no establece robustez ni supera la aceptación original.

Experiencias: únicamente observación propia/pública, máscara legal, acción,
probabilidad de comportamiento, valor anterior y retorno final. Los datos
antiguos se archivan para auditoría, no se mezclan como si fueran on-policy.

Se guardan actor, crítico, optimizadores, generadores aleatorios y experiencias
en cada etapa. Los checkpoints en GitHub se cifran mediante OpenSSL CMS con
certificado público; la clave privada está fuera del repositorio, guardada
privadamente. Solo evidence/ se publica como artefacto. Los pesos descifrados
se conservan en los archivos privados del usuario tras verificar sus hashes.

Alcance: heads-up, 400 fichas, ciega 2, cuatro acciones propias, apuestas
originales de P02. Es aprendizaje adaptativo contra P02, no prueba de fuerza
general ni entrenamiento para diez jugadores. Main y P02 no se modifican.
