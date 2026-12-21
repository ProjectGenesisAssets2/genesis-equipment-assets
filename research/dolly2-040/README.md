# Dolly 040 · Candidata para Fernandito

Simulador académico con fichas ficticias e IA identificada. El anfitrión administra las reglas, el turno y el reparto. No enviar cartas ocultas rivales a Dolly. No usar ambos protocolos en la misma mano.

## Mesas con pilas variables de 2 a 10 jugadores

Con scripts en PYTHONPATH, crear una instancia por jugador y mesa. Pasar pilas iniciales antes de ciegas y aportes acumulados de toda la mano en fichas enteras. Cartas del 0 al 51 en orden 23456789TJQKA, con palos cdhs por valor. El motor entrega el subconjunto legal de retirarse (0), pasar o igualar (1), apostar o subir el pozo (2) e ir all-in (3). Validar de nuevo antes de aplicar. Una consulta por turno. No hay tamaños libres.

```python
from dolly040 import Table, settle
a = Table(3, 'mesa1-asiento2')
a.begin(2, [100, 240, 400], 2)
accion = a.decide([48,49], [], set(), [1,2,0], [0,1,2,3])
# Tras jugar todos los turnos, incluso si Dolly se retiró
# a.finish(fichas_recibidas - aporte_total)
# guardado = a.checkpoint()
# a = Table(3, 'mesa1-asiento2', guardado)
```

settle(aportes, retirados, rangos, prioridad) devuelve premios brutos por asiento. El rango mayor gana. La prioridad es una permutación de asientos para distribuir fichas sobrantes en cada pozo. Usar solo en el árbitro al finalizar. El motor debe validar entradas, apuestas mínimas y reapertura de apuestas.

Se probaron pilas de 20 a 400 ciegas grandes. Las reglas aprendidas fuera de línea modifican únicamente la primera decisión. La versión principal fija la presión en 0,05. La variante variable040.Table estima la presión observada entre manos y es experimental. Usar memorias separadas. Al cambiar el número de jugadores crear una nueva instancia. El modo de dos asientos FCPA usa el control sin reglas nuevas.

## Mano a mano con historial y pilas iguales de 200 ciegas

Conservar dolly035.Dolly que implementa la política 034 para este protocolo. Ver research/dolly2-035/README.md para instalación, unidades y ejemplos. Su saldo se expresa en ciegas grandes. La API Table de este paquete usa fichas.

## Verificación

Con las dependencias de la guía 035 y PYTHONPATH=reference:scripts ejecutar python scripts/check035.py y python scripts/check040.py desde la raíz del paquete. El segundo control enfrenta instancias de Dolly y comprueba legalidad, conservación de fichas y restauración. No mide fuerza competitiva.
