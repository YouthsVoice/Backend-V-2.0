from django.urls import path

from .views import DonationRegistrationView ,DonationPaymentCallbackView

urlpatterns = [
    path(
        "register/",
        DonationRegistrationView.as_view(),
        name="donation-register",
    ),
    path(
        "payment/callback/",
        DonationPaymentCallbackView.as_view(),
        name="donation-payment-callback",
    ),


]