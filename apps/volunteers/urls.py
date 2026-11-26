from django.urls import path

from .views import VolunteerRegistrationView , BkashApiTest, VolunteerPaymentCallbackView


urlpatterns = [
    path(
        "register/",
        VolunteerRegistrationView.as_view(),
        name="volunteer-register",
    ),
    path(
            "test/",
            BkashApiTest.as_view(),
            name="event-list-home",
        ),
    path(
        "payment/callback/",
        VolunteerPaymentCallbackView.as_view(),
        name="volunteer-payment-callback",
    ),


]