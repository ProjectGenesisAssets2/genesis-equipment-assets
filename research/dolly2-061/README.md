# Dolly 061 experimental

Base 060_low. Se compararon 100.288 alternativas en 36.525 decisiones de 56.000 manos. La selección usa el límite inferior del rendimiento por bloques y verifica el resultado medio recortado a ±20 BB. Solo interviene en la primera decisión elegible después del flop. Conserva los límites de la pila efectiva, el control de all-in y las jugadas previas del river. Las cuatro reglas requieren observar pocas subidas de apertura del rival desde la ciega chica. No se consulta su identidad.

La prueba independiente compara 060 y 061, en ese orden, con 16 bloques y 12.800 manos por perfil. En report061.json, 3 representa HoldemBot y 40 la referencia 040 RC. Los campos 200 y 20 contienen diferencia en BB/100, extremos del intervalo aproximado del 95 % por bloques y bloques positivos, con cada resultado limitado respectivamente a ±200 y ±20 BB. La pila inicial es 200 BB. La mejora contra el perfil 6 depende de pozos grandes. No se hicieron pruebas directas contra Slumbot ni en mesas multijugador.

[Entrenamiento](https://github.com/ProjectGenesisAssets2/genesis-equipment-assets/actions/runs/51336907734) · [Validación](https://github.com/ProjectGenesisAssets2/genesis-equipment-assets/actions/runs/51337443777)
