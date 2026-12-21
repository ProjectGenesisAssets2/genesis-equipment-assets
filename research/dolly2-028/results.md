# Fernandito · Dolly 026 a 028

Duelo con 200 ciegas grandes por mano y fichas ficticias. Se conserva la red 017 y la política de referencia 023.

## 026 · Aprendizaje por comparación

[Acciones y artefactos](https://github.com/ProjectGenesisAssets2/genesis-equipment-assets/actions/runs/50710978497). Se entrenó con 40.000 repartos frente a tres rivales de reglas. En 8.004 casos se compararon tres estrategias desde la primera subida all-in elegible, con el mismo reparto y azar por turno. El pozo debía ser de hasta 40 BB y admitir una subida de pozo inferior al all-in. Las cinco categorías favorecieron subir el pozo frente a conservar la 023 o pasar/igualar. El modo se mantiene durante esa mano en decisiones elegibles. La selección penalizó la diferencia media por un error estándar. No se entrenó la red neuronal.

Por rival se jugaron 10.000 repartos nuevos con posiciones invertidas. Cuando las políticas coincidían se reutilizó el resultado idéntico. Contra HoldemBot el saldo bajó de +29.966 a +13.911 BB. Contra el rival simulado de perfil 4 subió de −20.009 a +15.748 BB. Esto limita la generalización de la tabla.

## 027 · Slumbot

[Partida y artefacto](https://github.com/ProjectGenesisAssets2/genesis-equipment-assets/actions/runs/50711256665). Se alternaron 023 y 026 en 50 bloques aleatorizados de cuatro manos, 50 por asiento y versión, cartas distintas. Saldo −250,5 y +36 BB respectivamente. Diferencia de +286,5 BB/100 con IC aproximado del 95 % entre −144,8 y +717,8 por bloques. En la mano 69 la 023 apostó 198 BB con K♠8♠ en K♦7♦6♠ en un pozo de 4 BB y perdió 200 BB. En la 75 la 026 ganó 54 BB con T♠T♥. Ambas observaciones pesan mucho. No se establece superioridad.

## 028 · Aprendizaje durante la sesión

[Prueba y artefacto](https://github.com/ProjectGenesisAssets2/genesis-equipment-assets/actions/runs/50711558568). Doce sesiones nuevas por rival, cada una de 3.000 manos. El selector prueba 40 manos elegibles por modo y después explora el 10 % de las veces. Actualiza el saldo promedio de cada modo solo con sus resultados observados. Se simuló la alternativa por separado para puntuar los controles. Las sesiones empiezan de cero y usan repartos compartidos entre rivales. Los intervalos usan 12 sesiones por rival.

| Rival | 023 fija | 026 fija | 028 adaptable | Uso de 026 en manos elegibles del último tercio |
|---|---:|---:|---:|---:|
| HoldemBot | +55.047 | +31.207 | +48.367 | 27,7 % |
| Simulado 4 | −39.792 | +25.590 | +15.789 | 94,8 % |

Se verificaron las decisiones del selector por reproducción cronológica. No se enfrentó 028 a Slumbot. El adaptador session028.py conserva contadores y saldos por sesión. Se comprobó la restauración de 24 memorias del selector de forma aislada. Falta probar la integración en Fernandito. Mantener 023 como referencia.

## Reproducción

Extraer cada artefacto en la carpeta de su nombre y ejecutar scripts/audit026.py, scripts/audit027.py y scripts/audit028.py desde la raíz con NumPy. Para 026 también extraer model026. Huellas SHA-256 de los datos auditados

- result026/all.json `d49e98237375f454ca4e36035322d981c4a5e22af2375914289bdb13c1f5b225`
- live027/live027.json `863b537851f82565d91c640fce76b6c0029e753b48fbf159ec9117da8cb1b779`
- result028/sessions.json `79733a71041fd1fc2d47d34e0393ca92d1f8cb100221e103bb08352e31e802fe`
