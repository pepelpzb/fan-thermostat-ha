# 🌀 Termostato Inteligente (Sensación Térmica) para Ventilador para Home Assistant

[![hacs_badge](https://img.shields.io/badge/HACS-Custom-41BDF5.svg)](https://github.com/hacs/integration)
[![GitHub Release](https://img.shields.io/github/v/release/pepelpzb/fan-thermostat-ha)](https://github.com/pepelpzb/fan-thermostat-ha/releases)

Integración personalizada para **Home Assistant** que convierte cualquier ventilador de **6 velocidades** con inversión de giro en un termostato inteligente basado en la **sensación térmica real** de la habitación y un **rango de confort configurable**.

---

## ✨ Características principales

* **Cálculo avanzado de sensación térmica**: Combina temperatura interior, humedad relativa (punto de rocío) y concentración de partículas \(PM_{2.5}\) para reflejar el confort real.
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

## Fórmula de sensación térmica

1. **Base térmica y humedad (Humidex)**:
   Se calcula el punto de rocío a partir de la temperatura ($T$) y humedad ($H$) interiores para obtener la temperatura aparente inicial.
2. **Penalización por PM2.5 exterior**:
   Cuando la concentración exterior supera el umbral óptimo de **15 µg/m³**, se suma `+0.04 °C` a la sensación térmica por cada `1 µg/m³` adicional:
   $$\text{Ajuste PM2.5} = (\text{PM2.5} - 15) \times 0.04$$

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

| Entidad | Tipo | Descripción |
| :--- | :--- | :--- |
| **Termostato** | `climate` | Control principal con selector de rango (`mínima` y `máxima`), modo (`off`, `auto`) y preajuste (`none`, `sleep`). |
| **Sensación térmica** | `sensor` | Valor calculado en tiempo real ($^\circ\text{C}$) usado como referencia del termostato. |
| **Velocidad máxima noche** | `number` | Límite superior de velocidad (`1`–`6`) cuando el preajuste **Noche** está activo. |
| **Histéresis** | `number` | Margen térmico ($0.1\,^\circ\text{C}$ – $2.0\,^\circ\text{C}$) necesario fuera del rango para arrancar el ventilador. |
| **Temporizador** | `select` | Selector de apagado automático (`Apagado`, `1 hora`, `2 horas`, `4 horas`). |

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
        name: Sensación térmica actual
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

## 📄 Licencia

Distribuido bajo licencia **MIT** (consulta `LICENSE` en el repositorio).