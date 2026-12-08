
from logique import est_nuit, calculer_intensite

print("=== TESTS DU LAMPADAIRE ===")

# ==========================================
# 1. MODE AUTOMATIQUE
# ==========================================

# Jour : lampe eteinte
assert calculer_intensite(False, False, False) == 0
print("OK : jour = 0%")

# Nuit sans mouvement : luminosite faible
assert calculer_intensite(False, True, False) == 20
print("OK : nuit sans mouvement = 20%")

# Nuit avec mouvement : luminosite maximale
assert calculer_intensite(False, True, True) == 100
print("OK : nuit avec mouvement = 100%")


# ==========================================
# 2. MODE MANUEL
# ==========================================

print("=== TEST DU POTENTIOMETRE ===")

# Le potentiometre controle l'intensite
assert calculer_intensite(True, False, False, 0) == 0
assert calculer_intensite(True, False, False, 25) == 25
assert calculer_intensite(True, False, False, 50) == 50
assert calculer_intensite(True, False, False, 75) == 75
assert calculer_intensite(True, False, False, 100) == 100

print("OK : intensite manuelle de 0 a 100%")


# ==========================================
# 3. PRIORITE DU MODE MANUEL
# ==========================================

# Le potentiometre est ignore en AUTO
assert calculer_intensite(False, False, False, 80) == 0
assert calculer_intensite(False, True, False, 80) == 20
assert calculer_intensite(False, True, True, 80) == 100

print("OK : potentiometre ignore en mode AUTO")

# En MANUEL, la luminosite et le PIR
# ne doivent pas modifier l'intensite
assert calculer_intensite(True, False, False, 50) == 50
assert calculer_intensite(True, True, True, 50) == 50

print("OK : priorite du mode MANUEL")


# ==========================================
# 4. VALEURS HORS LIMITES
# ==========================================

assert calculer_intensite(True, False, False, -10) == 0
assert calculer_intensite(True, False, False, 120) == 100

print("OK : valeurs limitees entre 0 et 100%")


# ==========================================
# 5. SEUIL JOUR / NUIT
# ==========================================

assert est_nuit(30, False) is True
assert est_nuit(42, True) is True
assert est_nuit(50, True) is False

print("OK : seuil de luminosite et hysteresis")


# ==========================================
# RESULTAT FINAL
# ==========================================

print("=== TOUS LES TESTS SONT REUSSIS ===")
