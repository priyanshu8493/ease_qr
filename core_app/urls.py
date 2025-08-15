from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('generate/', views.generate_qr, name='generate_qr'),
    path("qr/<uuid:session_id>/", views.qr_form, name="qr_form"),
    path("view/<uuid:session_id>/", views.view_qr_session, name="view_qr_session"),
]