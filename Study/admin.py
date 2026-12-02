from django.contrib import admin
from .models import Note, RSVP, Session, Subject

# Register your models here.

admin.site.register([Subject, Session, RSVP, Note])