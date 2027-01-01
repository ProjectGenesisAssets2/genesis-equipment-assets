# Dolly · calidad de juego en mesas de práctica

[Plan integral](PLAN.md) · [Estudio con participantes](PLAYTEST.md) · [Protocolo registrado](PROTOCOL.md) · [Resumen](summary.json) · [CSV con todos los contrastes](results.csv)

**Decisión.** Mantener congelada la política de juego. Investigar cuánto tiempo conservar una observación pública y cuándo revisar su valor. Falta medir la experiencia con personas informadas de que practican con una IA. Esta rama solo añade material de investigación y pruebas.

## ¿Usa Dolly la historia de sus rivales?

Se simularon 18.000 manos de ajuste del observador y 54.000 de evaluación en mesas de 2 a 10 jugadores, todas con 200 BB. Los repartos son sintéticos. Se utilizó la misma política de juego publicada en la [rama experimental anterior](https://github.com/ProjectGenesisAssets2/genesis-equipment-assets/commit/6c5a0fe633639380c22bd5a5b4a9151050d588a0). El observador se limita a predecir acciones públicas y no modifica las decisiones de Dolly.

En dos jugadores se compararon **20.374 decisiones en 5.866 manos** con observaciones previas y al menos una decisión. Eliminar los registros de rivales anteriores no cambió ninguna de ellas. Se mantiene el mismo estado de la mano y el mismo generador de aleatoriedad. Esto coincide con la [política ACPC](../../scripts/dolly_acpc.py), cuya entrada supervisada incluye la historia dentro de la mano y omite la de manos anteriores. No significa que repita siempre la misma acción.

En mesas de 3 a 10 se usa la política heredada de 2.1. En 8.993 de 47.719 manos comparables (18,85 %) hubo al menos una decisión distinta al retirar esos registros. La comparación se interrumpe al primer desacuerdo y nunca se asigna una recompensa a la copia. Este porcentaje no estima qué alternativa era mejor.

## ¿Es útil recordar lo que pasó?

El observador registró 196.775 acciones de ajuste y puntuó 590.266 acciones públicas rivales en evaluación. Solo emplea datos de manos anteriores de la sesión y el estado público disponible en el turno. La métrica es la pérdida logarítmica media por acción con historial menos la de una referencia fija. Un resultado negativo favorece al observador con memoria. Se promedia por sesión con igual peso.

| Jugadores | Manos comparables | Manos con cambio | Estables, sesión | Cambiantes, sesión | Cambiantes, tras el cambio e IC 95 % |
|---|---:|---:|---:|---:|---:|
| 2 | 5866 | 0 | −0,0622 | −0,0093 | 0,0075 [−0,0193 a 0,0344] |
| 3 | 5931 | 781 | −0,0648 | −0,0138 | −0,0015 [−0,0106 a 0,0076] |
| 4 | 5957 | 956 | −0,0737 | −0,0152 | −0,0023 [−0,0092 a 0,0047] |
| 5 | 5969 | 942 | −0,0720 | −0,0124 | 0,0032 [−0,0018 a 0,0081] |
| 6 | 5968 | 1151 | −0,0820 | −0,0103 | 0,0048 [−0,0016 a 0,0112] |
| 7 | 5972 | 1345 | −0,0892 | −0,0119 | −0,0008 [−0,0075 a 0,0060] |
| 8 | 5973 | 1290 | −0,0853 | −0,0126 | 0,0008 [−0,0035 a 0,0052] |
| 9 | 5974 | 1232 | −0,0918 | −0,0105 | 0,0021 [−0,0026 a 0,0069] |
| 10 | 5975 | 1296 | −0,0895 | −0,0114 | 0,0036 [−0,0004 a 0,0075] |

Se usaron doce sesiones de 250 manos por combinación de tamaño y familia en la evaluación. Los intervalos t son exploratorios y no se corrigieron por multiplicidad. En sesiones completas los 18 intervalos de la diferencia quedaron por debajo de cero. En las últimas 125 manos de cada sesión con cambio, los nueve intervalos incluyeron cero. En las mismas mitades con rivales estables, los nueve intervalos siguieron por debajo de cero.

El modelo con historial acumulado podría estar mezclando conductas que ya dejaron de ser comparables. También puede haber menos evidencia por tipo de situación. Estas explicaciones aún no se han aislado. El ensayo no evaluó juego humano ni la rentabilidad de cambiar una apuesta.

## Próxima prueba propuesta

Comparar en simulación la referencia fija, la historia acumulada y una estimación que asigne más peso a las observaciones recientes. Fijar los parámetros con sesiones de desarrollo y evaluar con horarios de cambio inéditos y rivales estables. Mantener desconocido para el observador el momento real del cambio. Evaluar el error inmediatamente después y al final de la sesión con intervalos por bloque. Si se pierde capacidad de predicción en los rivales estables, informar ese coste. Cualquier cambio de política requerirá una evaluación de juego aparte, seguida de una prueba de experiencia con ambas versiones identificadas como IA.

## Trazabilidad

* [Experimento en GitHub Actions](https://github.com/ProjectGenesisAssets2/genesis-equipment-assets/actions/runs/53151007952) en [adf391a84](https://github.com/ProjectGenesisAssets2/genesis-equipment-assets/commit/adf391a84ede9850c85344e2ab421159bc8c9926). Nueve trabajos terminados con éxito. El más largo duró 258 segundos.
* [Comprobación independiente](https://github.com/ProjectGenesisAssets2/genesis-equipment-assets/actions/runs/53151543913) en [8bdffc9e0](https://github.com/ProjectGenesisAssets2/genesis-equipment-assets/commit/8bdffc9e0e9e2e9e89b326d2149ac0a32988c90a). Se validaron las nueve huellas de los ZIP contra las [fuentes](sources.json), sus 18 archivos de datos y los 54 contrastes, incluidas ambas mitades.
* [Simulación](../../scripts/training_public_history.py) · [Agregación](../../scripts/training_history_report.py) · [Verificador](../../scripts/training_history_check.py). Cada archivo blocks-N.csv incluye los dos tramos de las 24 sesiones por tamaño. Los archivos prior-N.json conservan conteos de ajuste, sin datos personales ni cartas.
* Para recalcular después de la caducidad de los artefactos, usar los archivos ya versionados y ejecutar en Actions `python scripts/training_history_report.py` con Python 3.11 y SciPy 1.17.1. El cotejo contra los ZIP originales solo es posible mientras se conserven. Para repetir la simulación usar una rama aislada y ajustar el filtro del [flujo](../../.github/workflows/dolly-training-history.yml). No se toca el despliegue ni las campañas de Slumbot.
