
from machine import Pin
from time import sleep_ms

# Broche prevue dans le livrable 1 : D7 / GPIO10
# Correspondance a verifier sur le Nano ESP32
PIR_PIN = 10

pir = Pin(PIR_PIN, Pin.IN)

while True:
    mouvement = pir.value()

    if mouvement == 1:
        print("Mouvement detecte")
    else:
        print("Aucun mouvement")

    sleep_ms(500)
