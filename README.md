<div align="center">
  <img src="assets/app_icon_shadow.png" alt="IgnisClover Logo" width="130" />
  <h1>IgnisClover</h1>
  <p><strong>?Forge & Paper unidos bajo el tr?bol de fuego?</strong></p>

  <p>
    <img src="https://shields.io" alt="Versi?n" />
    <img src="https://shields.io" alt="Windows" />
    <img src="https://shields.io" alt="Python" />
    <img src="https://shields.io" alt="Autor" />
  </p>

  <p>
    Gestor de escritorio moderno, r?pido y todo-en-uno para crear, configurar, optimizar, respaldar en la nube y publicar servidores de Minecraft en Windows para <strong>todas las versiones</strong> sin necesidad de conocimientos t?cnicos avanzados.
  </p>

  <p>
    <a href="https://github.com"><strong>Descargar Instalador (v12.0.0)</strong></a> ?
    <a href="https://github.com">Reportar un Problema</a>
  </p>
</div>

---

## Caracter?sticas Principales

- **Soporte Universal de Versiones (`1.8` ? `1.21.11+` y Snapshots):** Obtenci?n din?mica en tiempo real de todas las compilaciones disponibles desde las APIs oficiales, incluyendo las versiones m?s nuevas (`1.21.11`, `1.21.10`, `1.21.8`, `1.21.4`, `1.21.1`) y versiones cl?sicas de legado (`1.20.4`, `1.20.1`, `1.18.2`, `1.16.5`, `1.12.2`, `1.8.9`).
- **Auto-Java Inteligente (`Java 8`, `Java 17` y `Java 21`):** Detecta autom?ticamente qu? versi?n de Java requiere cada n?cleo de Minecraft, descarga el paquete oficial de Eclipse Adoptium con barra de progreso en vivo y lo asigna sin intervenci?n manual.
- **Explorador Integrado de Modpacks, Mods, Plugins, Scripts y Datapacks:** Busca e instala contenido directamente desde Modrinth filtrado autom?ticamente por la versi?n exacta y el motor de tu servidor, adem?s de gestionar scripts `.sk` y datapacks `.zip`.
- **T?neles P?blicos con `playit.gg`:** Vinculaci?n oficial mediante c?digo de autorizaci?n para abrir tu servidor al p?blico sin abrir puertos en el router y mostrando tu dominio fijo en tiempo real.
- **Consola en Vivo Avanzada y Telemetr?a:** Monitor de **CPU**, **RAM** y **jugadores conectados** en tiempo real, filtrado instant?neo por nivel (`TODOS`, `INFO`, `WARN`, `ERROR`), coloreado ANSI real, enlaces clicables y modo de pantalla expandida.
- **Modo Hosting Persistente + Nube Privada Multi-PC:** Almacenamiento aislado de instancias en `%APPDATA%\IgnisCloverHost`, exportaci?n directa en `.zip` para los principales hostings (*Sparked Host*, *Exaroton*, *Pterodactyl*, *Apex Hosting*, *Shockbyte*, *BisectHosting*, *Modrinth Servers*) y sincronizaci?n en la nube con inicio de sesi?n OAuth de GitHub.
- **Copias de Seguridad Autom?ticas:** Programaci?n de respaldos peri?dicos (`30 min`, `1 h`, `3 h`, `6 h` o al detener el servidor) con rotaci?n autom?tica y restauraci?n en 1 clic.

---

## N?cleos y Versiones Soportadas

| Categor?a | Motores Incluidos | Versiones de Referencia | Uso Recomendado |
| :--- | :--- | :--- | :--- |
| **Rendimiento y Plugins** | `Paper`, `Purpur`, `Spigot`, `Bukkit` | `1.21.11`, `1.21.8`, `1.21.4`, `1.20.4`, `1.8.9` y todas | Servidores p?blicos, minijuegos y supervivencia optimizada |
| **Mods Modernos y Cl?sicos** | `NeoForge`, `Forge`, `Fabric`, `Quilt` | `1.21.11`, `1.21.10`, `1.21.4`, `1.21.1`, `1.20.1`, `1.12.2` y todas | Modpacks pesados, mods t?cnicos y de aventura |
| **H?brido (Mods + Plugins)** | `Arclight` | `1.21.4`, `1.21.1`, `1.20.4`, `1.20.1`, `1.19.2`, `1.18.2` | Combinar mods de Forge/NeoForge con plugins de Paper/Spigot |
| **Oficial** | `Vanilla` (+ Snapshots al d?a) | `1.21.11` hasta `1.2.5` y ?ltimas Snapshots | Experiencia original de Mojang |

---

## Instalaci?n R?pida (Windows)

1. Ve a la secci?n de [**Releases**](https://github.com).
2. Descarga el instalador `IgnisClover_Setup.exe`.
3. Ejecuta el asistente de instalaci?n y abre **IgnisClover** desde tu escritorio o men? Inicio.

---

## Ejecuci?n desde C?digo Fuente

```bash
git clone https://github.com
cd IgnisClover
pip install customtkinter pillow requests pygame psutil pyinstaller
python main.py
```

---

<div align="center">
  <sub>Desarrollado con dedicaci?n por <strong>Zerimar906</strong></sub>
</div>
