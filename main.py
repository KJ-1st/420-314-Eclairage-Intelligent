
from machine import Pin, ADC, PWM, I2C
from time import ticks_ms, ticks_diff, sleep_ms

# =====================================
# CONFIGURATION DES BROCHES
# =====================================

PIN_LUMINOSITE = 4     # A3
PIN_PIR = 10           # D7
PIN_LED_BLANCHE = 5    # D2
PIN_RGB_VERTE = 6      # D3
PIN_BOUTON = 21        # D10
PIN_SDA = 11           # A4
PIN_SCL = 12           # A5

# =====================================
# PARAMETRES
# =====================================

SEUIL_NUIT = 40
HYSTERESIS = 5
DUREE_MOUVEMENT = 5000  # 5 secondes

RGB_ACTIVE_LOW = False
LDR_INVERSE = False

# =====================================
# INITIALISATION
# =====================================

capteur = ADC(Pin(PIN_LUMINOSITE))
capteur.atten(ADC.ATTN_11DB)

pir = Pin(PIN_PIR, Pin.IN)
bouton = Pin(PIN_BOUTON, Pin.IN, Pin.PULL_UP)

led_blanche = PWM(Pin(PIN_LED_BLANCHE), freq=1000)
led_verte = Pin(PIN_RGB_VERTE, Pin.OUT)

# =====================================
# FONCTIONS
# =====================================

def lire_luminosite():
    valeur = capteur.read_u16()
    pourcentage = int(valeur * 100 / 65535)

    if LDR_INVERSE:
        pourcentage = 100 - pourcentage

    return valeur, pourcentage


def modifier_intensite(pourcentage):
    valeur = int(pourcentage * 65535 / 100)
    led_blanche.duty_u16(valeur)


def afficher_rgb(actif):
    if RGB_ACTIVE_LOW:
        led_verte.value(0 if actif else 1)
    else:
        led_verte.value(1 if actif else 0)


# =====================================
# ECRAN OLED
# =====================================

ecran = None

try:
    import ssd1306

    i2c = I2C(
        0,
        sda=Pin(PIN_SDA),
        scl=Pin(PIN_SCL),
        freq=100000
    )

    adresses = i2c.scan()
    adresse = None

    if 0x3C in adresses:
        adresse = 0x3C
    elif 0x3D in adresses:
        adresse = 0x3D

    if adresse is not None:
        ecran = ssd1306.SSD1306_I2C(
            128, 32, i2c, addr=adresse
        )
        print("OLED connecte")
    else:
        print("OLED non detecte")

except Exception as erreur:
    print("OLED indisponible :", erreur)


def afficher_oled(mode, luminosite, intensite):
    global ecran

    if ecran is None:
        return

    try:
        ecran.fill(0)
        ecran.text("MODE: " + mode, 0, 0)
        ecran.text("LUMIERE: {}%".format(luminosite), 0, 11)
        ecran.text("LAMPE: {}%".format(intensite), 0, 22)
        ecran.show()

    except Exception as erreur:
        print("Erreur OLED :", erreur)
        ecran = None


# =====================================
# VARIABLES DU SYSTEME
# =====================================

mode_manuel = False
dernier_mouvement = None

valeur_adc, luminosite = lire_luminosite()
nuit = luminosite < SEUIL_NUIT
intensite = -1

etat_brut = bouton.value()
etat_stable = etat_brut

maintenant = ticks_ms()
dernier_changement = maintenant
derniere_mesure = maintenant
dernier_oled = maintenant
dernier_log = maintenant

print("=== LAMPADAIRE INTELLIGENT ===")
print("Demarrage en mode AUTO")

# =====================================
# BOUCLE PRINCIPALE
# =====================================

try:
    while True:
        maintenant = ticks_ms()

        # 1. Gestion du bouton avec anti-rebond
        lecture_bouton = bouton.value()

        if lecture_bouton != etat_brut:
            etat_brut = lecture_bouton
            dernier_changement = maintenant

        if ticks_diff(maintenant, dernier_changement) >= 50:
            if etat_brut != etat_stable:
                etat_stable = etat_brut

                if etat_stable == 0:
                    mode_manuel = not mode_manuel

                    if mode_manuel:
                        print("MODE MANUEL")
                    else:
                        print("MODE AUTO")

        # 2. Lecture du PIR
        mouvement = pir.value() == 1

        if mouvement:
            dernier_mouvement = maintenant

        # 3. Lecture de la luminosite
        if ticks_diff(maintenant, derniere_mesure) >= 200:
            derniere_mesure = maintenant
            valeur_adc, luminosite = lire_luminosite()

            # Hysteresis pour eviter les oscillations
            if nuit and luminosite > SEUIL_NUIT + HYSTERESIS:
                nuit = False

            elif not nuit and luminosite < SEUIL_NUIT - HYSTERESIS:
                nuit = True

        # 4. Determiner l'intensite
        if mode_manuel:
            nouvelle_intensite = 100

        elif not nuit:
            nouvelle_intensite = 0

        else:
            mouvement_recent = (
                dernier_mouvement is not None
                and ticks_diff(
                    maintenant, dernier_mouvement
                ) < DUREE_MOUVEMENT
            )

            if mouvement_recent:
                nouvelle_intensite = 100
            else:
                nouvelle_intensite = 20

        # 5. Commander les sorties
        if nouvelle_intensite != intensite:
            intensite = nouvelle_intensite
            modifier_intensite(intensite)
            afficher_rgb(intensite > 0)

            print("Intensite :", intensite, "%")

        # 6. Actualiser l'OLED
        if ticks_diff(maintenant, dernier_oled) >= 400:
            dernier_oled = maintenant

            mode = "MANUEL" if mode_manuel else "AUTO"
            afficher_oled(mode, luminosite, intensite)

        # 7. Diagnostic dans le terminal
        if ticks_diff(maintenant, dernier_log) >= 1000:
            dernier_log = maintenant

            print(
                "ADC:", valeur_adc,
                "| Lumiere:", luminosite, "%",
                "| Nuit:", nuit,
                "| PIR:", int(mouvement),
                "| Lampe:", intensite, "%"
            )

        sleep_ms(10)

except KeyboardInterrupt:
    print("Programme arrete")

finally:
    modifier_intensite(0)
    afficher_rgb(False)
    led_blanche.deinit()
