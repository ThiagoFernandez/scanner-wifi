import network
from machine import Pin, SPI, I2C
import ssd1306
import time

wlan = network.WLAN()
wlan.active(True)
seguridad = {getattr(wlan, k): k for k in dir(wlan) if k.startswith('SEC_')}
redes=wlan.scan()
redes_mostrar = []
for red in sorted(redes, key=lambda red: red[3], reverse=True):
    ssid = red[0].decode('utf-8', 'ignore') if red[0].decode('utf-8', 'ignore')!="" else "ssid escondido"
    bssid = red[1].hex(':')  
    rssi = red[3]
    channel = red[2]
    security = red[4]
    seguridad_dato = seguridad.get(security, f"Desconocida ({red[4]})")
    hidden = red[5]
    if rssi >= -50:
        rssi_dato = "Excelente: Estas al lado del AP"
    elif rssi >= -67:
        rssi_dato = "Buena: alcanza para video y llamadas"
    elif rssi >= -75:
        rssi_dato = "Aceptable: navegas, pero se puede cortar"
    elif rssi >= -85:
        rssi_dato = "Debil: se corta seguido"
    else:
        rssi_dato = "Casi no sirve"
    print(f"ssid: {ssid}\nbssid: {bssid}\nchannel: {channel}\nRSSI: {rssi}dBm, {rssi_dato}\nsecurity: {security} - {seguridad_dato}\nhidden: {hidden}\n---")

i2c = I2C(sda=Pin(21), scl=Pin(22)) # esto es el bus
display = ssd1306.SSD1306_I2C(128, 64, i2c) # 128 es el ancho y 64 es el alto

try:
    while True:
        for i, red in enumerate(sorted(redes, key=lambda red: red[3], reverse=True)):
            display.fill(0)
            ssid = red[0].decode('utf-8', 'ignore') or "<oculta>"
            rssi = red[3]
            canal = red[2]
            bssid = red[1].hex(':')

            ssid1 = ""
            ssid2 = ""

            if len(ssid) > 16:
                ssid1 += ssid[:16]
                ssid2 += ssid[16:]
            else:
                ssid1+= ssid
                

            # display.text va dibujando texto en el buffer. 0, 0 son x e y. el 3 numero es el color pero como es monocromatico solo esta 0 y 1
            display.text(f"({i+1}/{len(redes)})", 0, 0, 1)
            display.text(f"{ssid1}", 0, 14, 1)
            display.text(f"{ssid2}", 0, 26, 1)
            display.text(f"RSSI: {rssi}dBm", 0, 38, 1)
            display.text(f"Canal: {canal}", 0, 50, 1) 
            display.show() # aca manda el buffer entero por el bus i2c
            time.sleep(3)
except KeyboardInterrupt:
    pass
