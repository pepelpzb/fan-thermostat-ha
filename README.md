# 🌀 Termostato Inteligente (Sensación Térmica) para Ventilador para Home Assistant

[![hacs_badge](https://img.shields.io/badge/HACS-Custom-41BDF5.svg)](https://github.com/hacs/integration)
[![GitHub Release](https://img.shields.io/github/v/release/pepelpzb/fan-thermostat-ha)](https://github.com/pepelpzb/fan-thermostat-ha/releases)


Integración personalizada para Home Assistant que convierte cualquier ventilador de techo reversible de **6 velocidades** en un termostato climático inteligente basado en la **sensación térmica real** calculada (temperatura interior, humedad interior y PM2.5 exterior).

---

## ✨ Características principales

* **Cálculo avanzado de sensación térmica**: Combina temperatura interior, humedad relativa (punto de rocío) y concentración de partículas \(PM_{2.5}\) para reflejar el confort real.
* **Regulación automática de 6 velocidades**: Ajusta progresivamente el porcentaje del ventilador (pasos del `1` al `6`) en función de la diferencia entre la sensación térmica actual y la temperatura objetivo.
* **Modo Verano e Invierno (`cool` / `heat`)**:
  * **Refrigeración (`cool`)**: Giro hacia adelante (`forward`) para proyectar aire fresco hacia abajo.
  * **Calefacción (`heat`)**: Giro inverso (`reverse`) para recircular el aire caliente acumulado en el techo sin generar corriente directa.
* **Modo Noche (`sleep`)**: Limita la velocidad máxima permitida durante el descanso mediante una entidad numérica configurable (`1` a `6`).
* **Histéresis ajustable**: Controla el margen térmico de arranque (`0.1 °C` a `2.0 °C`) para evitar encendidos y apagados constantes.
* **Temporizador integrado**: Permite programar el apagado automático del termostato directamente desde la tarjeta o dispositivo.
* **Persistencia tras reinicios**: Guarda y restaura el modo HVAC activo, la temperatura objetivo, la histéresis, el límite nocturno y el temporizador tras reiniciar Home Assistant.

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

---

## 🎛️ Entidades creadas

Al completar la configuración se creará un dispositivo con las siguientes entidades:

| Entidad | Tipo | Descripción |
| :--- | :--- | :--- |
| **Termostato** | `climate` | Control principal de temperatura objetivo, modo (`off`, `cool`, `heat`) y preajuste (`none`, `sleep`). |
| **Sensación térmica** | `sensor` | Valor calculado en tiempo real ($^\circ\text{C}$) usado como referencia del termostato. |
| **Velocidad máxima noche** | `number` | Límite superior de velocidad (`1`–`6`) cuando el preajuste **Noche** está activo. |
| **Histéresis** | `number` | Diferencia mínima de temperatura ($0.1\,^\circ\text{C}$ – $2.0\,^\circ\text{C}$) necesaria para arrancar el ventilador. |
| **Temporizador** | `select` | Selector de apagado automático programado. |

---

## 🖥️ Tarjetas para el Panel (Lovelace)

```yaml
type: vertical-stack
cards:
  - type: thermostat
    entity: climate.termostato_ventilador
    features:
      - type: climate-hvac-modes
        hvac_modes:
          - 'off'
          - cool
          - heat
      - type: climate-preset-modes
        preset_modes:
          - none
          - sleep
  - type: entities
    entities:
      - entity: sensor.termostato_ventilador_sensacion_termica
        name: Sensación térmica
      - entity: number.termostato_ventilador_limite_velocidad_modo_noche
        name: Velocidad máx. noche (1-6)
      - entity: number.termostato_ventilador_histeresis
        name: Histéresis
      - entity: select.termostato_ventilador_temporizador_de_apagado
        name: Apagado automático
```


---

## 📄 Licencia

Distribuido bajo licencia **MIT** (consulta `LICENSE` en el repositorio).