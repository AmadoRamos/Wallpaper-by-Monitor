# Wallpaper by Monitor

<div align="center">

![Python](https://img.shields.io/badge/python-3.8+-blue.svg)
![Platform](https://img.shields.io/badge/platform-Windows%2010%2F11-yellow.svg)
![License](https://img.shields.io/badge/license-MIT-green.svg)
![Version](https://img.shields.io/badge/version-1.0.6-orange.svg)
![AI-Assisted](https://img.shields.io/badge/AI--Assisted-Development-yellowgreen.svg)

**Aplicación de escritorio para Windows que gestiona wallpapers en configuraciones multi-monitor**

</div>

---

## Descripción

Wallpaper by Monitor es una aplicación de escritorio diseñada para usuarios de Windows con múltiples monitores. Permite establecer diferentes wallpapers para cada pantalla, con soporte completo para configuraciones landscape y portrait (incluyendo monitores ultrawide). La aplicación incluye funcionalidades avanzadas como cambio automático de wallpapers, integración con la bandeja del sistema y notificaciones toast.

## Novedades en v1.0.6

- **Estabilidad mejorada**: Resolución de fugas de memoria en el procesamiento de imágenes y carga asíncrona.
- **Robustez de UI**: Corrección de errores críticos en la gestión de imágenes de Tkinter.
- **Gestión de tareas**: Optimización del manejo de tareas en segundo plano para evitar procesos huérfanos.

## Características

- **Multi-monitor nativo**: Detecta y gestiona automáticamente todos los monitores conectados
- **Wallpapers personalizados**: Selecciona diferentes carpetas de imágenes para cada monitor
- **Cambio automático**: Programa cambios automáticos de wallpaper en intervalos configurables
- **Integración con bandeja**: Minimiza a la bandeja del sistema para uso continuo
- **Notificaciones configurables**: Activa o desactiva notificaciones por tipo (configuración, wallpaper, estado del sistema). Los errores siempre se muestran.
- **Estilo moderno**: Interfaz con soporte para efectos Mica de Windows 11 y efectos hover interactivos en configuraciones
- **Datos persistentes**: Configuración, logs y wallpapers generados se guardan en `%APPDATA%` para persistencia entre actualizaciones
- **Gestión de Versiones**: Sistema centralizado de versiones integrado en UI, PyInstaller e Inno Setup
- **Ejecutable portable**: Genera un instalador profesional y ejecutable portable con PyInstaller e Inno Setup

## Requisitos

- **Sistema operativo**: Windows 10 o Windows 11
- **Python**: 3.8 o superior
- **Dependencias**: Ver `requirements.txt`

## Instalación

### Opción 1: Desde código fuente

```bash
# Clonar el repositorio
git clone https://github.com/AmadoRamos/wallpaper_by_monitor.git
cd wallpaper_by_monitor

# Crear entorno virtual
python -m venv venv
.\venv\Scripts\activate

# Instalar dependencias
pip install -r requirements.txt

# Ejecutar aplicación
python -m wallpaper_by_monitor.main
```

### Opción 2: Descargar ejecutable

Descarga el archivo `.exe` desde la sección de [releases](https://github.com/AmadoRamos/Wallpaper-by-Monitor/releases) y ejecútalo directamente.

## Uso

1. **Configuración inicial**:
   - Ejecuta la aplicación
   - Selecciona una carpeta de imágenes para monitores landscape
   - (Opcional) Selecciona una carpeta para monitores portrait/ultrawide

2. **Cambiar wallpaper**:
   - Haz clic en "Cambiar Wallpaper" para actualizar inmediatamente
   - O usa el icono en la bandeja del sistema

3. **Configuración automática**:
   - Ve a la sección "Configuración"
   - Activa "Cambio automático"
   - Define el intervalo (minutos u horas)

4. **Minimizar a bandeja**:
   - Cierra la ventana para minimizar a la bandeja
   - Usa el icono de la bandeja para restaurar o cambiar wallpaper

5. **Configurar notificaciones**:
   - Ve a la sección "Configuración"
   - En la sección "Notificaciones":
     - Activa o desactiva todas las notificaciones con el switch maestro
     - Configura tipos específicos:
       - **Configuración y carpetas**: Notificaciones al guardar configuración o seleccionar carpetas
       - **Wallpaper cambiado**: Notificación cuando el wallpaper se actualiza exitosamente
       - **Estado del sistema**: Notificaciones cuando no hay imágenes o monitores detectados
   - Los errores siempre se muestran independientemente de la configuración

## Construcción del ejecutable

Para generar un ejecutable `.exe` portable:

```bash
# Instalar PyInstaller si no está instalado
pip install pyinstaller

# Generar ejecutable
pyinstaller wallpaper_by_monitor.spec

# El ejecutable se encontrará en la carpeta dist/
```

## Stack Tecnológico

| Componente | Tecnología |
|------------|------------|
| Lenguaje | Python 3.x |
| GUI Framework | CustomTkinter |
| Procesamiento de imágenes | Pillow (PIL) |
| Icono de bandeja | PyStray |
| Estilos Windows | PyWinStyles |
| Notificaciones | Windows Toast API |
| Empaquetado | PyInstaller |
| Pruebas | pytest |

## Estructura del Proyecto

```
wallpaper_by_monitor/
├── wallpaper_by_monitor/
│   ├── main.py              # Punto de entrada principal
│   ├── main_v2.py           # Lógica de generación de wallpapers
│   ├── constants.py         # Constantes y configuraciones
│   ├── config_manager.py    # Gestión de configuración JSON
│   ├── event_bus.py         # Sistema de eventos
│   ├── system_tray.py       # Integración con bandeja
│   ├── toast_notifier.py    # Notificaciones Windows
│   ├── async_image_loader.py # Carga asíncrona de imágenes
│   ├── thumbnail_cache.py   # Caché de miniaturas
│   ├── logging_config.py    # Configuración de logs
│   ├── frames/              # Componentes de interfaz
│   │   ├── frame_main.py
│   │   ├── frame_config.py
│   │   ├── frame_sidebar.py
│   │   ├── frame_images.py
│   │   ├── frame_folder.py
│   │   └── frame_thumbnail_preview.py
│   ├── images/              # Recursos gráficos
│   └── utils/               # Utilidades
├── tests/                   # Pruebas unitarias
├── VERSION                  # Archivo de versión principal
├── wallpaper_by_monitor.spec # Configuración PyInstaller
├── build_exe.bat            # Script de construcción automatizado
├── installer.iss            # Script de Inno Setup
└── README.md
```

> [!NOTE]
> En entornos de producción (EXE), los archivos modificables (`config.json`, logs, wallpapers) se gestionan automáticamente en `%APPDATA%\WallpaperByMonitor` para evitar pérdida de datos al actualizar.

## Contribución

Las contribuciones son bienvenidas. Por favor, sigue estas pautas:

1. Haz fork del repositorio
2. Crea una rama para tu feature (`git checkout -b feature/nueva-feature`)
3. Realiza tus cambios y añade pruebas
4. Asegúrate de que las pruebas pasen (`pytest tests/`)
5. Envía un pull request

### Guías de desarrollo

- Sigue PEP 8 para estilo de código
- Usa type hints en todas las funciones
- Mantén cobertura de pruebas por encima del 80%
- Documenta nuevas funcionalidades en el código

## Licencia

Este proyecto está bajo la Licencia MIT. Consulta el archivo [LICENSE](LICENSE) para más detalles.

## Autor

**Amado Ramos**

- GitHub: [@AmadoRamos](https://github.com/AmadoRamos)
- Repositorio: [wallpaper_by_monitor](https://github.com/AmadoRamos/wallpaper_by_monitor)

## Agradecimientos

- [CustomTkinter](https://github.com/TomSchimansky/CustomTkinter) por el excelente framework de GUI
- [PyStray](https://github.com/moses-palmer/pystray) por la integración con la bandeja del sistema
- [PyWinStyles](https://github.com/Wandmalfarbe/PyWinStyles) por los efectos visuales modernos de Windows

---

<div align="center">

⭐️ Si este proyecto te fue útil, considera darle una estrella en GitHub.

</div>
