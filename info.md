# 🌀 Termostato Ventilador (Sensación Térmica)

Controla un ventilador de techo o de pie de **6 velocidades** con inversión de giro como un termostato inteligente en **Home Assistant**, regulando automáticamente su velocidad y sentido de giro según la **sensación térmica real** y un **rango de temperatura configurable**.

## ✨ Características principales

* **Cálculo de sensación térmica**: Combina temperatura interior, humedad relativa y partículas en suspensión ($PM_{2.5}$) para ajustar el confort térmico real.
* **Control por rango (`mínima` – `máxima`)**:
  * **Dentro del rango**: El ventilador permanece en espera (`idle`).
  * **Por encima de la máxima (Verano)**: Giro normal (`forward`) progresivo de **velocidad 1 a 6** para refrescar.
  * **Por debajo de la mínima (Invierno)**: Giro inverso (`reverse`) suave a **velocidad 1 (máximo 2)** para redistribuir el aire cálido del techo sin corrientes frías.
* **Dos modos (`off` y `auto`)**: Control sencillo entre apagado y funcionamiento automático.
* **Modo Noche (`sleep`)**: Limita la velocidad máxima del ventilador durante el descanso (`1` a `6`).
* **Histéresis y protección de motor**: Evita arranques continuos (`0.1 °C` a `2.0 °C`) y detiene el giro antes de invertir la dirección.
* **Temporizador y persistencia**: Apagado programado (`Apagado`, `1 h`, `2 h`, `4 h`), reconfiguración desde la interfaz y conservación de ajustes tras reinicios.

## 📋 Requisitos

* Un ventilador compatible con control de porcentaje de velocidad (`fan`) y sentido de giro (`forward` / `reverse`).
* Un sensor de temperatura interior (`sensor`).
* Un sensor de humedad relativa interior (`sensor`).
* Un sensor de calidad del aire / $PM_{2.5}$ (`sensor`).

## ⚙️ Configuración

1. Ve a **Ajustes** > **Dispositivos y servicios**.
2. Pulsa en **+ Añadir integración** y busca **Termostato Ventilador**.
3. Selecciona tu ventilador y los tres sensores correspondientes en el asistente visual.
