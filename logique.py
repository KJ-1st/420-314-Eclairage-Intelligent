
# logique.py
# Logique du lampadaire intelligent
# Aucun materiel necessaire pour tester

def est_nuit(luminosite, nuit_actuelle,
             seuil=40, hysteresis=5):

    if nuit_actuelle:
        if luminosite > seuil + hysteresis:
            return False
    else:
        if luminosite < seuil - hysteresis:
            return True

    return nuit_actuelle


def calculer_intensite(mode_manuel, nuit,
                       mouvement_recent):

    if mode_manuel:
        return 100

    if not nuit:
        return 0

    if mouvement_recent:
        return 100

    return 20