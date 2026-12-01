
from logique import est_nuit, calculer_intensite

print("=== TESTS DU LAMPADAIRE ===")

# Mode automatique : jour
assert calculer_intensite(False, False, False) == 0
print("OK : jour = 0%")

# Mode automatique : nuit sans mouvement
assert calculer_intensite(False, True, False) == 20
print("OK : nuit sans mouvement = 20%")

# Mode automatique : nuit avec mouvement
assert calculer_intensite(False, True, True) == 100
print("OK : nuit avec mouvement = 100%")

# Mode manuel
assert calculer_intensite(True, False, False) == 100
print("OK : mode manuel = 100%")

# Verification de l'hysteresis
assert est_nuit(30, False) is True
assert est_nuit(42, True) is True
assert est_nuit(50, True) is False
print("OK : seuil de luminosite et hysteresis")

print("=== TOUS LES TESTS SONT REUSSIS ===")