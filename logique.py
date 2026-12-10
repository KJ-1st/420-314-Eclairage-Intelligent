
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



def calculer_intensite(
    mode_manuel,
    nuit,
    mouvement_recent,
    potentiometre=100
):
    if mode_manuel:
        # Le potentiometre controle la DEL
        return max(0, min(100, int(potentiometre)))

    if not nuit:
        return 0

    if mouvement_recent:
        return 100

    return 20


# =====================================
# GESTION DU TEMPS POUR LE PIR
# =====================================

def mouvement_recent(
    pir_actif,
    dernier_mouvement,
    maintenant,
    ecart_ms,
    duree_ms=5000
):
    # Tant que le PIR est actif, on
    # renouvelle le temps de detection.
    if pir_actif:
        dernier_mouvement = maintenant

    actif = (
        dernier_mouvement is not None
        and 0 <= ecart_ms(
            maintenant, dernier_mouvement
        ) < duree_ms
    )

    return dernier_mouvement, actif


# =====================================
# ANTI-REBOND DU BOUTON
# =====================================

class BoutonAntiRebond:

    def __init__(self, ecart_ms, delai_ms=50):
        self.ecart_ms = ecart_ms
        self.delai_ms = delai_ms

        self.etat_brut = None
        self.etat_stable = None
        self.dernier_changement = 0

    def nouvel_appui(self, etat, maintenant):

        # Initialisation sans declencher d'appui
        if self.etat_brut is None:
            self.etat_brut = etat
            self.etat_stable = etat
            self.dernier_changement = maintenant
            return False

        # Detecter un changement electrique
        if etat != self.etat_brut:
            self.etat_brut = etat
            self.dernier_changement = maintenant

        # Attendre la stabilisation du signal
        if (
            self.etat_brut != self.etat_stable
            and self.ecart_ms(
                maintenant,
                self.dernier_changement
            ) >= self.delai_ms
        ):
            self.etat_stable = self.etat_brut

            # PULL_UP : 0 = bouton appuye
            return self.etat_stable == 0

        return False


def intensite_selon_luminosite(luminosite):
    """Retourne une intensite par paliers de 20 %."""

    if luminosite <= 20:
        return 20
    elif luminosite <= 40:
        return 40
    elif luminosite <= 60:
        return 60
    elif luminosite <= 80:
        return 80
    else:
        return 100
