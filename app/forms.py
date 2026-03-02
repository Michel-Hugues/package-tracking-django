from django.forms import ModelForm # type: ignore
from .models import Package

class PackageForm(ModelForm):
    class Meta:
        model = Package
        fields =  "__all__"# type: ignore
        exclude = ('carrier_code', 'current_status')

