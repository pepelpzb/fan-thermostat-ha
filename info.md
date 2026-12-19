# 🌀 Termostato Ventilador (Sensación Térmica)

Controla un ventilador de techo o de pie de **6 velocidades** (con modo verano/invierno) como un termostato inteligente en **Home Assistant**, regulando automáticamente su velocidad y sentido de giro según la **sensación térmica real** de la estancia.

## ✨ Características principales

* **Cálculo de sensación térmica**: Combina temperatura interior, humedad relativa y partículas en suspensión ($PM_{2.5}$) para ajustar el confort térmico real.
* **Control automático de 6 velocidades**: Adapta de forma progresiva la velocidad del ventilador (`1` a `6`) según la diferencia entre la sensación térmica y la temperatura objetivo.
* **Modo Verano e Invierno (`cool` / `heat`)**:
  * **Refrigeración (`cool`)**: Giro hacia adelante (`forward`) para generar brisa descendente.
  * **Calefacción (`heat`)**: Giro inverso (`reverse`) para redistribuir el aire cálido acumulado en el techo.
* **Modo Noche (`sleep`)**: Limita la velocidad máxima del ventilador durante el descanso mediante un control deslizante configurable (`1` a `6`).
* **Histéresis configurable**: Evita encendidos y apagados continuos alrededor de la temperatura objetivo (`0.1 °C` a `2.0 °C`).
* **Temporizador de apagado automático**: Programa el apagado del termostato desde la propia interfaz.
* **Persistencia tras reinicios**: Conserva el modo activo, la temperatura objetivo, la histéresis y la velocidad máxima nocturna al reiniciar Home Assistant.

## 📋 Requisitos

* Un ventilador compatible con control de porcentaje de velocidad (`fan`) y sentido de giro (`forward` / `reverse`).
* Un sensor de temperatura interior (`sensor`).
* Un sensor de humedad relativa interior (`sensor`).
* Un sensor de calidad del aire / $PM_{2.5}$ (`sensor`).

## ⚙️ Configuración

1. Ve a **Ajustes** > **Dispositivos y servicios**.
2. Pulsa en **+ Añadir integración** y busca **Termostato Ventilador**.
3. Selecciona tu ventilador y los tres sensores correspondientes en el asistente visual.
