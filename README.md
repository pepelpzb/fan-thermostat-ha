# 🌀 Termostato Inteligente (Sensación Térmica) para Ventilador para Home Assistant

[![hacs_badge](https://img.shields.io/badge/HACS-Custom-41BDF5.svg)](https://github.com/hacs/integration)
[![GitHub Release](https://img.shields.io/github/v/release/pepelpzb/fan-thermostat-ha)](https://github.com/pepelpzb/fan-thermostat-ha/releases)

Integración personalizada para **Home Assistant** que convierte cualquier ventilador de **6 velocidades** con inversión de giro en un termostato inteligente basado en la **sensación térmica real** de la habitación y un **rango de confort configurable**.

---

## ✨ Características principales

* **Cálculo avanzado de sensación térmica**: combina el algoritmo completo del **Índice de Calor (Heat Index) de la NOAA** (ecuación de Steadman + regresión de Rothfusz con ajustes por sequedad y humedad extrema) junto con un impacto lineal suave por calidad del aire exterior (**PM2.5** por encima de 15 µg/m³).
* **Dial con rango configurable**: define la temperatura mínima y máxima (`min_temp` / `max_temp`) desde el asistente inicial o desde **Configurar**.
* **Lecturas visibles en el termostato**: muestra la sensación térmica en el dial y la humedad actual de forma nativa (`current_humidity`), además de exponer temperatura y humedad interiores en atributos y sensores dedicados.
* **Control por rango de temperatura (`mínima` – `máxima`)**:
  * **Dentro del rango**: Zona de confort neutra; el ventilador permanece detenido en espera (`idle`).
  * **Por encima de la temperatura máxima (Verano)**: Activa el giro hacia adelante (`forward`) regulando de forma progresiva entre **velocidad 1 y 6** para refrescar.
  * **Por debajo de la temperatura mínima (Invierno)**: Activa el giro inverso (`reverse`) a **velocidad suave (1, máximo 2)** para recircular el aire cálido acumulado en el techo sin generar corrientes frías.
* **Dos modos de operación (`off` / `auto`)**: Simplifica el control a encendido automático o apagado completo.
* **Modo Noche (`sleep`)**: Limita la velocidad máxima permitida durante el descanso mediante una entidad numérica configurable (`1` a `6`).
* **Histéresis y protección de giro**: Evita arranques continuos alrededor de los límites (`0.1 °C` a `2.0 °C`) y detiene el motor antes de invertir el sentido de giro.
* **Temporizador integrado**: Permite programar el apagado automático del termostato (**Apagado**, **1 h**, **2 h** o **4 h**).
* **Reconfiguración y persistencia**: Permite cambiar el ventilador o los sensores en cualquier momento desde **Configurar**, y conserva todos los ajustes tras reiniciar Home Assistant.

---

## 🌡️ Fórmula de sensación térmica

1. **Heat Index oficial de la NOAA (Temperatura + Humedad)**:
   - Se evalúa primero la ecuación de **Steadman**.
   - Si el promedio supera los **80 °F (26,7 °C)**, se aplica la ecuación completa de regresión de **Rothfusz** junto con los ajustes oficiales de la NOAA para aire muy seco (`HR < 13 %`) o humedad extrema (`HR > 85 %`).
2. **Impacto suave por calidad del aire (PM2.5)**:
   - Cuando la concentración de partículas **PM2.5** supera los **15 µg/m³** (umbral diario de referencia de la OMS), se suma `+0,04 °C` por cada µg/m³ adicional:
     $$\text{Ajuste PM2.5} = (\text{PM2.5} - 15) \times 0{,}04$$

---

## 📋 Requisitos previos

Para configurar la integración necesitarás disponer en Home Assistant de:

1. Una entidad **`fan`** con soporte de porcentaje de velocidad (`set_percentage`) y dirección (`set_direction`: `forward` / `reverse`).
2. Un sensor de **temperatura interior** (`sensor`).
3. Un sensor de **humedad relativa interior** (`sensor`).
4. Un sensor de **calidad del aire / \(PM_{2.5}\)** (`sensor` en μg/m³).

---

## 🚀 Instalación

### Opción 1: Mediante HACS (Recomendado)

1. Abre **HACS** en tu instancia de Home Assistant.
2. Ve a **Integraciones** > menú superior derecho (`⋮`) > **Repositorios personalizados**.
3. Añade la URL de este repositorio:
   ```text
   https://github.com/pepelpzb/fan-thermostat-ha
   ```
4. Selecciona la categoría **Integración** y pulsa **Añadir**.
5. Busca **Termostato Ventilador** en HACS, pulsa **Descargar** y reinicia Home Assistant.

### Opción 2: Instalación manual

1. Descarga la última versión desde la sección [Releases](https://github.com/pepelpzb/fan-thermostat-ha).
2. Copia la carpeta `custom_components/fan_thermostat` dentro del directorio `/config/custom_components/` de tu Home Assistant.
3. Reinicia Home Assistant.

---

## ⚙️ Configuración

1. En Home Assistant, ve a **Ajustes** > **Dispositivos y servicios**.
2. Pulsa en **+ Añadir integración** en la esquina inferior derecha.
3. Busca **Termostato Ventilador** y selecciónalo.
4. Completa el asistente eligiendo un nombre y asociando tu ventilador y los tres sensores correspondientes.
5. Si necesitas cambiar alguna entidad más adelante, pulsa en **Configurar** dentro de la tarjeta de la integración.

---

## 🎛️ Entidades creadas

Al completar la configuración se creará un dispositivo con las siguientes entidades:

| Tipo | Entidad (ejemplo) | Descripción |
| :--- | :--- | :--- |
| `climate` | `climate.termostato_ventilador` | Termostato principal con rango objetivo, modos `off`/`auto` y preajustes `none`/`sleep`. |
| `sensor` | `sensor.termostato_ventilador_sensacion_termica` | Sensación térmica calculada (°C). |
| `sensor` | `sensor.termostato_ventilador_temperatura_interior` | Temperatura interior actual (°C). |
| `sensor` | `sensor.termostato_ventilador_humedad_interior` | Humedad interior actual (%). |
| `select` | `select.termostato_ventilador_temporizador` | Temporizador de apagado automático. |
| `number` | `number.termostato_ventilador_velocidad_maxima_noche` | Velocidad máxima permitida en modo noche. |
| `number` | `number.termostato_ventilador_histeresis` | Margen de histéresis (°C). |


---

## 🖥️ Ejemplo de tarjeta para Lovelace

### Opción 1: Tarjetas nativas de Home Assistant (Sin dependencias)

Esta configuración utiliza el dial doble oficial para ajustar el rango de temperatura (`mínima` y `máxima`), los botones de modo (`Apagado` / `Automático`), el preajuste (`Normal` / `Noche`) y los controles auxiliares:

```yaml
type: vertical-stack
cards:
  - type: thermostat
    entity: climate.termostato_ventilador
    name: Termostato Ventilador
    features:
      - type: climate-hvac-modes
        hvac_modes:
          - "off"
          - auto
      - type: climate-preset-modes
        preset_modes:
          - none
          - sleep
  - type: entities
    show_header_toggle: false
    entities:
      - entity: sensor.termostato_ventilador_sensacion_termica
        name: Sensación térmica
      - entity: sensor.termostato_ventilador_temperatura_interior
        name: Temperatura interior
      - entity: sensor.termostato_ventilador_humedad_interior
        name: Humedad interior
      - entity: select.termostato_ventilador_temporizador
        name: Apagado automático
      - entity: number.termostato_ventilador_velocidad_maxima_noche
        name: Velocidad máx. noche
      - entity: number.termostato_ventilador_histeresis
        name: Histéresis

```

### Opción 2: Diseño compacto con Mushroom Cards

Si utilizas [Mushroom Cards](https://github.com/piitaya/lovelace-mushroom) en tu panel:

```yaml
type: vertical-stack
cards:
  - type: custom:mushroom-climate-card
    entity: climate.termostato_ventilador
    name: Termostato Ventilador
    show_temperature_control: true
    hvac_modes:
      - "off"
      - auto
    collapsible_controls: false
  - type: custom:mushroom-chips-card
    alignment: center
    chips:
      - type: entity
        entity: sensor.termostato_ventilador_sensacion_termica
        icon_color: orange
      - type: entity
        entity: select.termostato_ventilador_temporizador
        icon_color: blue
      - type: entity
        entity: number.termostato_ventilador_velocidad_maxima_noche
        icon_color: indigo
```

> **Nota:** Sustituye `termostato_ventilador` en los identificadores de entidad (`entity`) si elegiste un nombre distinto durante el asistente de configuración.

---

## 🤖 Ejemplos de automatización

### Activar el modo noche automáticamente por horario

```yaml
alias: Termostato Ventilador - Modo Noche automático
description: Activa el preajuste Noche a las 23:00 y vuelve a Normal a las 07:30
mode: single
triggers:
  - trigger: time
    at: "23:00:00"
    id: noche
  - trigger: time
    at: "07:30:00"
    id: dia
actions:
  - choose:
      - conditions:
          - condition: trigger
            id: noche
        sequence:
          - action: climate.set_preset_mode
            target:
              entity_id: climate.termostato_ventilador
            data:
              preset_mode: sleep
      - conditions:
          - condition: trigger
            id: dia
        sequence:
          - action: climate.set_preset_mode
            target:
              entity_id: climate.termostato_ventilador
            data:
              preset_mode: none
```

### Apagar el termostato si se abre una ventana

```yaml
alias: Termostato Ventilador - Pausa por ventana abierta
description: Apaga el termostato si la ventana permanece abierta más de 1 minuto
mode: single
triggers:
  - trigger: state
    entity_id: binary_sensor.ventana_dormitorio
    to: "on"
    for:
      minutes: 1
actions:
  - action: climate.set_hvac_mode
    target:
      entity_id: climate.termostato_ventilador
    data:
      hvac_mode: "off"
```

---

## 🛠️ Solución de problemas

- **El ventilador no arranca al activar el modo `auto`:**
  - Comprueba que la **sensación térmica** supera el límite superior (o queda por debajo del inferior) en al menos el margen configurado en **Histéresis** (por defecto `0.3 °C`).
  - Verifica que los sensores de temperatura y humedad seleccionados no estén en estado `unknown` o `unavailable`.
- **El ventilador gira en sentido contrario al esperado:**
  - Algunos controladores de ventilador de techo invierten los comandos `forward` y `reverse` según su cableado o firmware (Tuya/LocalTuya/Zigbee). Puedes invertir la dirección desde la configuración del propio dispositivo en Home Assistant o intercambiando `forward` y `reverse` en `climate.py`.
- **La integración no aparece tras copiar los archivos:**
  - Asegúrate de haber reiniciado Home Assistant por completo (no basta con recargar YAML) y de que la ruta sea exactamente `config/custom_components/fan_thermostat/manifest.json`.
- **Errores tras actualizar la integración:**
  - Si actualizaste desde un

---

## 📄 Licencia

Distribuido bajo licencia **MIT** (consulta `LICENSE` en el repositorio).