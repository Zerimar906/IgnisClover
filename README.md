<div align="center">
  <img src="assets/app_icon_shadow.png" alt="IgnisClover Logo" width="135" />
  <h1>IgnisClover</h1>
  <p><strong>«Forge &amp; Paper unidos bajo el trébol de fuego»</strong></p>

  <p>
    <img src="https://img.shields.io/badge/Versi%C3%B3n-v12.0.0-9333EA?style=for-the-badge" alt="Versión" />
    <img src="https://img.shields.io/badge/Windows-10%20%2F%2011-0284C7?style=for-the-badge" alt="Windows" />
    <img src="https://img.shields.io/badge/Python-3.12-10B981?style=for-the-badge" alt="Python" />
    <img src="https://img.shields.io/badge/Autor-Zerimar906-DC2626?style=for-the-badge" alt="Autor" />
  </p>

  <p>
    Plataforma integral de gestión de servidores de Minecraft para Windows. Diseñada para ofrecer la potencia, estabilidad y aislamiento de un entorno de hosting profesional desde una interfaz gráfica moderna, intuitiva y automatizada, sin requerir configuraciones manuales de red ni administración técnica avanzada.
  </p>

  <p>
    <a href="https://github.com/Zerimar906/IgnisClover/releases/latest"><strong>Descargar Instalador Oficial (v12.0.0)</strong></a> •
    <a href="https://github.com/Zerimar906/IgnisClover/issues">Reportar un Problema</a>
  </p>
</div>

---

## Arquitectura y Capacidades Principales

### 1. Despliegue Multi-Núcleo y Catálogo Universal de Versiones
- **Cobertura Total (`1.8` – `1.21.11+` y Snapshots):** Consulta en tiempo real las APIs oficiales de Mojang, PaperMC, Purpur y Modrinth para listar e instalar tanto versiones de legado como compilaciones experimentales recientes.
- **Compatibilidad Completa de Motores:** Soporte nativo para servidores de rendimiento y plugins (`Paper`, `Purpur`, `Spigot`, `Bukkit`), ecosistemas de mods (`NeoForge`, `Forge`, `Fabric`, `Quilt`), núcleos híbridos (`Arclight`) y `Vanilla` oficial.
- **Asistente de Creación Rápida y Plantillas:** Generación en un clic mediante configuraciones preoptimizadas (incluyendo soporte cruzado Java + Bedrock mediante Geyser) o importación directa de paquetes `.mrpack` y `.zip`.

### 2. Gestión Automatizada de Entornos Java (Auto-Java)
- **Detección Inteligente por Versión:** Analiza automáticamente la versión de Minecraft de cada instancia para asignar el entorno de ejecución exacto (**Java 8** para `1.8`?`1.16.5`, **Java 17** para `1.17`?`1.20.4` y **Java 21** para `1.20.5+`).
- **Aprovisionamiento Portátil con Progreso en Vivo:** Descarga y extrae los binarios oficiales de Eclipse Adoptium (Temurin) dentro del entorno aislado de la aplicación sin interferir con otras instalaciones del sistema.

### 3. Ecosistema Integrado de Contenido
- **Tienda Modrinth Filtrada por Contexto:** Búsqueda e instalación directa de Modpacks, Mods y Plugins con vista previa de iconos y filtrado automático según el motor y la versión activa del servidor.
- **Gestor de Scripts y Datapacks:** Administración centralizada de scripts de Skript (`.sk`) y paquetes de datos (`.zip`) con importación aislada.

### 4. Consola Avanzada, Telemetría y Control de Acceso
- **Monitor de Recursos en Tiempo Real:** Supervisión continua de uso de **CPU**, consumo de **memoria RAM** del proceso Java y contador dinámico de jugadores conectados.
- **Intérprete ANSI y Filtrado Instantáneo:** Renderizado de colores ANSI originales, detección de enlaces clicables, limpieza de historial, modo de pantalla expandida y filtros rápidos (`TODOS`, `INFO`, `WARN`, `ERROR`).
- **Administración Visual de Jugadores y Mundos:** Control gráfico de operadores (`OP`), lista blanca (`Whitelist`), jugadores baneados, edición de `server.properties` y gestión de carpetas de mundo.

### 5. Modo Hosting Persistente, Túneles Públicos y Nube Multi-PC
- **Conectividad sin Apertura de Puertos (`playit.gg`):** Vinculación oficial mediante autorización de terceros que despliega un túnel público seguro y muestra tu dirección fija en la consola.
- **Almacenamiento Independiente y Respaldos Programados:** Todas las instancias se gestionan de forma aislada en `%APPDATA%\IgnisCloverHost` con copias de seguridad automáticas (`30 min`, `1 h`, `3 h`, `6 h` o al detener) y restauración en un clic.
- **Sincronización en la Nube Privada (OAuth Device Flow):** Inicio de sesión integrado con GitHub para respaldar tus servidores en una bóveda privada y retomarlos en cualquier otro equipo.
- **Exportador Directo para Proveedores Externos:** Empaquetado optimizado en `.zip` listo para desplegar en *Sparked Host*, *Exaroton*, *Pterodactyl*, *Apex Hosting*, *Shockbyte*, *BisectHosting* y *Modrinth Servers*.

---

## Matriz de Compatibilidad

| Categoría | Motores Soportados | Rango de Versiones | Escenario Ideal |
| :--- | :--- | :--- | :--- |
| **Rendimiento y Plugins** | `Paper`, `Purpur`, `Spigot`, `Bukkit` | `1.8.8` – `1.21.11+` | Comunidades públicas, minijuegos y supervivencia optimizada |
| **Mods Modernos y Clásicos** | `NeoForge`, `Forge`, `Fabric`, `Quilt` | `1.8.9` – `1.21.11+` | Modpacks de aventura, ingeniería y contenido personalizado |
| **Arquitectura Híbrida** | `Arclight` | `1.18.2` – `1.21.4` | Servidores que combinan mods de Forge/NeoForge con plugins |
| **Oficial Mojang** | `Vanilla` (+ Snapshots) | `1.2.5` – `1.21.11+` | Experiencia original y pruebas de nuevas compilaciones |

---

## Instalación y Despliegue

### Opción A: Instalador Ejecutivo para Windows (Recomendado)
1. Dirígete a la sección de [**Releases**](https://github.com/Zerimar906/IgnisClover/releases) del repositorio.
2. Descarga el paquete `IgnisClover_Setup.exe` correspondiente a la última versión estable.
3. Ejecuta el asistente de instalación en Windows 10/11 e inicia **IgnisClover** desde el acceso directo o el menú Inicio.

### Opción B: Ejecución desde Código Fuente
```bash
git clone https://github.com/Zerimar906/IgnisClover.git
cd IgnisClover
pip install customtkinter pillow requests pygame psutil pyinstaller
python main.py
```

---

<div align="center">
  <sub>Diseñado y desarrollado por <strong>Zerimar906</strong> • Distribuido bajo licencia de código abierto</sub>
</div>
