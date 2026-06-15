from django import forms
from django.contrib.auth.forms import AuthenticationForm, UserCreationForm
from django.contrib.auth.models import User


class WorkerAuthenticationForm(AuthenticationForm):
    username = forms.CharField(
        label="Email ou identifiant",
        widget=forms.TextInput(
            attrs={
                "autocomplete": "username",
                "inputmode": "email",
            },
        ),
    )

    error_messages = {
        "invalid_login": (
            "Identifiant ou mot de passe incorrect. Vérifiez les informations saisies."
        ),
        "inactive": "Ce compte est désactivé.",
    }

    def clean_username(self):
        username = self.cleaned_data["username"].strip()
        if "@" not in username:
            return username

        user = User.objects.filter(email__iexact=username).first()
        if user is None:
            return username
        return user.get_username()


class WorkerSignupForm(UserCreationForm):
    first_name = forms.CharField(label="Prénom", max_length=150)
    last_name = forms.CharField(label="Nom", max_length=150)
    email = forms.EmailField(label="Email")
    phone_number = forms.CharField(
        label="Téléphone",
        max_length=30,
        required=False,
    )

    class Meta:
        model = User
        fields = [
            "first_name",
            "last_name",
            "email",
            "phone_number",
            "password1",
            "password2",
        ]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["password1"].label = "Mot de passe"
        self.fields["password2"].label = "Confirmation du mot de passe"
        for field in self.fields.values():
            field.widget.attrs.setdefault("autocomplete", "off")
        self.fields["email"].widget.attrs["autocomplete"] = "email"
        self.fields["first_name"].widget.attrs["autocomplete"] = "given-name"
        self.fields["last_name"].widget.attrs["autocomplete"] = "family-name"
        self.fields["phone_number"].widget.attrs["autocomplete"] = "tel"

    def clean_email(self):
        email = self.cleaned_data["email"].strip().lower()
        if User.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError("Un compte existe déjà avec cet email.")
        return email

    def save(self, commit=True):
        user = super().save(commit=False)
        user.username = self.cleaned_data["email"]
        user.email = self.cleaned_data["email"]
        user.first_name = self.cleaned_data["first_name"]
        user.last_name = self.cleaned_data["last_name"]
        user.is_staff = False
        user.is_superuser = False
        if commit:
            user.save()
        return user
