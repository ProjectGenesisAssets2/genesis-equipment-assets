# Fernandito · Dolly 029

[Evaluación](https://github.com/ProjectGenesisAssets2/genesis-equipment-assets/actions/runs/50716071641) · [Control de sesiones](https://github.com/ProjectGenesisAssets2/genesis-equipment-assets/actions/runs/50716174782)

La 028 requería 40 resultados elegibles con cada modo antes de comparar promedios de elevada variabilidad. Se entrenaron dos distribuciones de retornos por modo con los saldos efectivamente observados de 028. La 029 actualiza la probabilidad de cada perfil tras cada resultado elegible, con suavizado de Laplace y probabilidad de transición de 0,005 por observación. Elige el modo con mayor ganancia media estimada en esa mezcla. Conserva la red original y las políticas 023 y 026. No recibe la identidad del rival ni las ganancias de la opción descartada. El estado se guarda por sesión.

## Prueba mano a mano

16 sesiones nuevas de 2.000 manos por escenario, 200 BB iniciales por mano. Se comparan ambas decisiones en el mismo reparto cuando difieren las políticas fijas. Saldos en BB. Última columna en BB por 100 manos, intervalo t del 95 % sobre 16 diferencias de sesión, sin ajuste por comparaciones múltiples.

| Rival | 023 | 026 | 028 | 029 | Diferencia 029 menos 028 |
|---|---:|---:|---:|---:|---|
| HoldemBot | 43.639,5 | 16.941,5 | 26.717,5 | 39.773,5 | +40,80 [20,64 a 60,96] |
| Simulado 4 | −36.232 | 21.205 | 8.513 | 20.538 | +37,58 [6,38 a 68,78] |
| Alternancia cada 500 manos | 9.330 | 26.324 | 20.792 | 31.782 | +34,34 [6,74 a 61,95] |
| Simulado 2 | −15.954 | 30.048 | 15.455 | 25.178 | +30,38 [1,60 a 59,17] |

Los perfiles se ajustaron con HoldemBot y simulado 4. El simulado 2 quedó fuera del ajuste del selector, aunque intervino en el entrenamiento de 026. El aumento agregado de 64,07 % depende del reparto de rivales. En cada escenario fijo una política especializada rindió más. Contra HoldemBot las pérdidas de 200 BB pasaron de 253 a 349 respecto de 028.

Tras cada cambio en la alternancia, la frecuencia con que se eligió el modo más rentable del escenario fijo correspondiente fue 25,5 %, 82,4 %, 93,2 %, 96,5 % y 96,7 % en cinco ventanas sucesivas de 100 manos, solo sobre decisiones elegibles. El primer tramo fue peor que el 43,0 % de la 028. Esta medida descriptiva usa como referencia la estrategia fija ganadora agregada y no determina la acción óptima en una mano particular.

## Verificación

Extraer los artefactos result028 y result029 en carpetas homónimas, ejecutar scripts/audit029.py con Python y NumPy desde la raíz. Se verificaron los perfiles, el orden de manos, las decisiones de ambos selectores, probabilidades, saldos, pérdidas completas e intervalos. SHA-256 de result029/sessions.json `bc348f54e913f5ed9831fd6d650bf1d2d61aaab0315ec608ef3c1e9565deda44`.

En 500 manos adicionales se compararon 1.808 decisiones con restauración de sesión, dos escalas de apuestas y sustitución de una carta oculta. Adaptador scripts/session029.py para duelos. Sin prueba contra Slumbot, en mesas de más de dos jugadores ni dentro de la aplicación. Sin modificaciones a main.
