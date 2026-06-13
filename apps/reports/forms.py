from django import forms

from apps.reports.models import ClientWellbeing, InterventionReport


class InterventionReportForm(forms.ModelForm):
    service_went_normally = forms.TypedChoiceField(
        choices=[("true", "Oui"), ("false", "Non")],
        coerce=lambda value: value == "true",
        widget=forms.RadioSelect,
        label="Prestation effectuée normalement ?",
    )
    client_seemed_well = forms.ChoiceField(
        choices=ClientWellbeing.choices,
        widget=forms.RadioSelect,
        label="Comment va la personne ?",
    )

    class Meta:
        model = InterventionReport
        fields = ["service_went_normally", "client_seemed_well", "comment"]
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
