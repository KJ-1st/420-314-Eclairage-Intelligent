
from machine import Pin, ADC, PWM, I2C
from time import ticks_ms, ticks_diff, sleep_ms

from logique import est_nuit, calculer_intensite


# ==========================================
# 1. CONFIGURATION DES BROCHES
# ==========================================

PIN_LUMINOSITE = 4    # A3
PIN_PIR = 10          # D7
PIN_LED_BLANCHE = 5   # D2
PIN_RGB_VERTE = 6     # D3
PIN_BOUTON = 21       # D10
PIN_SDA = 11          # A4
PIN_SCL = 12          # A5


# ==========================================
# 2. PARAMETRES DU SYSTEME
# ==========================================

SEUIL_NUIT = 40
HYSTERESIS = 5

DUREE_MOUVEMENT = 5000   # 5 secondes
DELAI_BOUTON = 50        # Anti-rebond

RGB_ACTIVE_LOW = False
LDR_INVERSE = False


# ==========================================
# 3. INITIALISATION DES COMPOSANTS
# ==========================================

capteur_lumiere = ADC(Pin(PIN_LUMINOSITE))
capteur_lumiere.atten(ADC.ATTN_11DB)

pir = Pin(PIN_PIR, Pin.IN)

bouton = Pin(
    PIN_BOUTON,
    Pin.IN,
    Pin.PULL_UP
)

led_blanche = PWM(
    Pin(PIN_LED_BLANCHE),
    freq=1000
)

led_rgb = Pin(PIN_RGB_VERTE, Pin.OUT)


# ==========================================
# 4. FONCTIONS DES COMPOSANTS
# ==========================================

def lire_luminosite():
    valeur = capteur_lumiere.read_u16()

    pourcentage = int(valeur * 100 / 65535)

    if LDR_INVERSE:
        pourcentage = 100 - pourcentage

    return valeur, pourcentage


def modifier_intensite(pourcentage):
    pourcentage = max(0, min(100, pourcentage))

    duty = int(pourcentage * 65535 / 100)

    led_blanche.duty_u16(duty)


def commander_rgb(actif):
    if RGB_ACTIVE_LOW:
        led_rgb.value(0 if actif else 1)
    else:
        led_rgb.value(1 if actif else 0)


# ==========================================
# 5. INITIALISATION DE L'ECRAN OLED
# ==========================================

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

    if 0x3C in adresses:
        adresse_oled = 0x3C
    elif 0x3D in adresses:
        adresse_oled = 0x3D
    else:
        adresse_oled = None

    if adresse_oled is not None:
        ecran = ssd1306.SSD1306_I2C(
            128,
            32,
            i2c,
            addr=adresse_oled
        )

        print("OLED initialise")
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

        ecran.text(
            "LUMIERE: {}%".format(luminosite),
            0,
            11
        )

        ecran.text(
            "LAMPE: {}%".format(intensite),
            0,
            22
        )

        ecran.show()

    except Exception as erreur:
        print("Erreur OLED :", erreur)
        ecran = None


# ==========================================
# 6. VARIABLES DU SYSTEME
# ==========================================

mode_manuel = False

valeur_adc, luminosite = lire_luminosite()

nuit = luminosite < SEUIL_NUIT

dernier_mouvement = None
intensite = -1

etat_brut_bouton = bouton.value()
etat_stable_bouton = etat_brut_bouton

maintenant = ticks_ms()

dernier_changement_bouton = maintenant
derniere_lecture_lumiere = maintenant
dernier_affichage = maintenant
dernier_log = maintenant

print("================================")
print("   LAMPADAIRE INTELLIGENT")
print("================================")
print("Mode initial : AUTOMATIQUE")


# ==========================================
# 7. BOUCLE PRINCIPALE
# ==========================================

try:
    while True:

        maintenant = ticks_ms()

        # ----------------------------------
        # A. GESTION DU BOUTON
        # ----------------------------------

        lecture_bouton = bouton.value()

        if lecture_bouton != etat_brut_bouton:
            etat_brut_bouton = lecture_bouton
            dernier_changement_bouton = maintenant

        if ticks_diff(
            maintenant,
            dernier_changement_bouton
        ) >= DELAI_BOUTON:

            if etat_brut_bouton != etat_stable_bouton:
                etat_stable_bouton = etat_brut_bouton

                if etat_stable_bouton == 0:
                    mode_manuel = not mode_manuel

                    if mode_manuel:
                        print("MODE MANUEL")
                    else:
                        print("MODE AUTOMATIQUE")

        # ----------------------------------
        # B. DETECTION DE MOUVEMENT
        # ----------------------------------

        mouvement = pir.value() == 1

        if mouvement:
            dernier_mouvement = maintenant

        mouvement_recent = (
            dernier_mouvement is not None
            and ticks_diff(
                maintenant,
                dernier_mouvement
            ) < DUREE_MOUVEMENT
        )

        # ----------------------------------
        # C. LECTURE DE LA LUMINOSITE
        # ----------------------------------

        if ticks_diff(
            maintenant,
            derniere_lecture_lumiere
        ) >= 200:

            derniere_lecture_lumiere = maintenant

            valeur_adc, luminosite = lire_luminosite()

            nuit = est_nuit(
                luminosite,
                nuit,
                SEUIL_NUIT,
                HYSTERESIS
            )

        # ----------------------------------
        # D. CALCUL DE L'INTENSITE
        # ----------------------------------

        nouvelle_intensite = calculer_intensite(
            mode_manuel,
            nuit,
            mouvement_recent
        )

        # ----------------------------------
        # E. COMMANDE DES DEL
        # ----------------------------------

        if nouvelle_intensite != intensite:
            intensite = nouvelle_intensite

            modifier_intensite(intensite)

            commander_rgb(intensite > 0)

            print("Lampe :", intensite, "%")

        # ----------------------------------
        # F. AFFICHAGE OLED
        # ----------------------------------

        if ticks_diff(
            maintenant,
            dernier_affichage
        ) >= 400:

            dernier_affichage = maintenant

            mode = "MANUEL" if mode_manuel else "AUTO"

            afficher_oled(
                mode,
                luminosite,
                intensite
            )

        # ----------------------------------
        # G. DIAGNOSTIC TERMINAL
        # ----------------------------------

        if ticks_diff(
            maintenant,
            dernier_log
        ) >= 1000:

            dernier_log = maintenant

            print(
                "Lumiere:", luminosite, "%",
                "| Nuit:", nuit,
                "| PIR:", int(mouvement),
                "| Mode:",
                "MANUEL" if mode_manuel else "AUTO",
                "| Lampe:", intensite, "%"
            )

        # Petite pause pour liberer le CPU
        sleep_ms(10)


except KeyboardInterrupt:
    print("Programme arrete")

finally:
    modifier_intensite(0)
    commander_rgb(False)
    led_blanche.deinit()
