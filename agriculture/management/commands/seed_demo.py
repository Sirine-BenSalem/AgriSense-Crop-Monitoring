from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from agriculture.models import FarmProfile, FieldPlot
class Command(BaseCommand):
    help = "Crée un compte de démonstration, une ferme et trois parcelles."
    def handle(self, *args, **kwargs):
        User = get_user_model()
        user, created = User.objects.get_or_create(username="farmer", defaults={"email":"farmer@example.com"})
        if created: user.set_password("Farmer123!"); user.save()
        farm, _ = FarmProfile.objects.get_or_create(owner=user, name="Ferme Démo", defaults={"location":"Tunis, Tunisie","size_hectares":12,"crop_type":"Tomate"})
        for name, variety in [("Parcelle Nord","Tomate cerise"),("Parcelle Sud","Tomate ronde"),("Parcelle Est","Poivron")]:
            FieldPlot.objects.get_or_create(farm=farm, name=name, defaults={"crop_variety":variety,"area_hectares":2})
        self.stdout.write(self.style.SUCCESS("Compte farmer / Farmer123! prêt. Changez le mot de passe en production."))
