# Dolly 035 · Estado para integración académica

[Paquete de prueba](https://github.com/ProjectGenesisAssets2/genesis-equipment-assets/actions/runs/50795635324/artifacts/17434628126) · [Uso](README.md) · [Prueba aislada](https://github.com/ProjectGenesisAssets2/genesis-equipment-assets/actions/runs/50795635324)

La candidata usa la 034 para dos jugadores y tablas fijas 035 de tres a diez. La memoria en línea se actualiza únicamente en el duelo. El motor externo y las dependencias se instalan aparte. No se integró en Fernandito ni se modificó main. La prueba aislada verificó las 45.978 decisiones de 4.200 manos de control, con 500 por tamaño de 3 a 10 más 200 duelos. Comprueba funcionamiento sobre pilas iguales iniciales de 200 BB. No acredita pilas variables, pozos secundarios con pilas desiguales ni fortaleza profesional.

## Duelo con Slumbot

[Prueba directa](https://github.com/ProjectGenesisAssets2/genesis-equipment-assets/actions/runs/50794704488). Cinco sesiones independientes de 200 manos con 100 por asiento. Memoria nueva por sesión. 3.458 decisiones reproducidas. Saldo por sesión de −30.250, +21.850, −54.200, −36.550 y +53.100 fichas. Total −46.050 (510 victorias, 484 derrotas, 6 empates). 321.100 ganadas frente a 367.150 perdidas. −46,05 BB/100 con intervalo t orientativo del 95 % de −324,76 a +232,66 sobre las cinco sesiones. La 032 tuvo −46.200 en otras manos. La comparación no es pareada. No se demostró superioridad.

De 428 oportunidades de la regla del turn se pasó en 49 y se apostó en 379. Los saldos de manos completas fueron +2.100 y −55.200. En las 379 ya se habían comprometido 89.600 fichas antes de apostar. Desde la decisión se recuperaron 34.400. No comparar directamente los subgrupos, seleccionados por la política.

## Diagnóstico 036 fuera de la candidata

[Ensayo aleatorizado](https://github.com/ProjectGenesisAssets2/genesis-equipment-assets/actions/runs/50796629688). Otras 1.000 manos y 3.493 decisiones verificadas. Cinco sesiones con asignación por semilla al llegar a una apuesta elegible del turn. El saldo global exploratorio fue −123.800 fichas. La recuperación incremental es el saldo final más el aporte previo, en BB. Los 182 checks promediaron +1,18 y las 194 apuestas +0,54. Diferencia apuesta menos check −0,65 BB con intervalo aproximado del 95 % entre −3,87 y +2,58 agrupando por las cinco sesiones. La estimación de incertidumbre es frágil con tan pocos grupos. No se adopta una regla de pasar siempre.

## Tablas multijugador

[Aprendizaje y validación](https://github.com/ProjectGenesisAssets2/genesis-equipment-assets/actions/runs/50794991586) · [Prueba de todos los asientos](https://github.com/ProjectGenesisAssets2/genesis-equipment-assets/actions/runs/50795338408) · [Detalle por perfil](tables035.json)

Se entrenaron 6.000 repartos por tamaño con dos perfiles simulados. Se compararon opciones desde decisiones alcanzadas por la política de referencia, con el mismo reparto y azar del rival. Se normalizó el cambio de saldo frente a igualar por el pozo tras el pago, acotando su influencia a ±4 solo durante entrenamiento. La tabla combina fuerza relativa, margen sobre el precio de igualar, tamaño del pago y calle. La 021 de comparación se volvió a entrenar en los mismos nuevos repartos. El control adicional pasa o iguala siempre. En evaluación se usaron 2.000 repartos nuevos por perfil y tamaño, tres perfiles, uno excluido del entrenamiento. Los rivales son sencillos. No hay equivalencia con Slumbot.

| Asientos | BB por mano de 035 | Diferencia frente a 021 e IC del 95 % |
|---|---:|---:|
| 3 | 15.02 | 10.01 [7.35, 12.67] |
| 4 | 12.50 | 6.92 [3.62, 10.22] |
| 5 | 8.17 | 3.58 [0.27, 6.88] |
| 6 | 5.02 | 0.77 [-2.36, 3.89] |
| 7 | 6.05 | 0.41 [-3.86, 4.67] |
| 8 | 4.00 | 0.25 [-3.11, 3.61] |
| 9 | 5.97 | 3.41 [-0.93, 7.76] |
| 10 | 3.91 | 2.20 [-2.83, 7.24] |

Intervalos normales pareados sin ajuste por comparaciones múltiples. En 48.000 manos hubo 1.254 pérdidas completas de la 035 y 5.373 de la 021. Los saldos fueron positivos en los 24 grupos. La ventaja frente a la 021 quedó inconclusa en 6 a 10 asientos. El control de suma cero comprueba liquidaciones del motor, no las reglas de la aplicación.

## Auditoría

Con los artefactos extraídos en carpetas del mismo nombre, ejecutar scripts/audit_long034.py, scripts/audit035.py y scripts/audit036.py. Se verificaron los archivos de GitHub Actions por SHA-256 y los archivos del paquete contra su manifiesto. El código para reconstruirlo es scripts/package035.py. Huellas de los historiales externos

```
fb35c6e12dcd7e80c719f80f87198d373860cb1ebb9dcb0d7625ad619daf25de  long034-0/hands.json
820933825960914a9c6db7260aa70659bb72fab6dbb72b1a8c4f61e9a9ecff4f  long034-1/hands.json
4b01a06eda86a88b0cc36ca8692bcd71a10ed1770bd164d54bb3cda8dd6fa16f  long034-2/hands.json
3f1c259d8cc4fdbc79ed6ab2060db29f315ecf3be242332839dfffc65d3b86d2  long034-3/hands.json
541b6eecfd8ce33c275a70fb0ea9eed151630c99aa3de6589dc5b6ed6beee0ae  long034-4/hands.json
50ac5c6e2ff76f63dbff44dbfdf07c396909a4fe9a440f37d8b862d9159b6dfb  trial036-0/hands.json
ff63881d98fd4a8e9d35ef47b7f76d49fe251d7f53705c8d1173d3902f2ac07e  trial036-1/hands.json
0f0a7dfbf1ecd879108b448311ed1e837d0c43df3756c1ba86c238f50ab4d9e6  trial036-2/hands.json
392d6b96c201870d24e84974d730cfce0762b77262b96609c8813a0da9209596  trial036-3/hands.json
911484bf6c949187f65c9f17158c49f4ca54ef192a820f019523ae077647441a  trial036-4/hands.json
```
