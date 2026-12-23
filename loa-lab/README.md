# Laboratorio público de interoperabilidad y Unity 6

Rama experimental experiment/loa-unity6-public-lab-20261223 del repositorio ProjectGenesisAssets2/genesis-equipment-assets. No integrar en main. Este directorio se puede trasladar junto con los dos workflows loa-*.yml actualizando su filtro de rama.

## Continuidad

Leer HANDOFF.md antes de empezar. En un chat de solo lectura usar enlaces directos con la rama explícita. El buscador puede limitarse a main. Los cambios requieren acceso de escritura. Consultar los trabajos por SHA con evento push. Reejecutar un trabajo desde Actions con Re-run jobs. Los ejecutores son efímeros.

## Laboratorio sin licencia de editor

Desde loa-lab con Python 3 y .NET 8:

```sh
python3 fixtures.py frames
dotnet run --project check/Check.csproj -c Release -- frames
```

Se generan 18 instantáneas artificiales de dos equipos y tres carriles. Cada una prueba lectura, duplicados y campos extra en .NET. El lector estricto de .NET y JsonUtility tienen comportamientos diferentes. La prueba no demuestra que exista filtrado en un servidor real. El cambio de tamaño de equipo solo modifica un metadato. No hay conexión multijugador.

## Proyecto de Unity

Generar los frames con el comando anterior. En un entorno autorizado, abrir Unity/ con Unity 6000.3.12f1 y resolver los paquetes. En una copia limpia ejecutar Public Lab > Create synthetic URP scene. En modo batch usar -projectPath con ruta absoluta y -executeMethod LabSetup.Create -batchmode -nographics -quit -logFile - desde la instalación activada. La escena inicial muestra 1.000 cubos estáticos, sin IA, combate ni animaciones. Está destinada a validar importación y posición. Las referencias a recursos se generan en el editor. Conservar los .meta al incorporar recursos permanentes.

El trabajo de instalación descarga el editor oficial en un ejecutor Linux temporal y verifica su versión. No guarda el editor, no solicita credenciales y no compila un jugador. Las pruebas con GPU requieren un entorno aparte. El control por push se limita a esta rama. Los jobs estándar públicos tienen límites de duración y concurrencia.

## Límites de publicación

Solo datos sintéticos. Mantener fuera cualquier código privado, partida, identificador real, checkpoint, licencia, token o secreto. Nunca pasar secretos en entradas, logs o archivos. El proyecto comercial y los servidores se integran en infraestructura privada.
