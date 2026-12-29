# Prueba secuencial de riesgo

Motivo. La primera EV mostró 201 stacks perdidos ante HoldemBot en 10000 manos, frente a 65 de Final y 68 de 076. Se registra esta hipótesis después de abrir la primera muestra. Ningún reparto de prueba entra en el entrenamiento.

Se conserva el mismo codificador, menú legal, datos de entrenamiento y método de selección de penalización por dispersión de las estimaciones. Se cambia el objetivo de cada rama a u(r) = r − min(0,r)² / S, con S en BB igual al stack efectivo al decidir. La pérdida de un stack efectivo añade ese mismo importe como costo durante el ajuste. Es una preferencia experimental por menor riesgo, no el verdadero retorno monetario. En una mano de stacks desiguales S puede ser inferior al stack inicial. La rentabilidad publicada seguirá siendo la suma sin transformar de BB.

Se fija antes de evaluar una réplica completa con semillas de 2100000000 en adelante para sintéticos y 241000000 más el desplazamiento del motor para HoldemBot. Repetir EV original en los mismos repartos junto a las referencias. Comprobar si las pérdidas de stack caen frente a EV original, cuánto retorno se sacrifica y si sigue existiendo ventaja frente a 076. No mezclar ambas campañas ni elegir la mejor muestra por escenario. Slumbot continúa con el primer modelo fijo.
