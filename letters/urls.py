
from django.urls import path
from . import views

urlpatterns = [
    path("", views.home, name="home"),
    path("signup/", views.signup, name="signup"),
    path("letter/<int:letter_id>/", views.open_letter, name="open_letter"),
    path("delete/<int:letter_id>/", views.delete_letter, name="delete_letter"),
    path("signature/", views.signature_settings, name="signature_settings"),
]
