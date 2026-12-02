from django.urls import path
from . import views

urlpatterns = [
    path("signup/", views.signup, name="signup"),

    path("", views.session_list, name="session_list"),
    path("sessions/new/", views.session_create, name="session_create"),
    path("sessions/<int:pk>/", views.session_detail, name="session_detail"),
    path("sessions/<int:pk>/edit/", views.session_update, name="session_update"),
    path("sessions/<int:pk>/delete/", views.session_delete, name="session_delete"),
    path("sessions/<int:pk>/rsvp/", views.rsvp_create, name="rsvp_create"),

    path("my/sessions/", views.my_sessions, name="my_sessions"),
    path("my/rsvps/", views.my_rsvps, name="my_rsvps"),
    path("my/rsvps/<int:pk>/delete/", views.rsvp_delete, name="rsvp_delete"),
    path("sessions/<int:pk>/messages/", views.session_messages, name="session_messages"),
    path("my/notes/", views.my_notes, name="my_notes"),
    path("my/notes/new/", views.note_create, name="note_create"),
    path("my/notes/<int:pk>/edit/", views.note_update, name="note_update"),
    path("my/notes/<int:pk>/delete/", views.note_delete, name="note_delete"),
]