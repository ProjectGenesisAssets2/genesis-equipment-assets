# Fernandito · Prueba 031 de Dolly 030 contra Slumbot

[GitHub Actions y registro live031](https://github.com/ProjectGenesisAssets2/genesis-equipment-assets/actions/runs/50770101701). Sesión anónima de 200 manos con memoria continua desde cero, 100 por asiento, 20.000 fichas por mano y ciegas 50/100. La política 030 se mantuvo intacta. Se reprodujeron las 742 decisiones y se verificó cada actualización de memoria. La liquidación es la del servidor. La auditoría reconcilia importes e historial, sin presumir acceso a las cartas ocultas.

Dolly ganó 70 manos, empató 4 y perdió 126. Ganancias brutas de 37.000 y pérdidas de 57.900. Saldo de −20.900 fichas (−209 BB). En ciega grande −11.300 y en pequeña −9.600. Rendimiento de −104,5 BB/100. El intervalo t orientativo del 95 % va de −388,65 a +179,65 BB/100 suponiendo manos independientes, supuesto limitado por la adaptación entre manos. No se demuestra superioridad a largo plazo.

| Final de la mano | Manos | Fichas netas |
|---|---:|---:|
| Retiro de Dolly preflop | 3 | −200 |
| Retiro de Dolly en flop | 33 | −7.400 |
| Retiro de Dolly en turn | 30 | −9.500 |
| Retiro de Dolly en river | 31 | −10.100 |
| Retiro de Slumbot | 45 | +11.200 |
| Comparación de cartas | 58 | −4.900 |

Dolly inició 33 all-in. Perdió la pila en la mano 59 y ganó otra en la 195. El selector pudo elegir entre estrategias en 37 manos (+8.200 fichas). En las otras 163 las políticas coincidieron (−29.100). Estos grupos dependen de las cartas y acciones previas, por lo que no permiten atribuir el resultado al selector. Las pérdidas al retirarse incluyen fichas comprometidas previamente. Evaluar el coste de continuar en calles anteriores antes de modificar la frecuencia de retiros.

Para auditar extraer el artefacto live031 en la carpeta homónima y ejecutar scripts/audit031.py. SHA-256 de live031.json `68dc443a2dbb3d5abfdf733394ac20c9a41bc29b87755490ff1ff06803bde3a3`.
