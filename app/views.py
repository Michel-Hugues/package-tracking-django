from django.http import HttpResponse # type: ignore
from django.shortcuts import render, redirect, get_object_or_404 # type: ignore
from .models import Package, TrackingEvent
from .forms import PackageForm 
from .services import create_tracking, get_tracking_history


def home(request):
    if request.method == 'POST':
        # Création du formulaire
        form = PackageForm(request.POST)

        # 1. Vérification de la validité du formulaire Django
        if form.is_valid():

            # Récupération propre
            postal_code = form.cleaned_data['postal_code']
            tracking_number = form.cleaned_data['tracking_number']

            # Validation manuelle des données
            if not postal_code.isdigit() or len(postal_code) != 5:
                form.add_error('postal_code', 'Code postal invalide')
                return render(request, 'home.html', {'form': form})

            # 2. Appel (API) : On attrape les deux variables retournés dans services.py( Les données API et le transporteur)
            data_api, the_carrier = create_tracking(tracking_number, postal_code)
            print("RETOUR API : >>", data_api)


            # 3. Vérification du succès API
            # Si c'est un succès
            if data_api.get("meta", {}).get("code") == 200:

                # A. Sauvegarde en Pause
                package = form.save(commit=False)

                # B: Injection des infos API
                #.get() pour éviter un crash si la clé n'existe pas
                package.current_status = data_api["data"].get("delivery_status", "Inconnu")
                # Récupération du carrier_code détecté
                package.carrier_code = the_carrier

                # C. Sauvegarde définitive
                package.save()

                # Redirection succès : redirige  vers la page de détail du groupe que nous venons de créer
                return redirect('package-detail', package.id)
            
            # Si L'API renvoie une ereur (400, 404...)
            else:
                msg_erreur = data_api["meta"].get("message", "Erreur inconnue")
                form.add_error(None, f"Erreur API : {msg_erreur}")

    else : # Si c'est pas POST c'est GET
        form = PackageForm()

    return render(request, 'home.html',{'form':form}) 



def package_detail(request, package_id):
    # 1. Sécurité : On utilise get_object_or_404 pour éviter le crash si l'ID est faux
    package = get_object_or_404(Package, id=package_id)

    # 2.Appel API
    data_api = get_tracking_history(package.tracking_number , package.carrier_code)
    print("RETOUR API : >>", data_api)

    # 3. Vérification du succès API
    if data_api.get("meta", {}).get("code") == 200:

        # NETTOYAGE : On supprime les vieux événements de Ce colis avant d'ajouter les neufs
        # "trackingevent_set" est le nom magique que Django donne pour accéder aux enfants
        package.trackingevent_set.all().delete()

        # 4. On récupère la liste 
        # L'API renvoie une LISTE dans "data", pas un dictionnaire direct
        list_results = data_api.get("data", [])
        
        # On vérifie qu'il y a bien au moins un résultat dans la liste
        if list_results:
            # On prend le premier élément
            package_infos = list_results[0]

            # Maintenat on peut aller chercher le reste : la liste des evènements est dans ['data']['origin_info']['trackinfo']
            info_origin = package_infos.get("origin_info", {})

            # Si origin_info est None : liste vide
            if info_origin:
                list_of_events = info_origin.get("trackinfo", []) 
            else:
                list_of_events = []

            # 5.Boucle de création
            for event in list_of_events:
                # On crée une ligne dans la table TrackingEvent
                TrackingEvent.objects.create(
                    package = package, # On le lie au package qu'on vient de créer
                    # On utilise .get() partout pour éviter que ça plante s'il manque une info
                    date_time_of_event = event.get("checkpoint_date"),
                    # L'astuce du "or" : si c'est None, ça devient une chaîne vide ""
                    location = event.get("location") or "",
                    description = event.get("tracking_detail") or "",
                    event_status = event.get("checkpoint_delivery_status") or "Inconnu"
                )
        
        # 6. Envoi des données au template HTML
        # Ici je veux l'historique complet : TOUS les événements qui ont pour clé étrangère (package) notre colis actuel.
        # .order_by('-date_time_of_event') pour les trier du plus récent au plus ancien 
        tracking_events = TrackingEvent.objects.filter(package=package).order_by('-date_time_of_event')

    context = {
        'package': package,
        'tracking_events': tracking_events
    }

    return render(request, 'package_detail.html',context) 



def package_list(request):
    packages = Package.objects.all()
    return render(request, 'package_list.html',{'packages':packages})


