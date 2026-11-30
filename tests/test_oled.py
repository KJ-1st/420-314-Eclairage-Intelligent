
from machine import Pin, I2C

# Broches prevues dans le livrable 1
# SDA : A4 / GPIO11
# SCL : A5 / GPIO12
# A confirmer sur le Nano ESP32
SDA_PIN = 11
SCL_PIN = 12

i2c = I2C(
    0,
    sda=Pin(SDA_PIN),
    scl=Pin(SCL_PIN),
    freq=100000
)

appareils = i2c.scan()

if appareils:
    print("Appareils I2C detectes :")
    for adresse in appareils:
        print(hex(adresse))
else:
    print("Aucun appareil I2C detecte")
