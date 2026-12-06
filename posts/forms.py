from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from .models import BlogPost

class SignUpForm(UserCreationForm):
    email = forms.EmailField(required=True)

    class Meta:
        model = User
        fields = ("username", "email", "password1", "password2")

class BlogPostForm(forms.ModelForm):
    class Meta:
        model = BlogPost
        fields = ("title", "content")
        widgets = {
            "title": forms.TextInput(attrs={"placeholder": "Give your post a title"}),
            "content": forms.Textarea(attrs={"placeholder": "Write your thoughts...", "rows": 12}),
        }
