from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.shortcuts import get_object_or_404, redirect, render
from .forms import NoteForm, RSVPForm, SessionForm, SignUpForm, MessageForm
from .models import Note, RSVP, Session, Subject, Message
# Create your views here.
def require_perm(user, perm):
    if not user.has_perm(perm):
        raise PermissionDenied

def is_moderator(user):
    return user.groups.filter(name="Moderator").exists()

def signup(request):
    if request.method == "POST":
        form = SignUpForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect("session_list")
    else:
        form = SignUpForm()
    return render(request, "registration/signup.html", {"form": form})

def session_list(request):
    sessions = Session.objects.select_related("tutor", "subject")
    selected = request.GET.get("subject", "")
    if selected:
        sessions = sessions.filter(subject_id=selected)
    return render(request, "Study/session_list.html", {
        "sessions": sessions,
        "subjects": Subject.objects.all(),
        "selected": selected,
    })

def session_detail(request, pk): 
    session = get_object_or_404(Session.objects.select_related("tutor", "subject"), pk=pk)
    user = request.user
    context = {
        "session": session,
        "can_edit": False,
        "can_delete": False,
        "can_rsvp": False,
        "has_rsvp": False,
    }
    if user.is_authenticated:
        is_owner = session.tutor == user
        context["can_edit"] = is_owner and user.has_perm("Study.change_session")
        context["can_delete"] = (is_owner or is_moderator(user)) and user.has_perm("Study.delete_session")
        context["can_rsvp"] = user.has_perm("Study.add_rsvp")
        context["has_rsvp"] = session.rsvps.filter(student=user).exists()
    return render(request, "Study/session_detail.html", context)

@login_required
def session_create(request):
    require_perm(request.user, "Study.add_session")
    if request.method == "POST":
        form = SessionForm(request.POST)
        if form.is_valid():
            session = form.save(commit=False)
            session.tutor = request.user
            session.save()
            messages.success(request, "Session created.")
            return redirect("my_sessions")
    else:
        form = SessionForm()
    return render(request, "Study/session_form.html", {"form": form, "heading": "New session"})

@login_required
def session_update(request, pk):
    require_perm(request.user, "Study.change_session")
    session = get_object_or_404(Session, pk=pk, tutor=request.user)  # ownership check
    if request.method == "POST":
        form = SessionForm(request.POST, instance=session)
        if form.is_valid():
            form.save()
            messages.success(request, "Session updated.")
            return redirect("my_sessions")
    else:
        form = SessionForm(instance=session)
    return render(request, "Study/session_form.html", {"form": form, "heading": "Edit session"})

@login_required
def session_delete(request, pk):
    require_perm(request.user, "Study.delete_session")
    if is_moderator(request.user):
        session = get_object_or_404(Session, pk=pk)  # moderators can remove any session
    else:
        session = get_object_or_404(Session, pk=pk, tutor=request.user)
    if request.method == "POST":
        session.delete()
        messages.success(request, "Session deleted.")
        return redirect("session_list")
    return render(request, "Study/confirm_delete.html", {"object": session})

@login_required
def my_sessions(request):
    require_perm(request.user, "Study.add_session")
    sessions = Session.objects.filter(tutor=request.user).prefetch_related("rsvps__student")
    return render(request, "Study/my_sessions.html", {"sessions": sessions})

@login_required
def rsvp_create(request, pk):
    require_perm(request.user, "Study.add_rsvp")
    session = get_object_or_404(Session, pk=pk)
    if request.method == "POST":
        form = RSVPForm(request.POST, user=request.user, session=session)
        if form.is_valid():
            RSVP.objects.create(student=request.user, session=session)
            messages.success(request, "You're signed up!")
        else:
            for error in form.non_field_errors():
                messages.error(request, error)
    return redirect("session_detail", pk=pk)

@login_required
def my_rsvps(request):
    rsvps = RSVP.objects.filter(student=request.user).select_related("session", "session__subject")
    return render(request, "Study/my_rsvps.html", {"rsvps": rsvps})

@login_required
def session_messages(request, pk):
    session = get_object_or_404(Session, pk=pk)

    is_tutor = session.tutor == request.user
    has_rsvp = session.rsvps.filter(student=request.user).exists()

    if not is_tutor and not has_rsvp:
        raise PermissionDenied

    if request.method == "POST":
        form = MessageForm(request.POST)

        if form.is_valid():
            message = form.save(commit=False)
            message.sender = request.user
            message.session = session
            message.save()

            messages.success(request, "Message sent.")
            return redirect("session_messages", pk=pk)

    else:
        form = MessageForm()

    conversation = Message.objects.filter(
        session=session
    ).select_related("sender")

    return render(request, "Study/session_messages.html", {
        "session": session,
        "conversation": conversation,
        "form": form,
    })
@login_required
def rsvp_delete(request, pk):
    require_perm(request.user, "Study.delete_rsvp")
    rsvp = get_object_or_404(RSVP, pk=pk, student=request.user)
    if request.method == "POST":
        rsvp.delete()
        messages.success(request, "RSVP cancelled.")
        return redirect("my_rsvps")
    return render(request, "Study/confirm_delete.html", {"object": rsvp})

@login_required
def my_notes(request):
    notes = Note.objects.filter(owner=request.user).select_related("session")
    return render(request, "Study/my_notes.html", {"notes": notes})

@login_required
def note_create(request):
    require_perm(request.user, "Study.add_note")
    if request.method == "POST":
        form = NoteForm(request.POST, user=request.user)
        if form.is_valid():
            note = form.save(commit=False)
            note.owner = request.user
            note.save()
            messages.success(request, "Note saved.")
            return redirect("my_notes")
    else:
        form = NoteForm(user=request.user)
    return render(request, "Study/note_form.html", {"form": form, "heading": "New note"})

@login_required
def note_update(request, pk):
    require_perm(request.user, "Study.change_note")
    note = get_object_or_404(Note, pk=pk, owner=request.user)
    if request.method == "POST":
        form = NoteForm(request.POST, instance=note, user=request.user)
        if form.is_valid():
            form.save()
            messages.success(request, "Note updated.")
            return redirect("my_notes")
    else:
        form = NoteForm(instance=note, user=request.user)
    return render(request, "Study/note_form.html", {"form": form, "heading": "Edit note"})

@login_required
def note_delete(request, pk):
    require_perm(request.user, "Study.delete_note")
    note = get_object_or_404(Note, pk=pk, owner=request.user)
    if request.method == "POST":
        note.delete()
        messages.success(request, "Note deleted.")
        return redirect("my_notes")
    return render(request, "Study/confirm_delete.html", {"object": note})