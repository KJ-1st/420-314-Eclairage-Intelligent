
from machine import Pin, ADC, PWM, I2C
from time import ticks_ms, ticks_diff, sleep_ms

from logique import BoutonAntiRebond


# ==========================================
# 1. CONFIGURATION DES BROCHES
# ==========================================

PIN_LUMINOSITE = 4       # A3 / GPIO4
PIN_PIR = 2              # A1 / GPIO2
PIN_LED_BLANCHE = 5      # D2 / GPIO5
PIN_RGB_VERTE = 6        # D3 / GPIO6
PIN_BOUTON = 21          # D10 / GPIO21
PIN_SDA = 11             # A4 / GPIO11
PIN_SCL = 12             # A5 / GPIO12
PIN_POTENTIOMETRE = 1    # A0 / GPIO1


# ==========================================
# 2. PARAMETRES DU SYSTEME
# ==========================================

# Mouvement detecte pendant 1 seconde
DELAI_ACTIVATION_PIR = 1000

# Extinction 0.5 seconde apres le retour a 0
DELAI_EXTINCTION_PIR = 500

DELAI_BOUTON = 50

INTERVALLE_LUMIERE = 100
INTERVALLE_POT = 50
INTERVALLE_OLED = 400
INTERVALLE_LOG = 2000

# Configuration des composants
RGB_ACTIVE_LOW = False
LDR_INVERSE = False
POT_INVERSE = False


# ==========================================
# 3. INITIALISATION DES COMPOSANTS
# ==========================================

# Capteur de luminosite
capteur_lumiere = ADC(
    Pin(PIN_LUMINOSITE)
)
capteur_lumiere.atten(ADC.ATTN_11DB)

# Capteur PIR sur A1
pir = Pin(
    PIN_PIR,
    Pin.IN
)

# Bouton AUTO / MANUEL
bouton = Pin(
    PIN_BOUTON,
    Pin.IN,
    Pin.PULL_UP
)

# DEL blanche PWM
led_blanche = PWM(
    Pin(PIN_LED_BLANCHE),
    freq=1000
)

# DEL RGB verte
led_rgb = Pin(
    PIN_RGB_VERTE,
    Pin.OUT
)

# Potentiometre sur A0
potentiometre_adc = ADC(
    Pin(PIN_POTENTIOMETRE)
)
potentiometre_adc.atten(ADC.ATTN_11DB)


# ==========================================
# 4. FONCTIONS DES COMPOSANTS
# ==========================================

def lire_luminosite():
    valeur = capteur_lumiere.read_u16()

    pourcentage = int(
        valeur * 100 / 65535
    )

    if LDR_INVERSE:
        pourcentage = 100 - pourcentage

    pourcentage = max(
        0,
        min(100, pourcentage)
    )

    return valeur, pourcentage


def lire_potentiometre():
    valeur = potentiometre_adc.read_u16()

    pourcentage = int(
        valeur * 100 / 65535
    )

    if POT_INVERSE:
        pourcentage = 100 - pourcentage

    pourcentage = max(
        0,
        min(100, pourcentage)
    )

    return valeur, pourcentage


def intensite_selon_luminosite(luminosite):
    """
    Conditions du mode AUTO :

    0 a 5 %   -> lampe a 20 %
    6 a 9 %   -> lampe a 40 %
    10 a 15 % -> lampe a 60 %
    16 a 19 % -> lampe a 80 %
    20 % +    -> lampe eteinte

    Cette fonction s'applique seulement
    lorsqu'une presence est confirmee.
    """

    if luminosite >= 20:
        return 0

    elif luminosite <= 5:
        return 20

    elif luminosite < 10:
        return 40

    elif luminosite <= 15:
        return 60

    else:
        return 80


def modifier_intensite(pourcentage):
    """
    Controle la DEL blanche avec PWM.
    """

    pourcentage = max(
        0,
        min(100, int(pourcentage))
    )

    duty = int(
        pourcentage * 65535 / 100
    )

    led_blanche.duty_u16(duty)


def commander_rgb(actif):
    """
    RGB verte allumee en mode AUTO.
    RGB verte eteinte en mode MANUEL.
    """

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

    print(
        "Adresses I2C :",
        [hex(a) for a in adresses]
    )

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

        ecran.text(
            "MODE: " + mode,
            0,
            0
        )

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

# Demarrage automatique
mode_manuel = False

# Lecture initiale des capteurs
valeur_adc, luminosite = (
    lire_luminosite()
)

valeur_pot_brute, potentiometre = (
    lire_potentiometre()
)

# Etat du detecteur PIR
ancien_etat_pir = pir.value()

# Presence confirmee apres temporisation
presence_confirmee = False

# Compteurs de detection et d'absence
debut_signal_haut = None
debut_signal_bas = None

intensite = -1

maintenant = ticks_ms()

if ancien_etat_pir == 1:
    debut_signal_haut = maintenant
else:
    debut_signal_bas = maintenant

# Anti-rebond du bouton
bouton_antirebond = BoutonAntiRebond(
    ticks_diff,
    DELAI_BOUTON
)

bouton_antirebond.nouvel_appui(
    bouton.value(),
    maintenant
)

# Temporisations non bloquantes
derniere_lecture_lumiere = maintenant
derniere_lecture_pot = maintenant
dernier_affichage = maintenant
dernier_log = maintenant

# Initialisation des sorties
modifier_intensite(0)

