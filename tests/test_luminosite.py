from machine import Pin, ADC
from time import sleep_ms

# Capteur de luminosite : A3 / GPIO4
LUMINOSITE_PIN = 4

capteur = ADC(Pin(LUMINOSITE_PIN))

while True:
    # Lecture du capteur
    valeur = capteur.read_u16()

    # Conversion en pourcentage
    luminosite = int(valeur * 100 / 65535)

    print("Valeur ADC :", valeur)
    print("Luminosite :", luminosite, "%")

    sleep_ms(500)
