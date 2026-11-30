
from machine import Pin
from time import sleep_ms

# DEL verte : D3 / GPIO6 selon le livrable 1
# Numerotation a confirmer sur la carte
LED_VERTE_PIN = 6

led_verte = Pin(LED_VERTE_PIN, Pin.OUT)

while True:
    led_verte.value(1)
    print("DEL verte allumee")
    sleep_ms(1000)

    led_verte.value(0)
    print("DEL verte eteinte")
    sleep_ms(1000)
