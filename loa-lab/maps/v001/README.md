# Lord of Abyss • El Paso del Abismo • V001

Propuesta de distribución para revisar. Sin aprobación artística ni partida conectada. Los renders provienen de Blender 4.5.13 LTS, Cycles y el entorno HDR de Poly Haven Kloofendal 48d Partly Cloudy (Pure Sky). El editor de Unity del ejecutor no tenía licencia activa. El proyecto y su importador esperan verificación en una sesión autorizada.

## Revisar el mapa

- plan.png muestra el plano cenital. El bando A está al sur, en celeste, y B al norte, en naranja. Los identificadores de los carriles son absolutos. Esta vista de diseño muestra las 18 torres y no contiene información de partidas.
- vista.png muestra la composición y bridge.png el encuentro central.
- Abyss.glb permite inspeccionar geometría y materiales. Las luces de estudio no se incluyen. Abyss.fbx se suministra para intercambio.
- layout.json conserva las líneas centrales de los tres recorridos y las coordenadas del diseño en el plano XY de Blender. La comprobación del sistema de ejes al importar y la conexión con el servidor están pendientes. Las distancias son visuales. No otorgan movimiento ni cambian el orden de combate.
- Las torres están separadas por nombre. Los dos nexos reúnen su decoración y las defensas no tienen MEM asignadas. La vegetación es decorativa y no decide coberturas.

## Revisar en Unity

Abrir una copia de Unity/ en el editor 6000.3.12f1 activado. El manifiesto solicita URP 17.3.0. Tras resolver dependencias, usar Public Lab > Abyss V001 > Create review scene. El importador está diseñado para crear Assets/AbyssV001/Review.unity en una copia limpia. No se incluye una compilación ni una escena ya importada. La cámara es fija. Verificar escala, lectura, materiales y orientación antes de integrar.

## Reproducir

Rama experiment/loa-map-v001-20261223 de ProjectGenesisAssets2/genesis-equipment-assets. Revisar loa-lab/maps/v001 y .github/workflows/loa-map.yml. No fusionar el experimento con main.

Las rutas terminan dentro de la plataforma, a una unidad del centro del nexo. La toma diagonal del puente aún presenta una oclusión parcial de una torre por un árbol. Revisar con la cámara definitiva.


## Vistas de revisión

![Perspectiva](vista.jpg)

![Plano](plan.jpg)

![Puente](bridge.jpg)

[Generación con Blender y paquete temporal](https://github.com/ProjectGenesisAssets2/genesis-equipment-assets/actions/runs/51347557580). Para regenerar el paquete tras su caducidad, repetir el trabajo en GitHub Actions.
