from django import forms

from apps.reports.models import ClientWellbeing, InterventionReport


class InterventionReportForm(forms.ModelForm):
    service_went_normally = forms.TypedChoiceField(
        choices=[("true", "Oui"), ("false", "Non")],
        coerce=lambda value: value == "true",
        widget=forms.RadioSelect,
        label="La prestation s’est-elle passée normalement ?",
    )
    client_seemed_well = forms.ChoiceField(
        choices=[
            (ClientWellbeing.WELL, "Oui"),
            (ClientWellbeing.TO_MONITOR, "À surveiller"),
            (ClientWellbeing.NOT_WELL, "Non"),
        ],
        widget=forms.RadioSelect,
        label="La personne vous a-t-elle semblé en forme ?",
    )

    class Meta:
        model = InterventionReport
        fields = ["service_went_normally", "client_seemed_well", "comment"]
        labels = {
            "comment": "Commentaire à nous remonter ?",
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
