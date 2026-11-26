import uuid
from decouple import config
from django.shortcuts import get_object_or_404
from datetime import datetime
from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView
from django.shortcuts import redirect
from apps.events.models import Event
from common.bkash_service import (
    bkash_generate_token,
    bkash_create_payment,
    bkash_execute_payment,
)

from common.google_services import (
                append_row,
            )
from .models import PendingDonation
from .serializers import DonationRegistrationSerializer


import uuid

from rest_framework.permissions import AllowAny

class DonationRegistrationView(APIView):

    permission_classes = [AllowAny]

    def post(self, request):
        

        # 1. Validate data
        serializer = DonationRegistrationSerializer(
            data=request.data
        )

        serializer.is_valid(raise_exception=True)

        event_slug = serializer.validated_data["event_slug"]

        # 2. Get event
        event = get_object_or_404(
            Event,
            slug=event_slug
        )

        # 3. Check registration
        
        payment_reference = f"VOL-{uuid.uuid4().hex}"

        # 6. SAVE Donation
        pending_donation = PendingDonation.objects.create(
            payment_reference=payment_reference,
            event_slug=event.slug,
            form_data=dict(serializer.validated_data),
        )

        # 7. Generate bKash token
        token = bkash_generate_token()


        pending_donation.token = token

        pending_donation.save(
            update_fields=["token"]
        )

        if not token:
            return Response(
                {
                    "detail": "Unable to generate bKash token.",
                    "payment_reference": payment_reference
                },
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )

        # 8. Callback
        callback_url = request.build_absolute_uri(
            "/api/donations/payment/callback/"
        )

        # 9. Create payment
        payment = bkash_create_payment(
            token=token,
            amount=request.data.get("amount"),
            callback_url=callback_url,
        )

        if not payment:
            return Response(
                {
                    "detail": "Unable to create bKash payment.",
                    "payment_reference": payment_reference
                },
                status=status.HTTP_502_BAD_GATEWAY
            )

        payment_id = payment.get("paymentID")
        bkash_url = payment.get("bkashURL")

        if not payment_id or not bkash_url:
            return Response(
                {
                    "detail": "Invalid response from bKash.",
                    "payment_reference": payment_reference
                },
                status=status.HTTP_502_BAD_GATEWAY
            )

        # 10. UPDATE THE EXISTING RECORD
        pending_donation.payment_id = payment_id

        pending_donation.save(
            update_fields=["payment_id"]
        )
        return Response({"bkash_url": bkash_url}, status=status.HTTP_200_OK)

class DonationPaymentCallbackView(APIView):

    def get(self, request):

        payment_id = request.query_params.get("paymentID")
        payment_status = request.query_params.get("status")

        if not payment_id:
            return Response(
                {
                    "detail": "Payment ID is missing."
                },
                status=status.HTTP_400_BAD_REQUEST,
            )

        # ----------------------------------------
        # FIND PENDING donation
        # ----------------------------------------

        try:
            pending_donation = PendingDonation.objects.get(
                payment_id=payment_id
            )

        except PendingDonation.DoesNotExist:

            print(
                "Pending donation not found for payment:",
                payment_id
            )

            return Response(
                {
                    "detail": "Registration data not found.",
                    "payment_id": payment_id,
                },
                status=status.HTTP_404_NOT_FOUND,
            )

        # ----------------------------------------
        # PAYMENT FAILED / CANCELLED
        # ----------------------------------------

        if payment_status != "success":

            pending_donation.delete()

            return Response(
                {
                    "message": "Payment was cancelled or failed."
                },
                status=status.HTTP_400_BAD_REQUEST,
            )
        token = pending_donation.token

        # ----------------------------------------
        # CHECK TOKEN
        # ----------------------------------------

        if not token:
            return Response(
                {
                    "detail": "bKash token is missing."
                },
                status=status.HTTP_400_BAD_REQUEST,
            )


        payment_result = bkash_execute_payment(
            token=token,
            payment_id=payment_id,
        )

        if not payment_result:

            return Response(
                {
                    "detail": "Payment execution failed."
                },
                status=status.HTTP_502_BAD_GATEWAY,
            )

        # ----------------------------------------
        # CHECK PAYMENT RESULT
        # ----------------------------------------

        if payment_result.get("statusCode") != "0000":

            return Response(
                {
                    "detail": "Payment was not completed."
                },
                status=status.HTTP_400_BAD_REQUEST,
            )

        # ----------------------------------------
        # FIND EVENT
        # ----------------------------------------

        event = get_object_or_404(
            Event,
            slug=pending_donation.event_slug,
        )

        form_data = pending_donation.form_data

        # ----------------------------------------
        # PREPARE GOOGLE SHEET ROW
        # ----------------------------------------

        row = [
            form_data.get("full_name"),
            form_data.get("email"),
            form_data.get("phone"),
<<<<<<< HEAD
            str(event.registration_fee),
            "bKash",
=======
            "bKash",
            str(event.registration_fee),
            "Paid",
>>>>>>> origin/main
            payment_result.get("paymentID"),
            form_data.get("anonymous"),
            datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        ]

        # ----------------------------------------
        # APPEND TO GOOGLE SHEET
        # ----------------------------------------

        try:

            append_row(
                spreadsheet_id=event.donation_sheet_id,
                row=row,
            )

        except Exception as e:

            return Response(
                {
                    "detail": (
                        "Payment successful, but "
                        "registration could not be saved."
                    ),
                    "error": str(e),
                },
                status=status.HTTP_500_INTERNAL_SERVER_ERROR,
            )

        # ----------------------------------------
        # EVERYTHING SUCCESSFUL
        # ----------------------------------------

        pending_donation.delete()

        url=config("FRONTEND_URL")

        return redirect(f"{url}/donate/registration-success")