# RGB verte allumee au demarrage en AUTO
commander_rgb(True)

print("================================")
print("   LAMPADAIRE INTELLIGENT")
print("================================")
print("VERSION : PIR + NOUVEAUX SEUILS")
print("Mode initial : AUTOMATIQUE")
print("PIR : A1 / GPIO2")
print("Activation PIR : 1 seconde")
print("Extinction PIR : 0.5 seconde")


# ==========================================
# 7. BOUCLE PRINCIPALE
# ==========================================

try:
    while True:

        maintenant = ticks_ms()

        # ----------------------------------
        # A. GESTION DU BOUTON
        # ----------------------------------

        if bouton_antirebond.nouvel_appui(
            bouton.value(),
            maintenant
        ):

            mode_manuel = not mode_manuel

            # Indicateur RGB vert
            commander_rgb(not mode_manuel)

            if mode_manuel:
                print("MODE MANUEL")
                print("Controle avec potentiometre")

            else:
                print("MODE AUTOMATIQUE")
                print("Controle avec PIR et luminosite")


        # ----------------------------------
        # B. LECTURE RAPIDE DU PIR
        # ----------------------------------

        etat_pir = pir.value()

        if etat_pir != ancien_etat_pir:

            if etat_pir == 1:
                print("PIR : MOUVEMENT DETECTE")

            else:
                print("PIR : PLUS DE MOUVEMENT")

            ancien_etat_pir = etat_pir


        # ----------------------------------
        # C. CONFIRMATION DU MOUVEMENT
        # ----------------------------------

        if etat_pir == 1:

            # Annule la temporisation d'extinction
            debut_signal_bas = None

            # Commence la detection
            if debut_signal_haut is None:
                debut_signal_haut = maintenant

            if not presence_confirmee:

                duree_detection = ticks_diff(
                    maintenant,
                    debut_signal_haut
                )

                if duree_detection >= DELAI_ACTIVATION_PIR:

                    presence_confirmee = True

                    print(
                        ">>> PRESENCE CONFIRMEE"
                    )


        # ----------------------------------
        # D. GESTION DE L'ABSENCE
        # ----------------------------------

        else:

            # Reinitialise le compteur d'activation
            debut_signal_haut = None

            # Commence le compteur d'extinction
            if debut_signal_bas is None:
                debut_signal_bas = maintenant

            if presence_confirmee:

                duree_absence = ticks_diff(
                    maintenant,
                    debut_signal_bas
                )

                if duree_absence >= DELAI_EXTINCTION_PIR:

                    presence_confirmee = False

                    print(
                        ">>> ABSENCE CONFIRMEE"
                    )


        # ----------------------------------
        # E. LECTURE DE LA LUMINOSITE
        # ----------------------------------

        if ticks_diff(
            maintenant,
            derniere_lecture_lumiere
        ) >= INTERVALLE_LUMIERE:

            derniere_lecture_lumiere = maintenant

            valeur_adc, luminosite = (
                lire_luminosite()
            )


        # ----------------------------------
        # F. LECTURE DU POTENTIOMETRE
        # ----------------------------------

        if ticks_diff(
            maintenant,
            derniere_lecture_pot
        ) >= INTERVALLE_POT:

            derniere_lecture_pot = maintenant

            valeur_pot_brute, potentiometre = (
                lire_potentiometre()
            )


        # ----------------------------------
        # G. CALCUL DE L'INTENSITE
        # ----------------------------------

        if mode_manuel:

            # MODE MANUEL
            # Le potentiometre controle la lampe.
            nouvelle_intensite = potentiometre

        else:

            # MODE AUTO
            if not presence_confirmee:

                # Aucun mouvement confirme
                nouvelle_intensite = 0

            else:

                # Mouvement confirme :
                # appliquer les nouveaux seuils.
                nouvelle_intensite = (
                    intensite_selon_luminosite(
                        luminosite
                    )
                )


        # ----------------------------------
        # H. COMMANDE DE LA DEL BLANCHE
        # ----------------------------------

        if nouvelle_intensite != intensite:

            intensite = nouvelle_intensite

            modifier_intensite(intensite)

            print(
                ">>> LAMPE :",
                intensite,
                "%"
            )


        # ----------------------------------
        # I. AFFICHAGE OLED
        # ----------------------------------

        if ticks_diff(
            maintenant,
            dernier_affichage
        ) >= INTERVALLE_OLED:

            dernier_affichage = maintenant

            mode = (
                "MANUEL" if mode_manuel else "AUTO"
            )

            afficher_oled(
                mode,
                luminosite,
                intensite
            )


        # ----------------------------------
        # J. DIAGNOSTIC TERMINAL
        # ----------------------------------

        if ticks_diff(
            maintenant,
            dernier_log
        ) >= INTERVALLE_LOG:

            dernier_log = maintenant

            print(
                "Lumiere:", luminosite, "%",
                "| PIR:", etat_pir,
                "| Presence:", int(presence_confirmee),
                "| Mode:",
                "MANUEL" if mode_manuel else "AUTO",
                "| Pot:", potentiometre, "%",
                "| Lampe:", intensite, "%"
            )


        # Pause courte pour liberer le CPU
        sleep_ms(10)


except KeyboardInterrupt:
    print("Programme arrete")


finally:
    # Eteindre les DEL
    modifier_intensite(0)
    commander_rgb(False)
    led_blanche.deinit()