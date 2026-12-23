# Mapa V001 • rama experiment/loa-map-v001-20261223

- [Creación de proyecto vacío](https://github.com/ProjectGenesisAssets2/genesis-equipment-assets/actions/runs/51346515558) fallida con código 198, LICENSE_UNAVAILABLE. No solicitar ni publicar credenciales. El flujo de prueba no activa licencias.
- [Mapa revisado](https://github.com/ProjectGenesisAssets2/genesis-equipment-assets/actions/runs/51347557580) generado con éxito. Ver loa-lab/maps/v001/README.md. El GLB contiene 164.820 triángulos. Render de Blender, importación en Unity pendiente. No aprobado. Trabajar sobre 47869edd1de7e67588166e6e74f8cc228d4ffaeb.
- Historial de la rama anterior a continuación.

# Continuidad del laboratorio público

Rama experiment/loa-unity6-public-lab-20261223 en ProjectGenesisAssets2/genesis-equipment-assets. Leer README.md y AGENTS.md de loa-lab. Mantener privada la implementación comercial. Se usa un contrato sintético sin conexión con el servidor real.

- Instalador Linux de Unity 6000.3.12f1 en [Actions](https://github.com/ProjectGenesisAssets2/genesis-equipment-assets/actions/runs/51344874262).
- Primera revisión del proyecto y pruebas de contrato en 08ff1bc915c1f96e938c5fa6a140e4b05cce5ea4.
- Verificar la conclusión de cada trabajo. Una instalación no certifica activación ni compilación.
- Próximo objetivo con licencia autorizada en entorno privado: resolver URP y probar LabSetup.Create. Después, medir el reproductor con GPU. Las pruebas .NET solo validan la lectura de datos artificiales.
- [Primera ejecución del contrato](https://github.com/ProjectGenesisAssets2/genesis-equipment-assets/actions/runs/51345454747) con 54 controles aprobados en .NET. Sin resultados de rendimiento gráfico.

## Evidencias del 23 de diciembre de 2026

- [Editor Linux](https://github.com/ProjectGenesisAssets2/genesis-equipment-assets/actions/runs/51344874262/job/158625238327) en Ubuntu 24.04. Resultado success. El ejecutable devolvió 6000.3.12f1 y ldd no indicó faltantes. Instalación temporal de 8,1 GiB. SHA-256 observado del archivo oficial descargado `b764ec508534e58d0706552f4434e5df66d77d11993abfd2db35e65fa610c753`. Este valor documenta la descarga y no constituye una firma independiente.
- [Segundo control](https://github.com/ProjectGenesisAssets2/genesis-equipment-assets/actions/runs/51345637514) en cfac98d5e392509f0dc68e2806db6a2acfae086b con checkout v6, manifiesto y 54 comprobaciones. Resultado success.
- Sin activación, importación del proyecto, compilación de Unity, multijugador ni mediciones de FPS. La siguiente prueba de editor requiere una licencia válida. No colocar credenciales en el laboratorio público.
