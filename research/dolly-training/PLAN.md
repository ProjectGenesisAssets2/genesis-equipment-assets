# Plan de entrenamiento de Dolly para mesas de práctica

**Objetivo de diseño.** Que una sesión de práctica con Dolly resulte interesante, coherente y competitiva. Quienes participan saben desde antes de sentarse que juegan contra una IA. Se mantiene la identificación en la mesa. Todo el programa utiliza fichas virtuales sin valor económico. Se evalúa la experiencia y la calidad de las decisiones.

## Qué queremos que se sienta distinto

Una persona decide cambiar su forma de jugar a mitad de sesión. Interesa saber si Dolly puede reconocer que las situaciones han cambiado, responder de forma comprensible y volver a revisar su lectura si la evidencia se invierte. En la revisión de la mano interesa poder explicar qué observó, cómo valoró la situación y cuánta incertidumbre quedaba. Una jugada que perdió fichas puede haber sido una buena decisión.

**Referencia fija.** [Dolly ACPC](../dolly-acpc/README.md) en el commit [6c5a0fe](https://github.com/ProjectGenesisAssets2/genesis-equipment-assets/commit/6c5a0fe633639380c22bd5a5b4a9151050d588a0). Las partidas de Slumbot 2017 aportaron decisiones de competición informática. Su tasa de aciertos supervisada mide cuánto se parece el clasificador a esa muestra. Para conocer la experiencia humana se necesita una prueba de juego con personas.

## Orden de trabajo y criterios de avance

| Etapa | Pregunta | Trabajo y evidencia requerida |
|---|---|---|
| 1. Diagnóstico | ¿Qué parte de la historia se utiliza? | Comparar la política intacta con la misma decisión sin los registros previos de rivales. Medir por separado si el historial mejora una predicción pública. Conservar los 18 resultados y sus intervalos. |
| 2. Memoria útil | ¿Cuándo deja de servir lo observado? | Comparar en simulación un estimador fijo, uno acumulativo y otro que dé más peso a observaciones recientes. Estimar la incertidumbre con pocos datos. Separar rivales nuevos y presentes, cambios de asiento y cambios de comportamiento. El estimador se mantiene fuera de las apuestas hasta superar una réplica independiente. |
| 3. Continuidad de decisiones | ¿Tiene sentido la secuencia completa? | Partir de la misma observación y evaluar continuaciones con las respuestas simuladas de los rivales. Comparar la política vigente, el cambio en una sola decisión y la secuencia completa. Medir retorno terminal en fichas, coste de abandonar, errores de legalidad y exposición en cada calle. Reservar mazos completos para el examen. |
| 4. Entrenamiento de una política | ¿Conserva lo aprendido cuando cambia la mesa? | Empezar con autojuego en una abstracción pequeña de dos asientos, contrastar los valores calculados con un juego reducido de solución conocida y después entrenar una política común condicionada por posición, tamaño de mesa, stacks y observaciones. Usar referencias congeladas como oponentes. No se asignan personajes a Dolly. Evaluar de nuevo en 2 a 10 asientos con stacks iguales y desiguales. |
| 5. Competencia | ¿Mantiene el nivel ante rivales distintos? | Comparar con ACPC y robusta sobre repartos compartidos, alternando posiciones y reiniciando la memoria por sesión. Reservar G5, HoldemBot y Final para contrastes separados. Añadir al menos una familia inédita en la confirmación. Registrar BB/100, diferencia emparejada, brutos, pérdidas de 30 BB o más y stacks completos. Publicar también las regresiones. |
| 6. Experiencia de juego | ¿Qué les resulta coherente, entretenido o frustrante a las personas? | Aplicar el [protocolo de juego](PLAYTEST.md) con participantes voluntarios, siempre informados. Analizar por experiencia y por persona. Separar naturalidad percibida, dificultad, disfrute y rendimiento. |

La etapa 1 se puede ejecutar sin cambiar el agente. Las etapas 2 a 6 constituyen trabajo posterior. El siguiente entrenamiento depende de lo observado en la primera prueba.

## Criterios para una candidata

* Una sola arquitectura para 2 a 10 asientos. Acción legal en cada decisión. Cero discrepancias de liquidación, fichas creadas, acceso a cartas ajenas o dependencia de las cartas futuras del mazo. Cambiar cartas ocultas manteniendo fija la vista y la aleatoriedad debe dejar intacta la decisión.
* Separar ajuste, desarrollo, prueba confirmatoria y sesiones de experiencia. No entrenar sobre las manos que decidieron la selección de la versión. Si se revisa el enfoque tras un fallo, reservar un nuevo examen. Guardar los resultados previos.
* En el diagnóstico se estudia el valor predictivo y se informa la pérdida logarítmica. Un cambio de acción por sí mismo no es una mejora. Si una estimación empeora la predicción al cambiar el rival, no incorporarla directamente a la política.
* Antes de decidir una promoción, fijar los márgenes admisibles de pérdida de rendimiento y de riesgo con los datos de desarrollo. El piloto sirve para dimensionar la muestra. Si no hay margen acordado, informar las diferencias y abstenerse de certificar equivalencia. Comunicar los intervalos por rival y por tamaño, además de los agregados.
* El criterio de experiencia se mide con participantes. No asignar categorías de principiante, intermedio o profesional a partir de la victoria contra un bot. No cambiar la dificultad de forma oculta ni fabricar derrotas. Un objetivo de dificultad elegido por la persona debe mostrarse en la interfaz.
* Las simulaciones se ejecutan en GitHub Actions en una rama separada, con controles de duración de hasta 20 minutos y resultados CSV y JSON. No hay integración automática con el despliegue ni nuevas campañas en Slumbot.

## Evidencia para elegir dónde invertir

En la comparación anterior, ACPC recuperó 107,66 BB/100 respecto de robusta frente a G5 y cedió 85,95 BB/100 frente a HoldemBot. La experiencia buscada no se deduce de esos saldos. Conviene comprobar cuál de los cambios de la apertura y las calles posteriores explica esos resultados mediante ablaciones con el resto de la política congelada. Un resultado favorable contra un rival no compensa automáticamente una regresión contra otro.
