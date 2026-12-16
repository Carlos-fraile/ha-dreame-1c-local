# Dreame 1C local

[![Validate](https://github.com/Carlos-fraile/ha-dreame-1c-local/actions/workflows/validate.yml/badge.svg)](https://github.com/Carlos-fraile/ha-dreame-1c-local/actions/workflows/validate.yml)
[![HACS Custom](https://img.shields.io/badge/HACS-Custom-41BDF5.svg)](https://hacs.xyz/docs/faq/custom_repositories)

Home Assistant integration to control the **Dreame / Xiaomi Mi Robot Vacuum-Mop 1C** (`dreame.vacuum.mc1808`) **locally**, over the miIO/MIoT protocol. No Xiaomi cloud needed once you have the token.

*Versión en español más abajo.*

## Features

- **Vacuum** entity: start, stop, pause, return to dock, locate, suction level.
- **Sensors**: battery, status, charging state, error code, filter / main brush / side brush life (% and hours left), total cleaned area, total cleaning time and number of cleanings.
- **Select**: suction level (Silent / Standard / Medium / Turbo).
- **Buttons**: locate, reset filter, reset main brush, reset side brush.
- Set up from the UI; English and Spanish translations.
- Gentle polling: one request per minute for the essentials, consumables every 30 minutes. A few missed polls are tolerated before the robot is shown as unavailable. (Polling this robot every few seconds made it drop off Wi-Fi.)

Not supported: maps, rooms, zones, scheduling or mop settings. For a full-featured integration with many more Dreame models, see [Tasshack/dreame-vacuum](https://github.com/Tasshack/dreame-vacuum). This one is a small, local-only alternative for the 1C.

## Requirements

- Home Assistant 2025.1 or newer.
- The robot's IP address (give it a fixed IP in your router) and its **miIO token** (32 hexadecimal characters). See [Getting the token](#getting-the-token).

## Getting the token

The token is created by Xiaomi when the robot is added to the Mi Home / Xiaomi Home app, and it is stored in the Xiaomi cloud. You only need to get it once; after that this integration works without the cloud.

### Option 1: from the official Xiaomi Home integration

If you use (or install) Xiaomi's official [Xiaomi Home integration](https://github.com/XiaoMi/ha_xiaomi_home) and log in with the account where the robot is registered, it downloads the tokens of all your devices and keeps them in a file inside your Home Assistant configuration folder:

```
config/.storage/xiaomi_home/miot_devices/<user id>_<region>.dict
```

To read it, run this in a Home Assistant terminal (for example the *Terminal & SSH* add-on, or `docker exec -it homeassistant sh` for a container install):

```sh
grep -oE '"(name|model|token)": "[^"]*"' /config/.storage/xiaomi_home/miot_devices/*.dict
```

It prints the name, model and token of each device, in that order. Look for the `dreame.vacuum.mc1808` model and copy the token that follows it. You can also open the file with the *File editor* or *Studio Code Server* add-ons and search for `token` next to the robot's name.

Once this integration is set up, you can remove the Xiaomi Home integration or disable its vacuum entities so the robot is not controlled twice. The token stays valid as long as the robot is not reset or re-paired in the app.

### Option 2: Xiaomi Cloud Tokens Extractor

[Xiaomi Cloud Tokens Extractor](https://github.com/PiotrMachowski/Xiaomi-cloud-tokens-extractor) (Windows program or Python script) logs in to your Xiaomi account and lists every device with its IP address and token. Choose the server region where the robot is registered (for example `de` for Europe).

## Installation

### HACS (recommended)

1. HACS → ⋮ → **Custom repositories** → add `https://github.com/Carlos-fraile/ha-dreame-1c-local`, type **Integration**.
2. Install **Dreame 1C local** and restart Home Assistant.

### Manual

Copy `custom_components/dreame_1c_local` into your `config/custom_components/` folder and restart Home Assistant.

## Configuration

Settings → Devices & services → **Add integration** → **Dreame 1C local**, then enter the IP address, the token and a name.

Options: polling interval (default 60 s, minimum 30 s).

## Notes

- If the robot is left idle off the dock, it goes to sleep and turns its Wi-Fi off; it will show as unavailable until you press its button or put it back on the dock.
- Tested with `dreame.vacuum.mc1808`. Other models will show a warning during setup; they may or may not work.

---

## En español

Integración para Home Assistant que controla en **local** el **Dreame / Xiaomi Mi Robot Vacuum-Mop 1C** (`dreame.vacuum.mc1808`) por el protocolo miIO/MIoT, sin pasar por la nube de Xiaomi.

**Qué incluye:** entidad de aspirador (empezar, parar, pausa, volver a la base, localizar y potencia), sensores (batería, estado, carga, código de error, vida del filtro y de los cepillos (en % y horas restantes), superficie, tiempo y número de limpiezas), selector de potencia y botones para localizar y reiniciar los consumibles. Se configura desde la interfaz y está traducida al español.

**Qué hace falta:** la IP del robot (mejor fija, reservada en el router) y su **token miIO** (32 caracteres).

**Cómo sacar el token:**

- **Con la integración oficial [Xiaomi Home](https://github.com/XiaoMi/ha_xiaomi_home):** al iniciar sesión con la cuenta donde está el robot, descarga los tokens de todos tus aparatos y los guarda en `config/.storage/xiaomi_home/miot_devices/<id de usuario>_<región>.dict`. Para verlos, ejecuta en un terminal de Home Assistant (complemento *Terminal & SSH*, o `docker exec -it homeassistant sh` si usas Docker):

  ```sh
  grep -oE '"(name|model|token)": "[^"]*"' /config/.storage/xiaomi_home/miot_devices/*.dict
  ```

  Saca el nombre, el modelo y el token de cada aparato, en ese orden: copia el token que va detrás de `dreame.vacuum.mc1808`. También puedes abrir el archivo con los complementos *File editor* o *Studio Code Server* y buscar `token` junto al nombre del robot. Una vez configurada esta integración, puedes quitar Xiaomi Home o desactivar sus entidades del aspirador. El token sigue valiendo mientras no reinicies de fábrica el robot ni lo vuelvas a vincular en la app.
- **Con [Xiaomi Cloud Tokens Extractor](https://github.com/PiotrMachowski/Xiaomi-cloud-tokens-extractor):** programa para Windows o script de Python que entra en tu cuenta de Xiaomi y lista todos tus aparatos con su IP y su token. Elige la región donde está dado de alta el robot (en Europa, `de`).

**Instalación:** en HACS → ⋮ → **Repositorios personalizados** → añade `https://github.com/Carlos-fraile/ha-dreame-1c-local` como **Integración**, instálala y reinicia Home Assistant. Después: Ajustes → Dispositivos y servicios → **Añadir integración** → **Dreame 1C local**.

**Notas:** consulta el robot una vez por minuto (consultarlo cada pocos segundos le hacía perder la Wi-Fi). Si se queda parado fuera de la base, se duerme y apaga la Wi-Fi hasta que pulses su botón o lo pongas en la base. No hay mapas, habitaciones ni programación; para eso está [Tasshack/dreame-vacuum](https://github.com/Tasshack/dreame-vacuum).

## License

MIT
