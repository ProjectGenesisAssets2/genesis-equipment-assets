# Prueba de experiencia con Dolly

**Estado.** Propuesta para una sesión voluntaria en el simulador académico. No se ha convocado a participantes ni se han recogido respuestas.

## Texto de bienvenida

Vas a jugar dos sesiones de práctica contra versiones de Dolly, una inteligencia artificial. Los dos rivales son IA y aparecerán identificados durante la partida. Las fichas no tienen valor económico. Queremos saber qué decisiones te resultan comprensibles y si la partida te parece entretenida. Podés interrumpirla en cualquier momento. Tu evaluación es voluntaria.

## Diseño del piloto

1. Comparar la referencia congelada con una única candidata. Mostrar «Dolly · IA» en ambas. Se puede reservar el número de versión para el final. Alternar los órdenes A–B y B–A de forma equilibrada dentro de cada grupo de experiencia.
2. Ofrecer dos bloques de igual duración y reglas. Como piloto, 30 manos por versión, con descanso opcional entre bloques. Asignar dos conjuntos de mazos distintos A y B en órdenes contrabalanceados. Nunca repetir el mismo reparto a la misma persona. Mismos stacks y estructura de ciegas. Restablecer memoria y fichas entre versiones.
3. En cada bloque, la persona puede señalar una mano cuyo desarrollo haya sido particularmente interesante o confuso. Se admite que no señale ninguna. Si quiere, puede probar una táctica distinta en la segunda mitad.
4. Tras cada bloque y antes de mostrar las estadísticas, recoger las respuestas individuales a las preguntas siguientes. Registrar aparte el resultado neto. La cantidad de fichas obtenidas puede influir en la valoración.
5. Para la prueba de experiencia usar códigos aleatorios de sesión y experiencia declarada, sin nombres ni cuentas públicas. Usar un entorno privado de recogida con acuerdo previo. Mantener las respuestas personales fuera del repositorio público. La [plantilla de respuestas](playtest-template.csv) solo contiene encabezados. Las respuestas del piloto no son material de entrenamiento.

## Preguntas

En las primeras cuatro afirmaciones, marcar de 1 (totalmente en desacuerdo) a 7 (totalmente de acuerdo) o dejar sin respuesta.

* Las decisiones de Dolly me parecieron naturales dentro de la partida.
* Lo que hizo en las últimas calles tuvo sentido con lo que había hecho antes.
* Sentí que Dolly respondía a lo que yo hacía.
* Me dieron ganas de jugar otra sesión.

Para la dificultad, marcar de 1 (demasiado fácil) a 7 (demasiado difícil). El punto 4 indica que el desafío resultó adecuado.

Pregunta abierta opcional. ¿Qué mano recordarías y qué hizo que te llamara la atención?

## Lectura del resultado

La medida principal es la diferencia personal en naturalidad entre la candidata y la referencia. Informar las proporciones que prefirieron cada una o empataron, la mediana de la diferencia y la distribución completa. Para la incertidumbre, remuestrear personas enteras dentro de cada nivel. Examinar el orden de las sesiones y el resultado en fichas. Informar abandonos, respuestas faltantes y cantidad de participantes. Analizar por separado la experiencia previa declarada. El piloto debe servir para fijar el cambio mínimo relevante y la cantidad de personas del estudio confirmatorio.

La dificultad ideal se expresa como distancia al 4. Informar coherencia y deseo de repetir por separado. Las valoraciones del piloto no prueban superioridad ante profesionales. La prueba de fuerza requiere otro protocolo con volumen suficiente y categorías verificadas.

### Campos de la plantilla

Una fila por participante y bloque. La columna participante corresponde al mismo código aleatorio en ambos bloques. La columna orden vale 1 o 2. La versión identifica la política concreta, con el commit registrado en el protocolo privado. El campo mazos indica el conjunto sorteado. Los cinco campos de puntuación son enteros de 1 a 7 o vacíos. Si alguien se retira, registrar el número de manos y marcar completo como 0. La pregunta abierta es opcional y se conserva aparte para evitar texto identificable en los datos de puntuación.
