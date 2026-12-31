# Segunda hipótesis y contraste independiente

La prueba inicial ya mostró una regresión en los dos duelos con el mismo modelo de rangos. En HoldemBot la estimación de la diferencia con Downside fue −12,19 BB/100 con intervalo que incluye cero. En el duelo con Final fue −62,24 [−96,99 a −27,49]. El diagnóstico motivó una segunda prueba. Ninguna mano de esos duelos entra en el ajuste.

En la segunda variante se reemplaza la mezcla aleatoria por tres ajustes de ventaja condicional que separan los tres dominios de generación. Para cada acción se toma la menor de sus tres predicciones. La propuesta de Downside tiene diferencia cero y prioridad en empates. Una acción solo la sustituye si las tres predicciones son positivas y alcanza el máximo de los mínimos. Se conserva riesgo cero. No se eligen hiperparámetros con la segunda muestra.

Evaluar con nuevas semillas 4400000000 en OpenSpiel y 4260000000 y 4265000000 en los duelos. Controles Downside y primer ajuste 2.1. Contraste principal de nuevo frente a Downside con HoldemBot en 5.000 mazos espejados. Segundo duelo y 36 celdas de 2 a 10 jugadores. Conservar todos los resultados independientemente del signo. La coincidencia de los regresores no garantiza transferencia a un rival nuevo. Esta variante sigue siendo una política única con el mismo codificador de observaciones.
