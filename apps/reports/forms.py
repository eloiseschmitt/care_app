from django import forms

from apps.reports.models import InterventionReport


class InterventionReportForm(forms.ModelForm):
    service_done = forms.TypedChoiceField(
        choices=[("true", "Oui"), ("false", "Non")],
        coerce=lambda value: value == "true",
        widget=forms.RadioSelect,
        label="Prestation effectuée normalement ?",
    )
    client_well = forms.TypedChoiceField(
        choices=[("true", "Oui"), ("false", "Non")],
        coerce=lambda value: value == "true",
        widget=forms.RadioSelect,
        label="La personne va bien ?",
    )

    class Meta:
        model = InterventionReport
        fields = ["service_done", "client_well", "comment"]
        labels = {
            "comment": "Commentaire",
        }
        help_texts = {
            "comment": "Ajoutez uniquement les informations utiles au suivi.",
        }
        widgets = {
            "comment": forms.Textarea(
                attrs={
                    "rows": 4,
                    "placeholder": "Ex. prestation décalée, point à surveiller...",
                },
            ),
        }
