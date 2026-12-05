from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User

from .models import Report


class SignUpForm(UserCreationForm):
    email = forms.EmailField(required=False)

    class Meta(UserCreationForm.Meta):
        model = User
        fields = ("username", "email")


class ReportForm(forms.ModelForm):
    class Meta:
        model = Report
        fields = ("title", "description", "location", "item_date", "photo")
        widgets = {
            "description": forms.Textarea(attrs={"rows": 5}),
            "item_date": forms.DateInput(attrs={"type": "date"}),
        }

    def clean_photo(self):
        photo = self.cleaned_data.get("photo")
        if photo and photo.size > 5 * 1024 * 1024:
            raise forms.ValidationError("Please choose an image smaller than 5 MB.")
        return photo
