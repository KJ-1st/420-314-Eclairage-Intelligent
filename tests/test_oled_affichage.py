
from machine import Pin, I2C
import ssd1306

# Broches provisoires du livrable 1
SDA_PIN = 11
SCL_PIN = 12

i2c = I2C(
    0,
    sda=Pin(SDA_PIN),
    scl=Pin(SCL_PIN),
    freq=100000
)

ecran = ssd1306.SSD1306_I2C(128, 32, i2c)

def afficher_etat(mode, luminosite, intensite):
    ecran.fill(0)

    ecran.text("MODE: " + mode, 0, 0)
    ecran.text("LUMIERE: " + str(luminosite) + "%", 0, 11)
    ecran.text("LAMPE: " + str(intensite) + "%", 0, 22)

    ecran.show()

# Valeurs simulees pour le test
afficher_etat("AUTO", 35, 100)
