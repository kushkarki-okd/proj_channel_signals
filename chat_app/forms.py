from django import forms 
from django.contrib.auth.models import User 
from django.contrib.auth.forms import UserCreationForm
from django.forms import ModelForm
from .models import Profile
class userform(UserCreationForm):
    username=forms.CharField(widget=forms.TextInput(attrs={'placeholder':'enter usernmae'}))
    first_name=forms.CharField(widget=forms.TextInput(attrs={'placeholder':'enter first_name'}))
    last_name=forms.CharField(widget=forms.TextInput(attrs={'placeholder':'enter last_name'}))
    password1=forms.CharField(widget=forms.PasswordInput(attrs={'placeholder':'enter password'}))
    password2=forms.CharField(widget=forms.PasswordInput(attrs={'placeholder':'enter conform password'}))

    class Meta:
        model=User
        fields=['username','first_name','last_name','password1','password2']



class profileForm(ModelForm) :
    class Meta:
        model=Profile
        fields=['username','first_name','last_name','profile_picture']
