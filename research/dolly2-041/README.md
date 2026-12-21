# Dolly 041 · Integración experimental para Fernandito

Solo para fichas ficticias y con Dolly identificada como IA. Mantener aislado de los saldos del portal. Python 3.11, numpy 2.4.6 y eval7 0.1.10 para la mesa de apuestas restringidas. Para ejecutar el control agregar open_spiel 2.0.2 y usar PYTHONPATH=scripts python -B scripts/check041.py en la raíz del paquete.

Usar dolly041.Table con el contrato de research/dolly2-040/README.md. Las memorias tienen versión 41. Una instancia por mesa y bot. Con dos jugadores se usa la política básica para el menú reducido. Para el protocolo especializado mano a mano de 200 ciegas se conserva dolly035.Dolly y su documentación en research/dolly2-035.

## Puente local para el servidor

Ejecutar python -B scripts/bridge041.py como proceso hijo de confianza por bot. Enviar un objeto JSON por línea y esperar una respuesta antes de cada operación. Ejemplo de inicio con tres jugadores.

```json
{"op":"init","n":3,"identity":"partida1-bot1"}
{"op":"begin","seat":2,"stacks":[100,200,300],"bb":2}
{"op":"decide","hole":[48,49],"board":[],"folded":[],"paid":[1,2,0],"legal":[0,1,2,3]}
```

Usar result únicamente si ok es verdadero. El árbitro vuelve a validar el movimiento. Repetir decide por turno propio. Después de liquidar, enviar finish con net en fichas enteras (premios menos aporte), luego checkpoint sin argumentos. Para restaurar, pasar el resultado de checkpoint como memory en init. Si hay errores, descartar el proceso y reconstruir desde el último punto válido con el historial público y las cartas propias. No conectar el proceso a un puerto público.

## Conducta

Comienza en la 038 fija. Si antes de la primera decisión preflop observa un all-in rival de al menos 15 ciegas que supera tres veces la suma del resto de aportes más una ciega, activa las reglas 040 las siguientes 100 manos. Cada nueva señal renueva el plazo. Es una heurística de mesa. Los pesos permanecen fijos. Al cambiar la composición de la mesa se recomienda reiniciar la memoria. El anfitrión mantiene las cartas ocultas, calcula el pozo, valida las apuestas y paga los premios.
