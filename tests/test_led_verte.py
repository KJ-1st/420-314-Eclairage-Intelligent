

from machine import Pin
from time import sleep_ms

# Canal vert de la DEL RGB
# D3 / GPIO6 selon votre livrable
LED_RGB_VERTE = 6

led_verte = Pin(LED_RGB_VERTE, Pin.OUT)

# True si le module est actif a l'etat bas
ACTIVE_LOW = False

while True:
    # Allumer le canal vert
    led_verte.value(0 if ACTIVE_LOW else 1)
    print("RGB : VERT ALLUME")
    sleep_ms(1000)

    # Eteindre le canal vert
    led_verte.value(1 if ACTIVE_LOW else 0)
    print("RGB : ETEINTE")
    sleep_ms(1000)

