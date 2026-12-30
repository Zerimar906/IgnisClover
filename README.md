<div align="center">
  <img src="assets/app_icon_shadow.png" alt="IgnisClover Logo" width="130" />
  <h1>IgnisClover</h1>
  <p><strong>«Forge &amp; Paper unidos bajo el trébol de fuego»</strong></p>

    <p>
    <img src="https://img.shields.io/badge/Versi%C3%B3n-v12.0.0-9333EA?style=for-the-badge" alt="Versión" />
    <img src="https://img.shields.io/badge/Windows-10%20%2F%2011-0284C7?style=for-the-badge" alt="Windows" />
    <img src="https://img.shields.io/badge/Python-3.12-10B981?style=for-the-badge" alt="Python" />
    <img src="https://img.shields.io/badge/Autor-Zerimar906-DC2626?style=for-the-badge" alt="Autor" />
  </p>

  <p>
    Gestor de escritorio moderno, rápido y todo-en-uno para crear, configurar, optimizar, respaldar en la nube y publicar servidores de Minecraft en Windows para <strong>todas las versiones</strong> sin necesidad de conocimientos técnicos avanzados.
  </p>

  <p>
    <a href="https://github.com/Zerimar906/IgnisClover/releases/latest"><strong>Descargar Instalador (v12.0.0)</strong></a> •
    <a href="https://github.com/Zerimar906/IgnisClover/issues">Reportar un Problema</a>
  </p>
</div>

---

## Características Principales

- **Soporte Universal de Versiones (`1.8` – `1.21.11+` y Snapshots):** Obtención dinámica en tiempo real de todas las compilaciones disponibles desde las APIs oficiales, incluyendo las versiones más nuevas (`1.21.11`, `1.21.10`, `1.21.8`, `1.21.4`, `1.21.1`) y versiones clásicas de legado (`1.20.4`, `1.20.1`, `1.18.2`, `1.16.5`, `1.12.2`, `1.8.9`).
- **Auto-Java Inteligente (`Java 8`, `Java 17` y `Java 21`):** Detecta automáticamente qué versión de Java requiere cada núcleo de Minecraft, descarga el paquete oficial de Eclipse Adoptium con barra de progreso en vivo y lo asigna sin intervención manual.
- **Explorador Integrado de Modpacks, Mods, Plugins, Scripts y Datapacks:** Busca e instala contenido directamente desde Modrinth filtrado automáticamente por la versión exacta y el motor de tu servidor, además de gestionar scripts `.sk` y datapacks `.zip`.
- **Túneles Públicos con `playit.gg`:** Vinculación oficial mediante código de autorización para abrir tu servidor al público sin abrir puertos en el router y mostrando tu dominio fijo en tiempo real.
- **Consola en Vivo Avanzada y Telemetría:** Monitor de **CPU**, **RAM** y **jugadores conectados** en tiempo real, filtrado instantáneo por nivel (`TODOS`, `INFO`, `WARN`, `ERROR`), coloreado ANSI real, enlaces clicables y modo de pantalla expandida.
- **Modo Hosting Persistente + Nube Privada Multi-PC:** Almacenamiento aislado de instancias en `%APPDATA%\IgnisCloverHost`, exportación directa en `.zip` para los principales hostings (*Sparked Host*, *Exaroton*, *Pterodactyl*, *Apex Hosting*, *Shockbyte*, *BisectHosting*, *Modrinth Servers*) y sincronización en la nube con inicio de sesión OAuth de GitHub.
- **Copias de Seguridad Automáticas:** Programación de respaldos periódicos (`30 min`, `1 h`, `3 h`, `6 h` o al detener el servidor) con rotación automática y restauración en 1 clic.

---

## Núcleos y Versiones Soportadas

| Categoría | Motores Incluidos | Versiones de Referencia | Uso Recomendado |
| :--- | :--- | :--- | :--- |
| **Rendimiento y Plugins** | `Paper`, `Purpur`, `Spigot`, `Bukkit` | `1.21.11`, `1.21.8`, `1.21.4`, `1.20.4`, `1.8.9` y todas | Servidores públicos, minijuegos y supervivencia optimizada |
| **Mods Modernos y Clásicos** | `NeoForge`, `Forge`, `Fabric`, `Quilt` | `1.21.11`, `1.21.10`, `1.21.4`, `1.21.1`, `1.20.1`, `1.12.2` y todas | Modpacks pesados, mods técnicos y de aventura |
| **Híbrido (Mods + Plugins)** | `Arclight` | `1.21.4`, `1.21.1`, `1.20.4`, `1.20.1`, `1.19.2`, `1.18.2` | Combinar mods de Forge/NeoForge con plugins de Paper/Spigot |
| **Oficial** | `Vanilla` (+ Snapshots al día) | `1.21.11` hasta `1.2.5` y últimas Snapshots | Experiencia original de Mojang |

---

## Instalación Rápida (Windows)

1. Ve a la sección de [**Releases**](https://github.com/Zerimar906/IgnisClover/releases).
2. Descarga el instalador `IgnisClover_Setup.exe`.
3. Ejecuta el asistente de instalación y abre **IgnisClover** desde tu escritorio o menú Inicio.

---

## Ejecución desde Código Fuente

```bash
git clone https://github.com/Zerimar906/IgnisClover.git
cd IgnisClover
pip install customtkinter pillow requests pygame psutil pyinstaller
python main.py
```

---

<div align="center">
  <sub>Desarrollado con dedicación por <strong>Zerimar906</strong></sub>
</div>
