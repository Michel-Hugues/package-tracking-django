from django.db import models # type: ignore

 
# classe "Colis"
class Package(models.Model):
    tracking_number = models.CharField(max_length=50)
    postal_code = models.CharField(max_length=20)
    carrier_code = models.CharField(max_length=20, null=True, blank=True) # Champ pas obligatoire au moment de la création
    current_status = models.CharField(max_length=100, default="en_attente")
    date_of_creation = models.DateTimeField(auto_now_add=True) 
    date_of_last_update = models.DateTimeField(auto_now=True)
    """
    auto_now_add=True : Définit automatiquement la date/heure à la création - Non modifiable après création
    auto_now=True: Met à jour automatiquement à chaque sauvegarde - Parfait pour "dernière modification"
    
    """

    def __str__(self):
        return f"Colis N°{self.id}"


# classe "Historique"
class TrackingEvent(models.Model):
    package = models.ForeignKey(Package, null=True, on_delete=models.CASCADE) # on_delete=models.CASCADE = l'historique détruit en même temps que le colis
    date_time_of_event = models.DateTimeField()# fourni par l'API du transporteur
    location = models.CharField(max_length=100, null=True, blank=True)
    description = models.TextField(null=True, blank=True)
    event_status = models.CharField() 

    def __str__(self):
        return f"Historique >> {self.package}"
    
    




    
