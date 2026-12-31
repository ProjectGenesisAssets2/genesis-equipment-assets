# Segunda prueba fijada después del primer duelo

En el primer ensayo a 200 BB Value perdió 146 stacks contra Final, frente a 34 de Downside. La media fue −38,13 frente a +23,13 BB/100 en ese duelo. Con HoldemBot las medias respectivas fueron +52,89 y +77,49. No se elige la muestra más favorable. Se conservan los resultados de ambos ensayos.

Repetir el mismo ajuste, cambiando únicamente la etiqueta por la diferencia de utilidad entre alternativa y acción pasiva. Se usa la función anterior de Downside u(x) = x − min(0,x)² / stack efectivo al decidir. Los hiperparámetros se vuelven a elegir con el mismo criterio de BB reales en desarrollo. Publicar el par seleccionado y las huellas. El modelo y los datos sintéticos de ajuste son compartidos por los tamaños. No usar decisiones de evaluación en los ajustes.

Validación con nuevos repartos desde 2400000000 en OpenSpiel, 381000000 para HoldemBot y 392000000 para Final, nueva distribución de identidades por bloque. Mantener 27 paneles, 5.000 mazos espejados en cada duelo y los mismos criterios de intervalos. Comparar Risk a Value para aislar el cambio, a Downside, EV, Final y 076 en cada muestra. Principal de transferencia de nuevo frente a Downside con HoldemBot. Los resultados de Slumbot históricos solo permiten analizar acciones registradas. No dan un contraste directo de rentabilidad de los nuevos modelos.
