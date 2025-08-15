from django.shortcuts import render, redirect, get_object_or_404
from django.http import HttpResponse
import qrcode
from .models import QRSession, Submission
import io
import base64
from django.urls import reverse
from django.conf import settings
import pyttsx3



def speak_text(message):
    engine = pyttsx3.init()
    engine.say(message)
    engine.runAndWait()

# 22880110016435

def home(request):
    return render(request, 'index.html')

def generate_qr(request):

    qr_session = QRSession.objects.create()
    # form_url = request.build_absolute_uri(reverse("qr_form", args=[qr_session.id]))

    form_url = f"{settings.SITE_BASE_URL}{reverse('qr_form', args=[qr_session.id])}"

    #generating the actual qr image

    qr_img = qrcode.make(form_url)
    buffer = io.BytesIO()
    qr_img.save(buffer, format='PNG')
    qr_data = buffer.getvalue()


    qr_base64 = base64.b64encode(qr_data).decode('utf-8')

    return render(request, 'generate.html', {
        "qr_session": qr_session,
        "qr_base64": qr_base64,
        "submissions": []
    })


def qr_form(request, session_id):
    qr_session = get_object_or_404(QRSession, pk = session_id)
    
    if request.method == 'POST':
        name = request.POST.get("name")
        contact = request.POST.get("contact")
        if name and contact:
            Submission.objects.create(qr_session = qr_session, name = name, contact = contact)

            return render(request, 'thank_you.html')
        
    return render(request, 'qr_form.html', {"qr_session": qr_session})


def view_qr_session(request, session_id):

    qr_session = get_object_or_404(QRSession, pk=session_id)
    submissions = qr_session.submissions.all()

    # recreate qr code for this section 

    # form_url = request.build_absolute_uri(reverse("qr_form", args=[qr_session.id]))
    form_url = f"{settings.SITE_BASE_URL}{reverse('qr_form', args=[qr_session.id])}"

    qr_img = qrcode.make(form_url)
    buffer = io.BytesIO()
    qr_img.save(buffer, format= 'PNG')
    qr_data = buffer.getvalue()

    qr_base64 = base64.b64encode(qr_data).decode('utf-8')

    last_name = submissions.last().name if submissions.exists() else None

    return render(request, 'generate.html', {
        "qr_session": qr_session,
        "qr_base64": qr_base64,
        "submissions": submissions,
        "last_name": last_name
    })
                                          


