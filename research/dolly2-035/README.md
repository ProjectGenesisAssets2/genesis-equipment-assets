# Dolly 035 · Candidata para pruebas de integración en Fernandito

Usar en simulación académica con fichas ficticias, pilas iguales de 200 ciegas grandes que se reinician por mano e IA identificada. El motor anfitrión valida cada movimiento, reparte cartas y liquida los pozos. No pasar el mazo ni las cartas ocultas de otros jugadores. La interfaz consume decisiones de un jugador a la vez y nunca inicia partidas externas.

## Prueba reproducible

Desde la raíz del paquete en Linux con Python 3.11. Para 3 a 10 jugadores basta con numpy y eval7 en inferencia. La prueba completa y el modo de dos jugadores requieren el motor externo en la revisión indicada. Revisar licencias de dependencias antes de redistribuir.

```sh
git clone https://github.com/JishnuJetwani/HoldemBot.git reference
git -C reference checkout 0b39291ff8e971041594ce351dd21c263c024f50
python -m pip install torch==2.15.0 --index-url https://download.pytorch.org/whl/cpu
python -m pip install open_spiel==2.0.2 numpy==2.4.6 dm-tree==0.1.9 eval7==0.1.10 pokerkit==0.7.4
export PYTHONPATH=reference:scripts
python scripts/check035.py
```

El control escribe check035.json. Para 3–10 jugadores ejecuta 500 repartos por tamaño, comprueba las acciones legales, que los saldos sumen cero, los límites de pérdidas y la restauración. Para dos jugadores compara 200 manos con la 034 directa. La duración medida por decisión depende del equipo.

## Uso

Crear una instancia por mesa y jugador. Usar un identificador de sesión opaco. Llamar a begin una vez por mano, decide una sola vez por turno propio y finish una vez con el saldo neto en ciegas grandes, incluso si no se tomó ninguna decisión. Guardar checkpoint entre manos como JSON y restaurarlo con el mismo identificador, tamaño y versión.

```python
from dolly035 import Dolly
bot = Dolly(3, 'mesa-A-asiento-2')
bot.begin(2)
slot = bot.decide([48, 49], [], folded=set(), paid=[1, 2, 0], legal=[0, 1, 2, 3])
assert slot in (0, 1, 2, 3)
# El motor aplica la acción y continúa hasta el final.
# bot.finish(saldo_neto_en_bb)
# bot = Dolly(3, 'mesa-A-asiento-2', bot.checkpoint())
```

### Tres a diez jugadores

El modelo es fijo para cada tamaño. Cartas enteras de 0 a 51, rango de 2 a as y palos c, d, h, s dentro de cada rango. El motor normaliza las pilas iniciales a 400, ciegas a 1 y 2, y envía aportes acumulados enteros por asiento, incluidos los retirados. En folded solo van retirados. Los jugadores all-in permanecen activos. El menú FCPA de OpenSpiel asigna 0 a retirarse, 1 a pasar o igualar, 2 a subir el pozo y 3 a all-in. Usar únicamente los índices legales del estado. No se admiten aún pilas desiguales, tamaños de subida arbitrarios ni cartas de oponentes. Las frecuencias aprendidas provienen de rivales simulados. No hay actualización en línea de estas tablas.

### Dos jugadores

La política adaptativa 034 recibe cartas como ['As','Kd'], board como lista y history en formato Slumbot. La ciega grande es el asiento 0. Ciegas 50/100 y pila de 20.000. Cada calle se separa con /, k significa pasar, c igualar, f retirarse y bX subir a X fichas totales en la calle. La salida es el mismo código de acción. No enviar folded, paid o legal en este modo. Ejemplo de primera decisión desde la ciega chica.

```python
bot = Dolly(2, 'duelo-A')
bot.begin(1)
accion = bot.decide(['As', 'Kd'], [], history='')
```

La red base tiene una capacidad limitada de historial. Si se excede, interrumpir y registrar la mano para investigación. El paquete no debe habilitarse en el juego público sin validar la traducción del motor real, los límites de historial y las pilas variables.
