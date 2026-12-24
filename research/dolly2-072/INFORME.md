# Dolly 072 · Validación de mesas de dos a diez jugadores

**Decisión.** Conservar RC040 en Fernandito. La infraestructura experimental funcionó en las nueve configuraciones. La mejora de estrategia sigue sin demostrarse. La política aprendida quedó vacía. No se desplegó ningún cambio.

## Qué se probó

El núcleo de decisiones es RC040 para stacks variables. La memoria adapta la ventana de 48 observaciones de 071 por identidad. Los perfiles se estiman con acciones preflop observadas en manos anteriores. Se alternan asientos y se sustituyen rivales cada 250 manos. El control comprueba que las identidades nuevas no hereden observaciones. El gestor de la mesa debe retirar asientos sin fichas antes de iniciar la siguiente mano. El adaptador rechaza stacks iniciales nulos o negativos.

No es una conversión completa de los modelos de duelo 066 a 071. Se usó OpenSpiel con acciones de retirarse, igualar o pasar, subir el pozo e ir all-in. La subida del pozo difiere de las subidas a 2 o 3 BB de la 071. Las mesas tienen cinco tipos de rivales sintéticos y stacks iniciales de 20, 50, 100, 200 BB o combinados. Se reinician los stacks entre manos. No se midió supervivencia de torneo ni rendimiento del cliente web.

## Entrenamiento y control

Se detectó y corrigió una colisión entre identificadores de distintas tandas. Se descartaron los resultados del generador defectuoso. La validación también detectó 26 ocasiones en la rama experimental en las que el filtro retiró opciones de subida tras una subida incompleta. Se aplicó el mismo filtro al reentrenar. No se modificó la versión pública.

En las 90.000 manos de entrenamiento válidas, 38.284 ofrecieron 47.085 alternativas a la primera decisión. Ninguna de las 111 opciones agrupadas con al menos 100 ejemplos superó simultáneamente los criterios de ganancia, incertidumbre, cobertura y rendimiento recortado. El archivo policy072.json contiene el conjunto vacío de cambios aprobados.

En otras 90.000 manos nuevas se evaluó una hipótesis separada, de forma emparejada con RC040 y con otra variante sin distinguir el estilo. La hipótesis cambia un check de ciega grande a una subida del pozo si todos los limpers observados tienen el perfil permisivo y la equity uniforme multiplicada por el número de participantes activos está entre 1,25 inclusive y 1,40 exclusive. Se exigen tamaño legal y límites de stack. El control agrupado conserva el requisito de historial suficiente. Los tres usan las mismas cartas iniciales y posiciones por reparto.

| Jugadores | Manos | Cambios | Diferencia BB/100 frente a RC040 |
|---:|---:|---:|---:|
| 2 | 10000 | 289 | 1.460 |
| 3 | 10000 | 38 | -2.205 |
| 4 | 10000 | 15 | 0.770 |
| 5 | 10000 | 15 | -0.710 |
| 6 | 10000 | 6 | -0.090 |
| 7 | 10000 | 5 | 0.010 |
| 8 | 10000 | 3 | 0.000 |
| 9 | 10000 | 1 | 0.000 |
| 10 | 10000 | 0 | 0.000 |

El promedio fue −0,085 BB/100 (intervalo aproximado del 95 % de −1,137 a +0,967). Para 3 a 10 participantes fue −0,278 BB/100 (−1,239 a +0,683). Los ceros con escasas intervenciones no indican equivalencia. Hubo 372 cambios, solo 83 fuera del duelo. La estimación frente a la variante agrupada fue −0,114 BB/100.

## Integridad y casos dirigidos

Se verificaron 230.235 decisiones de la candidata, 22.410 manos con al menos dos jugadores que comprometieron todo su stack y 2.279 con aportes a un pozo secundario disputado. Se comparó el saldo de cada jugador con un cálculo independiente por capas y se verificó conservación de fichas. Los saldos publicados usan reparto fraccionario de OpenSpiel. En 682 manos hubo fracciones. Se comprobó por separado la conservación del reparto entero y ejemplos fijos de empate, ficha impar y devolución de excedentes. El orden de prioridad de fichas impares del simulador necesita validación contra Fernandito.

En diez asientos no se activó el cambio en la muestra normal. En 1.500 manos separadas de cobertura, ocho rivales se retiraron antes de un limp de la ciega chica. Se activó 144 veces. Esas 144 manos se repitieron con identidad nueva y perfil agresivo, sin activaciones en ambos controles. Comprueba el uso de identidad en el caso preparado, no la calidad de juego contra nueve rivales activos.

## Próxima decisión

Antes de certificar, estudiar las respuestas a varios limpers y a subidas con distintos stacks efectivos. Separar tendencia de cada rival e influencia sobre cada pozo elegible. Ampliar la exposición en mesas de 6 a 10, reservar partidas independientes y comparar con RC040. Para validar una candidata integral aún falta conectar la política de duelo, comprobar el adaptador real y completar el examen del plan.

[Datos y ejecuciones](validation072.json) · [Entrenamiento](../../scripts/train072.py) · [Validación](../../scripts/valid072.py) · [Caso dirigido](../../scripts/probe072.py)