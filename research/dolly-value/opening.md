# Ensayo de una sola decisión

El saldo de los limps en el archivo de Downside pudo deberse a selección de cartas, juego posterior, distribución del adversario o a la propia apertura. Las trayectorias históricas no permiten separar estos efectos.

Probar en Actions el efecto de cambiar únicamente la primera decisión en las manos en que Downside iba a completar la ciega. Comparar con retirarse, subir a 2 BB o a 3 BB. Se congela la memoria inmediatamente después de consultar al agente y se ejecuta la misma continuación de Downside a partir de cada acción. Solo la rama original actualiza memoria entre manos. No se entrena contra los controles.

Dos rivales, HoldemBot congelado y Final. 5.000 botones consecutivos por rival a 200 BB con reinicio cada 100, nuevas semillas desde 1600000000 y 1610000000. Usar todas las manos, incluyendo efecto cero cuando no se iba a completar. Reportar diferencias por 100 botones con intervalo t por bloque de 100. Contrastes exploratorios. No proyectar al rival en línea, a partidas con estrategias de apertura permanentes ni a los dos asientos juntos.
