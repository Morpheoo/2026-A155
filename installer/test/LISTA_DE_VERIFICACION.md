# Verificacion del instalador en entorno limpio

Instalador probado: `TT_Ratones_2026_Offline_CPU_Setup.exe`
SHA-256: el de `SHA256.txt` junto al instalador (`Verificar_copia.cmd` lo comprueba)

Anota el resultado real de cada punto, incluso si falla. Un fallo aqui vale
mas que un exito en la PC de desarrollo.

## A. Antes de instalar

- [ ] El script de arranque confirmo que no hay Python en PATH
- [ ] Confirmo si `msvcp140.dll` estaba o no en System32
      (si estaba, el sandbox no prueba el despliegue app-local; ver nota final)
- [ ] Windows mostro advertencia de SmartScreen al abrir el .exe
      Anotar el texto exacto: ______________________
- [ ] Se pudo continuar con "Mas informacion" > "Ejecutar de todas formas"

## B. Durante la instalacion

- [ ] NO aparecio ningun aviso de Control de cuentas de usuario (UAC)
- [ ] Instalo en `%LOCALAPPDATA%\Programs\TT_Ratones_2026`
- [ ] Se creo el acceso directo en el escritorio
- [ ] La instalacion termino sin errores
- [ ] Tiempo que tardo: ______

## C. Primer arranque

- [ ] El acceso directo del escritorio abre la aplicacion en 15-20 s, sin ventanas negras
- [ ] Se abrio el navegador en `127.0.0.1`
- [ ] Aparecio la pantalla de login sin errores
- [ ] Se pudo registrar el primer usuario
- [ ] El primer usuario quedo como ADMINISTRADOR

## D. Modulos (el punto critico: aqui se cargan torch y tensorflow)

- [ ] Inicio carga
- [ ] Manual de usuario: descarga el PDF sin error de `streamlit-pdf`
- [ ] Ingesta de video: acepta un video corto
- [ ] Extraccion de keypoints: corre YOLO hasta el final
- [ ] Configuracion de zonas
- [ ] Analisis final: corre LSTM + SimBA hasta el final
- [ ] Resultados y estadisticas
- [ ] Comparacion
- [ ] Perfil

## E. Diagnostico

- [ ] Ejecutar `validar_instalacion.bat` desde el menu Inicio
- [ ] Resultado: ______________________
- [ ] Revisar `%LOCALAPPDATA%\TT_Ratones_2026\logs\launcher.log`
      Pegar cualquier error: ______________________

## Fallos conocidos a vigilar

1. **Error de DLL al importar torch o tensorflow** — significa que el
   despliegue app-local del runtime de Visual C++ no funciono.
2. **La app no abre tras 30 s** — revisar `launcher.log`. Si Streamlit se quedó
   esperando una respuesta por consola, `launcher.bat` la muestra en pantalla.
3. **Rutas mayores a 260 caracteres** — errores al copiar archivos.
4. **Puerto 8501 ocupado** — la app no abre.
5. **CPU sin AVX** — TensorFlow 2.10 no arranca. Solo afecta equipos viejos.

## Nota sobre el alcance de esta prueba

Windows Sandbox valida la instalacion, las dependencias y la ejecucion, pero
NO reproduce fielmente las politicas de una PC escolar administrada
(Smart App Control, AppLocker, WSH deshabilitado, sin permisos de escritura).
La prueba definitiva sigue siendo una PC real de la escuela.
