# ESP32 WiFi Scanner con OLED

Scanner de redes WiFi para una placa **ESP32 con pantalla OLED integrada** (ideaSpark), escrito en **MicroPython**.
Detecta las redes de 2.4 GHz que hay alrededor, las ordena por intensidad de señal y las muestra en la consola serie y en la pantalla.

## Qué hace

- Escanea los access points cercanos con `network.WLAN().scan()`.
- Ordena las redes de la señal más fuerte a la más débil (RSSI).
- **Por consola** muestra, para cada red:
  - SSID (si la red es oculta, lo indica en lugar de dejarlo vacío)
  - BSSID (la MAC del AP)
  - canal
  - RSSI en dBm, con una interpretación de la calidad
  - tipo de seguridad, con su nombre legible (lo arma a partir de las constantes `SEC_*` del firmware)
  - si la red es oculta
- **En el OLED** muestra una red por pantalla, con **SSID, RSSI y canal**, y pasa a la siguiente cada pocos segundos.

### Cómo interpreta el RSSI

| RSSI (dBm) | Calidad |
|---|---|
| 0 a -50 | Excelente: estás al lado del AP |
| -51 a -67 | Buena: alcanza para video y llamadas |
| -68 a -75 | Aceptable: navegás, pero se puede cortar |
| -76 a -85 | Débil: se corta seguido |
| menos de -85 | Casi no sirve |

## Hardware

| Componente | Detalle |
|---|---|
| Placa | ESP32 ideaSpark (WiFi 2.4 GHz + BLE) con OLED 0.96" integrado |
| Pantalla | SSD1306, 128×64, por I²C |
| Bus I²C | `SDA = GPIO21`, `SCL = GPIO22` |
| Dirección del OLED | `0x3C` |
| USB-serial | CH340 (en Linux funciona sin instalar driver) |

Los pines se verificaron con un scan I²C en la placa real. No hace falta pin de reset para el OLED.

## Requisitos

1. **Firmware MicroPython** para ESP32 cargado en la placa.
2. **Driver `ssd1306`**. No viene en el firmware: es un archivo aparte. Se instala de una de estas dos formas:
   - con la placa conectada a una red WiFi:
     ```python
     import mip
     mip.install("ssd1306")
     ```
   - o copiando `ssd1306.py` desde [micropython-lib](https://github.com/micropython/micropython-lib/tree/master/micropython/drivers/display/ssd1306) a la placa.

## Uso

1. Copiá el script a la placa como `main.py` (así corre solo al encenderla) o ejecutalo desde el REPL.
2. Mirá la consola serie para el detalle completo de cada red.
3. La pantalla va rotando entre las redes encontradas.
4. `Ctrl+C` corta el loop de la pantalla.

## Limitaciones

- Solo ve redes de **2.4 GHz**: la radio del ESP32 no trabaja en 5 GHz.
- Hace **un solo scan** al arrancar: si aparece una red nueva, hay que volver a correrlo.
- La fuente del OLED es fija de 8×8 px, así que entran **16 caracteres por línea y 8 líneas**. Por eso la pantalla muestra solo SSID, RSSI y canal, y los SSID largos se recortan.
- El firmware estándar de MicroPython **no expone modo monitor**: el scanner ve los APs, pero no puede capturar tramas 802.11 crudas.

## Qué aprendí

- Cómo es la respuesta de `scan()`: `(ssid, bssid, canal, RSSI, seguridad, oculta)`.
- **RSSI**: es una potencia en dBm. Cuanto más cerca de 0, mejor la señal.
- **Canales en 2.4 GHz**: los centros están separados 5 MHz y cada canal ocupa unos 22 MHz, así que solo **1, 6 y 11** no se pisan. Una red en el canal 5 interfiere con el 1 y con el 6.
- **Redes ocultas**: igual aparecen en el scan (BSSID, canal y señal); solo mandan el SSID vacío. Ocultar el nombre no es una medida de seguridad.
- **BSSID**: la primera mitad (OUI) identifica al fabricante y la segunda al equipo.
- **I²C**: un bus de dos cables (SDA para los datos, SCL para el reloj) donde cada dispositivo tiene una dirección. Un `ENODEV` significa que nadie respondió en esa dirección.
- **Framebuffer**: `display.text()` dibuja en un buffer en la RAM y `display.show()` lo manda entero a la pantalla.

## Próximos pasos

- Recomendar el mejor canal (1, 6 u 11) según las redes detectadas y su señal.
- Re-escanear periódicamente en lugar de una sola vez.
- Usar el botón BOOT (GPIO0) para ver el detalle de una red (BSSID, seguridad).
- Base para un detector de **evil twin**: mismo SSID con distinta BSSID.
