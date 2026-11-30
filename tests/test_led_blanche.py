from machine import Pin, PWM
from time import sleep_ms

# DEL blanche : D2 / GPIO5
LED_BLANCHE_PIN = 5
MAX_DUTY = 1023

led_blanche = PWM(Pin(LED_BLANCHE_PIN), freq=1000)

# Fonction pour modifier l'intensite
def modifier_intensite(pourcentage):
    valeur = int(pourcentage * MAX_DUTY / 100)
    led_blanche.duty(valeur)

while True:
    modifier_intensite(0)
    print("Intensite : 0 %")
    sleep_ms(2000)

    modifier_intensite(20)
    print("Intensite : 20 %")
    sleep_ms(2000)

    modifier_intensite(100)
    print("Intensite : 100 %")
    sleep_ms(2000)
