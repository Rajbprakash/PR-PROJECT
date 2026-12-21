from django import forms

class StudentForm(forms.form):

    name = forms.CharField(max_length=100)

    email = forms.EmailField()

    age = forms.IntegerField()

    resume = forms.FileField(upload_to='resume/',blank=True)

    profile_photos = forms.ImageField(upload_to='students/', blank=True)


class RegisterFrom(forms.form):
    username = forms.CharField(max_length=100)

    email = forms.EmailField()

    def clean_username(self):
        username = self.cleaned_data['username']

        if len(username) < 3:
            raise forms.ValidationError("username must contain 3 characters")
        return username    