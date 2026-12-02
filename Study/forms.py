from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import Group, User
from django.utils import timezone
from .models import Note, Session, RSVP, Subject, Message

class SignUpForm(UserCreationForm):
    email = forms.EmailField(required=True)
    role = forms.ChoiceField(choices=[("Student", "Student"), ("Tutor", "Tutor")])

    class Meta(UserCreationForm.Meta):
        model = User
        fields = ("username", "email")

    def save(self, commit=True):
        user = super().save(commit=commit)
        if commit:
            group, _ = Group.objects.get_or_create(name=self.cleaned_data["role"])
            user.groups.add(group)
        return user

class SessionForm(forms.ModelForm):
    subject_name = forms.CharField(
        max_length=100,
        label="Subject",
        widget=forms.TextInput(attrs={
            "placeholder": "Enter a subject (e.g. Python)"
        })
    )

    class Meta:
        model = Session
        fields = ["title", "description", "start_time", "capacity"]
        widgets = {
            "start_time": forms.DateTimeInput(
                attrs={"type": "datetime-local"}, format="%Y-%m-%dT%H:%M"
            ),
        }

    def clean_start_time(self):
        start = self.cleaned_data["start_time"]
        if start <= timezone.now():
            raise forms.ValidationError("Start time must be in the future.")
        return start

    def clean_capacity(self):
        capacity = self.cleaned_data["capacity"]
        if capacity < 1:
            raise forms.ValidationError("Capacity must be at least 1.")
        return capacity

    def save(self, commit=True):
        session = super().save(commit=False)

        subject, _ = Subject.objects.get_or_create(
            name=self.cleaned_data["subject_name"].strip()
        )

        session.subject = subject

        if commit:
            session.save()
            self.save_m2m()

        return session
class RSVPForm(forms.Form):
    def __init__(self, *args, user, session, **kwargs):
        super().__init__(*args, **kwargs)
        self.user = user
        self.session = session

    def clean(self):
        cleaned = super().clean()
        if self.session.rsvps.filter(student=self.user).exists():
            raise forms.ValidationError("You already RSVP'd to this session.")
        if self.session.spots_left <= 0:
            raise forms.ValidationError("This session is full.")
        return cleaned

class NoteForm(forms.ModelForm):
    class Meta:
        model = Note
        fields = ["session", "body"]
        widgets = {"body": forms.Textarea(attrs={"rows": 6})}

    def __init__(self, *args, user, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["session"].queryset = Session.objects.filter(rsvps__student=user)
class MessageForm(forms.ModelForm):
    class Meta:
        model = Message
        fields = ["body"]
        widgets = {
            "body": forms.Textarea(attrs={
                "rows": 4,
                "placeholder": "Write your message..."
            })
        }