
from machine import Pin
from time import ticks_ms, ticks_diff, sleep_ms

# D10 / GPIO21 selon le livrable 1
# Brochage a confirmer
BOUTON_PIN = 21

bouton = Pin(BOUTON_PIN, Pin.IN, Pin.PULL_UP)

mode_manuel = False
dernier_appui = 0
ancien_etat = 1

while True:
    etat = bouton.value()
    maintenant = ticks_ms()

    # Detection d'un nouvel appui avec anti-rebond simple
    if ancien_etat == 1 and etat == 0:
        if ticks_diff(maintenant, dernier_appui) > 200:
            mode_manuel = not mode_manuel
            dernier_appui = maintenant

            if mode_manuel:
                print("Mode MANUEL")
            else:
                print("Mode AUTOMATIQUE")

    ancien_etat = etat
    sleep_ms(10)
