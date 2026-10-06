# Instalador offline de TT Ratones 2026

Este instalador está pensado para Windows 10/11 de 64 bits. No necesita
Docker, Linux, PostgreSQL, Python instalado ni acceso a Internet en la PC de
destino. Cada equipo conserva sus usuarios y resultados en una base SQLite
local e independiente.

## Construcción

La máquina que crea el instalador sí necesita Internet una sola vez para
descargar los runtimes y wheels. Desde PowerShell, en la raíz del proyecto:

```powershell
.\installer\build_offline.ps1 -Acceleration cpu -SkipCompiler
```

`cpu` crea el paquete principal recomendado: un solo `Setup.exe`, compatible
con cualquier Windows x64 y sin controladores especiales. `nvidia` crea una
edición acelerada mucho mayor; debido al límite de aproximadamente 4 GB de un
ejecutable de Windows, Inno Setup la divide en `Setup.exe` más un archivo de
datos. Ambos deben permanecer juntos para instalarla.

Después de instalar Inno Setup 6, ejecuta sin `-SkipCompiler` para producir:

```text
installer\output\TT_Ratones_2026_Offline_CPU_Setup.exe
```

El constructor también vacía nombres históricos de `video_info.csv` y de la
sección `Last saved frames` de SimBA antes de verificar el payload.

## Distribución por USB

El `Setup.exe` ya contiene todo lo necesario; es lo único que hace falta para
instalar. Para entregarlo en una memoria USB:

```powershell
.\installer\preparar_usb.ps1
```

Genera `installer\output\USB\TT_Ratones_2026\` con:

| Archivo | Para qué sirve |
|---|---|
| `TT_Ratones_2026_Offline_CPU_Setup.exe` | El instalador. |
| `LEEME.txt` | Instrucciones, requisitos y qué hacer si algo falla. |
| `Verificar_copia.cmd` | Opcional. Confirma que el `.exe` se copió completo. |
| `SHA256.txt` | Huella con la que compara el verificador. |

Copia esa carpeta completa a la USB. Con 1.5 GB cabe en cualquier memoria,
incluso formateada en FAT32 (límite de 4 GB por archivo). Las plantillas de
`LEEME.txt` y `Verificar_copia.cmd` están en `installer\usb\`.

## Prueba en entorno limpio

`installer\test\Sandbox_TT_Ratones.wsb` abre Windows Sandbox con la carpeta
de la USB montada en `C:\instalador`. El sandbox no trae Python ni el runtime
de Visual C++, así que reproduce una PC recién formateada. Sigue
`installer\test\LISTA_DE_VERIFICACION.md`.

Mientras el sandbox esté abierto, Inno Setup no puede escribir en
`installer\output` (error 32 al actualizar recursos). Cierra el sandbox antes
de compilar, o compila con `/Ob\o` y vuelve a ejecutar `preparar_usb.ps1`
con `-Instalador`.

## Runtime de Visual C++

PyTorch y TensorFlow enlazan contra el runtime de Visual C++ 2015-2022
(`msvcp140.dll` y companeros). Ese runtime no viene incluido en una instalacion
limpia de Windows, y `vc_redist.x64.exe` requiere privilegios de administrador
para instalarse, algo que las PCs escolares suelen bloquear.

Por eso el build hace despliegue app-local: `build_offline.ps1` copia las DLL
del redistribuible junto a cada `python.exe` del payload y dentro de
`torch\lib`. El directorio del ejecutable es el primero en el orden de busqueda
de DLL de Windows, asi que los interpretes resuelven el runtime sin tocar el
sistema y sin pedir administrador.

Las DLL se toman del directorio oficial de redistribuibles de Visual Studio
(`VC\Redist\MSVC\<version>d`) y, si no hay Visual Studio, de
`System32`. `verify_payload.py` falla la construccion si alguna falta.

## Firma para equipos administrados

El `Setup.exe` generado localmente no tiene firma Authenticode. Windows con
Smart App Control o una política escolar de App Control puede bloquearlo. Para
una distribución institucional sin excepciones manuales hay que firmar el
instalador final con un certificado RSA de firma de código emitido por un
proveedor de confianza, o pedir al administrador que autorice su hash o
publicador. Una firma autofirmada no resuelve este requisito en otras PCs.

El contenido temporal de `installer/b` y los ejecutables de
`installer/output` no deben subirse a Git. Los scripts, manifests y el archivo
`.iss` sí deben versionarse.
