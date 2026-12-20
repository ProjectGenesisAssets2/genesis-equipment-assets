# Fernandito · Dolly contra HoldemBot · 20/12/2026

Se recomienda 023 como candidata mano a mano contra este rival. Se conservan 019 y la variante descartada 022. No se integró en producción.

Rival [HoldemBot](https://github.com/JishnuJetwani/HoldemBot/tree/0b39291ff8e971041594ce351dd21c263c024f50) con HybridPPOAgent y holdem-ppo.pt verificado por SHA-256. La prueba usa 400 fichas, ciegas 1/2, profundidad 200 BB equivalente a la configuración 20.000 con ciegas 50/100. La granularidad de apuestas puede cambiar por redondeo. Se usaron sus cinco acciones nativas. Dolly conserva el actor 017 etapa 8. Las reglas cambiaron sin reentrenamiento.

|Prueba|Versión|Saldo BB|BB/100 e IC95%|Ganado / perdido|Stacks perdidos|
|---|---|---:|---|---:|---:|
|[022](https://github.com/ProjectGenesisAssets2/genesis-equipment-assets/actions/runs/50685817173)|019|16.244,5|81,22 [49,30, 113,15]|1,290|116|
|022|022|2.666|13,33 [−15,94, 42,60]|1,032|120|
|[023](https://github.com/ProjectGenesisAssets2/genesis-equipment-assets/actions/runs/50686035728)|019|18.081|90,41 [59,31, 121,50]|1,341|101|
|023|023|32.322,5|161,61 [124,21, 199,01]|1,451|196|

Cada comparación utilizó 10.000 repartos nuevos, ambos asientos y las mismas semillas entre versiones. Los lotes son disjuntos. En las 40.000 manos del control 019 hubo +34.325,5 BB, 85,81 BB/100 [63,53, 108,10]. Los intervalos son aproximaciones normales por reparto.

022 añadió medio pozo y nuevas reglas de apertura y resubida. La diferencia pareada fue −67,89 BB/100 [−106,81, −28,98]. Se diseñó 023 tras revisar ese resultado. Parte de 019, modifica las apuestas por valor y restringe pagos grandes según la acción previa. Diferencia pareada frente a 019 de +71,21 BB/100 [40,72, 101,70]. No se aisló el aporte de cada regla.

023 ganó 104.042 BB brutas y perdió 71.719,5 BB. El margen ganado menos 1,30 veces lo perdido dio +54,03 BB/100 [13,41, 94,66]. Supera el criterio en esta muestra. Los saldos por asiento fueron +2.665 y +29.657,5 BB. Se registraron 3.927 all-in propios frente a 2.130 del control y 726 controles de invariancia de decisiones ante cambios de cartas ocultas. No extrapolar a otros rivales o multijugador.

El paquete incluye los CSV sin encabezado. Columnas en orden de aparición — reparto, asiento, semilla de mazo, versión, saldo BB, subidas all-in, acciones coincidentes con medio pozo, controles de privacidad. Desde la raíz ejecutar python scripts/audit022.py y python scripts/audit023.py con NumPy para auditar. Los workflows de Actions fijan el repositorio externo y las dependencias. El rival se obtiene allí.
