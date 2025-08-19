from django.shortcuts import render, redirect, get_object_or_404
from django.http import HttpResponse, JsonResponse
import qrcode
from .models import QRSession, Submission
import io
import base64
from django.urls import reverse
from django.conf import settings
import pyttsx3
from django.views.decorators.csrf import csrf_exempt
import json
from django.utils import timezone

def speak_text(message):
    engine = pyttsx3.init()
    engine.say(message)
    engine.runAndWait()

def home(request):
    return render(request, 'index.html')

def generate_qr(request):
    qr_session = QRSession.objects.create()
    form_url = f"{settings.SITE_BASE_URL}{reverse('qr_form', args=[qr_session.id])}"

    # Generating the actual qr image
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

@csrf_exempt
def qr_form(request, session_id):
    qr_session = get_object_or_404(QRSession, pk=session_id)
    
    if request.method == 'POST':
        # Check if it's an AJAX request
        if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            try:
                data = json.loads(request.body)
                name = data.get('name')
                contact = data.get('contact')
                
                if name and contact:
                    Submission.objects.create(qr_session=qr_session, name=name, contact=contact)
                    return JsonResponse({
                        'status': 'success', 
                        'redirect_url': reverse('thank_you')
                    })
                else:
                    return JsonResponse({
                        'status': 'error', 
                        'message': 'Missing name or contact'
                    }, status=400)
            except json.JSONDecodeError:
                return JsonResponse({
                    'status': 'error', 
                    'message': 'Invalid JSON'
                }, status=400)
        
        # Regular form processing
        name = request.POST.get("name")
        contact = request.POST.get("contact")
        if name and contact:
            Submission.objects.create(qr_session=qr_session, name=name, contact=contact)
            return render(request, 'thank_you.html')
    
    return render(request, 'qr_form.html', {"qr_session": qr_session})

def view_qr_session(request, session_id):
    qr_session = get_object_or_404(QRSession, pk=session_id)
    submissions = qr_session.submissions.all().order_by('-submitted_at')

    # Recreate QR code for this session
    form_url = f"{settings.SITE_BASE_URL}{reverse('qr_form', args=[qr_session.id])}"
    qr_img = qrcode.make(form_url)
    buffer = io.BytesIO()
    qr_img.save(buffer, format='PNG')
    qr_data = buffer.getvalue()
    qr_base64 = base64.b64encode(qr_data).decode('utf-8')

    last_name = submissions.first().name if submissions.exists() else None

    return render(request, 'generate.html', {
        "qr_session": qr_session,
        "qr_base64": qr_base64,
        "submissions": submissions,
        "last_name": last_name
    })