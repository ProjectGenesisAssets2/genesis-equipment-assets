# Fernandito · Evaluación 024 frente a P02

[GitHub Actions 50690924509](https://github.com/ProjectGenesisAssets2/genesis-equipment-assets/actions/runs/50690924509) · revisión 8747f96655bda6728e3a8ab72df49006f1343770

10.000 repartos con asientos invertidos, 20.000 manos por versión. Cada mano empieza con 200 ciegas grandes (BB) por participante. P02 fijo, decisiones sin aprendizaje durante la evaluación. Ambas versiones usan el actor 017 y distintas reglas de riesgo.

| Dolly | Neto en BB | Ganancias / pérdidas brutas | All-in iniciados mediante subida | Pérdidas de 200 BB |
|---|---:|---:|---:|---:|
|019|138.023,5|3,227|2.711|209|
|023|204.770,5|2,997|4.558|432|

023 ganó 66.747 BB adicionales, con ventaja en los diez bloques y en ambos asientos. Diferencia media de 333,74 BB por 100 manos (IC del 95 % de 283,73 a 383,74). Aumento neto relativo del 48,36 % (IC aproximado del 95 % de 39,27 % a 57,45 %). Los intervalos agrupan ambos asientos por reparto. El intervalo para el cambio en la razón de ganancias a pérdidas incluye cero. Estos resultados se limitan al duelo con P02 y reinicio de fichas en cada mano.

Para verificar, extraer el artefacto result024 en el directorio homónimo y ejecutar con NumPy los scripts audit024.py y compare024.py desde la raíz del repositorio. El primero comprueba los repartos y las métricas principales. El segundo utiliza el método delta para los cocientes.

SHA-256 de all.csv `8fe47e71bbf2f7f962ba5f966fdf873255cea5cdfedf7dd1b11ac895e0933962`
