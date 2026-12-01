
from logique import (
    calculer_intensite,
    mouvement_recent,
    BoutonAntiRebond
)

# Equivalent de ticks_diff pour les tests sur Mac
def ecart_ms(maintenant, precedent):
    return maintenant - precedent


print("=== TESTS DES TEMPORISATIONS ===")

# TEST 1 : Mouvement detecte
dernier = None

dernier, actif = mouvement_recent(
    True, dernier, 0, ecart_ms
)

assert actif is True
assert calculer_intensite(False, True, actif) == 100
print("OK : mouvement = lampe a 100%")


# TEST 2 : 4 secondes apres le mouvement
dernier, actif = mouvement_recent(
    False, dernier, 4000, ecart_ms
)

assert actif is True
print("OK : lampe maintenue apres 4 secondes")


# TEST 3 : 5 secondes sans mouvement
dernier, actif = mouvement_recent(
    False, dernier, 5000, ecart_ms
)

assert actif is False
assert calculer_intensite(False, True, actif) == 20
print("OK : retour automatique a 20%")


# TEST 4 : Nouveau mouvement
dernier, actif = mouvement_recent(
    True, dernier, 6000, ecart_ms
)

assert actif is True
assert calculer_intensite(False, True, actif) == 100
print("OK : nouvelle detection = 100%")


# TEST 5 : Anti-rebond du bouton
bouton = BoutonAntiRebond(ecart_ms, 50)

# Bouton relache au demarrage
assert bouton.nouvel_appui(1, 0) is False

# Premier contact, puis rebond
assert bouton.nouvel_appui(0, 1000) is False
assert bouton.nouvel_appui(1, 1020) is False
assert bouton.nouvel_appui(0, 1030) is False

# Seulement 49 ms de stabilite
assert bouton.nouvel_appui(0, 1079) is False

# Apres 50 ms, un seul appui est valide
assert bouton.nouvel_appui(0, 1080) is True
assert bouton.nouvel_appui(0, 1300) is False

print("OK : anti-rebond du bouton")


# TEST 6 : Deuxieme appui
assert bouton.nouvel_appui(1, 1500) is False
assert bouton.nouvel_appui(1, 1550) is False

assert bouton.nouvel_appui(0, 1600) is False
assert bouton.nouvel_appui(0, 1650) is True

print("OK : deux appuis distincts")

print("=== TOUS LES TESTS TEMPORELS SONT REUSSIS ===")
