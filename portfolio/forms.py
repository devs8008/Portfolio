from django import forms

from .models import ContactMessage


class ContactForm(forms.ModelForm):
    # Honeypot field: real users leave this blank.
    website = forms.CharField(required=False, widget=forms.TextInput(attrs={"tabindex": "-1", "autocomplete": "off"}))

    class Meta:
        model = ContactMessage
        fields = ["name", "email", "subject", "message"]
        widgets = {
            "name": forms.TextInput(attrs={"placeholder": "Your name", "autocomplete": "name"}),
            "email": forms.EmailInput(attrs={"placeholder": "you@example.com", "autocomplete": "email"}),
            "subject": forms.TextInput(attrs={"placeholder": "Backend role or project inquiry"}),
            "message": forms.Textarea(
                attrs={"rows": 4, "placeholder": "Share the project scope, role, or timeline."}
            ),
        }

    def clean_website(self):
        value = self.cleaned_data.get("website", "")
        if value:
            raise forms.ValidationError("Bot submission detected.")
        return value
