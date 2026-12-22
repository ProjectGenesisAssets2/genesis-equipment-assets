# Dolly 044 HU · Candidata experimental de Fernandito

Práctica de dos jugadores con fichas ficticias. Entradas de 200 ciegas grandes por mano, ciegas 50/100 y pila de 20.000. Solo la variante de mano a mano con historial de apuestas. La V0.20 continúa usando la 040 RC. No cargar este paquete en una mesa multijugador ni en una partida de pilas persistentes.

## Reproducir

Desde la carpeta del paquete con Linux, Python 3.11 y Node 22, instalar el motor externo en la revisión indicada. Las dependencias externas conservan sus propias licencias.

```sh
git clone https://github.com/JishnuJetwani/HoldemBot.git reference
git -C reference checkout 0b39291ff8e971041594ce351dd21c263c024f50
python -m pip install torch==2.15.0 --index-url https://download.pytorch.org/whl/cpu
python -m pip install open_spiel==2.0.2 numpy==2.4.6 dm-tree==0.1.9 eval7==0.1.10 pokerkit==0.7.4
export PYTHONPATH=reference:scripts
python -B scripts/check044.py
```

Importar HeadsUp desde hu044. Crear una instancia con identificador opaco por sesión. Llamar a begin(asiento) para la ciega grande 0 o pequeña 1. Una vez por turno propio llamar a decide(cartas, comunitarias, historial) con listas de cartas como ['As','Kd'] y el historial público acumulado en formato Slumbot. La respuesta usa f, k, c o b seguido del total en la calle. El anfitrión debe comprobar turnos, reparto, legalidad y liquidación. Llamar a finish(saldo_neto_en_ciegas_grandes) al terminar, inclusive si el rival abandonó sin intervención. Guardar checkpoint() entre manos como JSON y restaurar mediante HeadsUp(identificador, memoria). No mezclar memorias con otras versiones.

El modelo congelado calibra la fuerza a partir del historial y compara alternativas en turn y river. Mantiene el selector de la 034 entre manos. No se conecta a servicios externos al decidir.
