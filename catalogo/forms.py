import re

from django import forms

from .models import Aerolinea, Vuelo


class VueloForm(forms.ModelForm):
    class Meta:
        model = Vuelo
        fields = [
            "aerolinea", "codigo_vuelo", "origen", "destino", "fecha_salida",
            "descripcion", "tarifa", "cupos_disponibles", "estado", "imagen", "activo",
        ]
        widgets = {
            "aerolinea": forms.Select(attrs={"class": "form-select"}),
            "codigo_vuelo": forms.TextInput(attrs={"class": "form-control", "placeholder": "LA800"}),
            "origen": forms.TextInput(attrs={"class": "form-control"}),
            "destino": forms.TextInput(attrs={"class": "form-control"}),
            "fecha_salida": forms.DateTimeInput(
                attrs={"class": "form-control", "type": "datetime-local"},
                format="%Y-%m-%dT%H:%M",
            ),
            "descripcion": forms.Textarea(attrs={"class": "form-control", "rows": 3}),
            "tarifa": forms.NumberInput(attrs={"class": "form-control", "min": 1}),
            "cupos_disponibles": forms.NumberInput(attrs={"class": "form-control", "min": 0}),
            "estado": forms.Select(attrs={"class": "form-select"}),
            "imagen": forms.ClearableFileInput(attrs={"class": "form-control"}),
            "activo": forms.CheckboxInput(attrs={"class": "form-check-input"}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["fecha_salida"].input_formats = ["%Y-%m-%dT%H:%M", "%Y-%m-%d %H:%M"]
        self.fields["aerolinea"].queryset = self.fields["aerolinea"].queryset.filter(activa=True)

    def clean_codigo_vuelo(self):
        codigo = self.cleaned_data["codigo_vuelo"].strip().upper()
        existe = Vuelo.objects.filter(codigo_vuelo__iexact=codigo)
        if self.instance.pk:
            existe = existe.exclude(pk=self.instance.pk)
        if existe.exists():
            raise forms.ValidationError("Ya existe un vuelo con ese código.")
        return codigo

    def clean_tarifa(self):
        tarifa = self.cleaned_data["tarifa"]
        if tarifa is None or tarifa <= 0:
            raise forms.ValidationError("La tarifa debe ser mayor a 0.")
        return tarifa

    def clean_cupos_disponibles(self):
        cupos = self.cleaned_data["cupos_disponibles"]
        if cupos is None or cupos < 0:
            raise forms.ValidationError("Los cupos no pueden ser negativos.")
        return cupos


class AerolineaForm(forms.ModelForm):
    class Meta:
        model = Aerolinea
        fields = ["nombre", "codigo_iata", "pais_origen", "sitio_web", "activa"]
        widgets = {
            "nombre": forms.TextInput(attrs={"class": "form-control"}),
            "codigo_iata": forms.TextInput(attrs={"class": "form-control", "placeholder": "LA", "maxlength": 3}),
            "pais_origen": forms.TextInput(attrs={"class": "form-control"}),
            "sitio_web": forms.URLInput(attrs={"class": "form-control", "placeholder": "https://"}),
            "activa": forms.CheckboxInput(attrs={"class": "form-check-input"}),
        }

    def clean_nombre(self):
        nombre = " ".join(self.cleaned_data["nombre"].split())  # colapsa espacios
        if len(nombre) < 3:
            raise forms.ValidationError("El nombre debe tener al menos 3 caracteres.")
        existe = Aerolinea.objects.filter(nombre__iexact=nombre)
        if self.instance.pk:
            existe = existe.exclude(pk=self.instance.pk)
        if existe.exists():
            raise forms.ValidationError("Ya existe una aerolínea con ese nombre.")
        return nombre

    def clean_codigo_iata(self):
        codigo = self.cleaned_data["codigo_iata"].strip().upper()
        if not re.fullmatch(r"[A-Z0-9]{2,3}", codigo):
            raise forms.ValidationError("El código IATA debe tener 2 o 3 letras o números.")
        existe = Aerolinea.objects.filter(codigo_iata=codigo)
        if self.instance.pk:
            existe = existe.exclude(pk=self.instance.pk)
        if existe.exists():
            raise forms.ValidationError("Ya existe una aerolínea con ese código IATA.")
        return codigo
