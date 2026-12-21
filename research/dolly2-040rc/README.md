# Dolly 040 · Integración experimental para Fernandito

Solo para fichas ficticias y con Dolly identificada como IA. Mantener aislado de los saldos del portal. Python 3.11, numpy 2.4.6 y eval7 0.1.10 para la mesa de apuestas restringidas. Para ejecutar el control agregar open_spiel 2.0.2 y usar PYTHONPATH=scripts python -B scripts/check_rc040.py en la raíz del paquete.

Usar dolly040.Table con el contrato de research/dolly2-040/README.md. Las memorias tienen versión 40 con modo frozen. Una instancia por mesa y bot. Con dos jugadores se usa la política básica para el menú reducido. Para el protocolo especializado mano a mano de 200 ciegas se conserva dolly035.Dolly y su documentación en research/dolly2-035.

## Puente local para el servidor

Ejecutar python -B scripts/bridge040.py como proceso hijo de confianza por bot. Enviar un objeto JSON por línea y esperar una respuesta antes de cada operación. Ejemplo de inicio con tres jugadores.

```json
{"op":"init","n":3,"identity":"partida1-bot1"}
{"op":"begin","seat":2,"stacks":[100,200,300],"bb":2}
{"op":"decide","hole":[48,49],"board":[],"folded":[],"paid":[1,2,0],"legal":[0,1,2,3]}
```

Usar result únicamente si ok es verdadero. El árbitro vuelve a validar el movimiento. Repetir decide por turno propio. Después de liquidar, enviar finish con net en fichas enteras (premios menos aporte), luego checkpoint sin argumentos. Para restaurar, pasar el resultado de checkpoint como memory en init. Si hay errores, descartar el proceso y reconstruir desde el último punto válido con el historial público y las cartas propias. No conectar el proceso a un puerto público.

## Límites observados

La versión elegida aplica las reglas aprendidas de la 040 sin cambiar pesos ni activar estrategias por un único all-in. Rindió mejor en el total de las pruebas mixtas y perdió terreno ante rivales que usaban el control 038. No se ha demostrado superioridad contra Slumbot. El menú de apuestas se limita a retirarse, pasar o igualar, apostar el pozo e ir all-in cuando el árbitro lo permite. Las pruebas no incluyen una interfaz de juego ni operaciones de saldo.
