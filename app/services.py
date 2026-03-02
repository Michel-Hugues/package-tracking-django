import os 
from dotenv import load_dotenv # pour charger les variables d'environnement
import requests

# Configuration pour récupérer la clé API 
load_dotenv() # charger les variables d'environnement

# Accès à la clé API()
API_KEY = os.getenv("TRACKING_API_KEY")

#if API_KEY:
#    print("DEBUG >> Api clé chargé avec succès")

# Utilisation de la clé API
def create_tracking(tracking_number, postal_code):
    """
    Détecte le transporteur puis crée le suivi du colis.
    """
    # On supprime tous les espaces du numéro
    tracking_number = tracking_number.replace(" ","").strip()

    headers = {
        "Content-Type": "application/json",
        "Tracking-Api-Key": API_KEY,
    }
    
    #=======================================
    # Etape 1 : LA DETECTION DU TRANSPORTEUR 
    #=======================================
    url_detect = "https://api.trackingmore.com/v4//couriers/detect"
    body_detect = {
        "tracking_number": tracking_number
    }
    
    # On interroge l'API
    response_detect = requests.post(url_detect, headers=headers, json=body_detect).json() 

    # Si l'API ne trouve aucun transporteur , on arrête tout et renvoie l'erreur à la vue
    if response_detect["meta"]["code"] != 200:
        return response_detect
    
    # Si L'API trouve le transporteur(liste de transporteurs possibles)
    # On prend le code du 1er transporteur de la liste [0]
    carrier_detected = response_detect["data"][0]["courier_code"]
    # Debug
    print(f"Transporteur détecté : {carrier_detected}")


    #=======================================
    # Etape 2 : LA CRÉATION 
    #=======================================
    url_create = "https://api.trackingmore.com/v4/trackings/create"
    body_create = {
        "tracking_number": tracking_number,
        "courier_code": carrier_detected, # ce qu'on vient de trouver
    }
    # On ajoute le code postal au dictionnaire UNIQUEMENT s'il existe (s'il n'est pas vide)
    if postal_code: # (Si le code postal n'est pas vide)
        body_create["tracking_postal_code"] = postal_code

    # Requête de création finale
    response_create = requests.post(url_create, headers=headers, json=body_create).json()
    return response_create, carrier_detected



# Puisque la création ne nous donne pas l'historique complet , on crée une fonction pour lire l'historique
def get_tracking_history(tracking_number, carrier_code):
    """
    Va chercher l'historique d'un colis déjà crée chez TrackingMore
    """
    # URL pour lire les données avec paramètres directement dans le lien
    url_get = f"https://api.trackingmore.com/v4/trackings/get?tracking_numbers={tracking_number}&courier_code={carrier_code}"
    headers = {
        "Content-Type": "application/json",
        "Tracking-Api-Key": API_KEY,
    }

    # Requête de récupération de l'historique
    response_get = requests.get(url_get, headers=headers).json()
    return response_get

