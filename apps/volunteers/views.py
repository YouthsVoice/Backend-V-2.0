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
from .models import PendingVolunteer
from .serializers import VolunteerRegistrationSerializer


import uuid

from rest_framework.permissions import AllowAny


class VolunteerRegistrationView(APIView):

    permission_classes = [AllowAny]

    def post(self, request):

        # 1. Validate data
        serializer = VolunteerRegistrationSerializer(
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
        if not event.volunteer_registration:
            return Response(
                {
                    "detail": "Volunteer registration is closed."
                },
                status=status.HTTP_400_BAD_REQUEST
            )

        # 4. Check seats
        if event.available_seats <= 0:
            return Response(
                {
                    "detail": "No seats are available."
                },
                status=status.HTTP_400_BAD_REQUEST
            )

        # 5. Generate reference
        payment_reference = f"VOL-{uuid.uuid4().hex}"

        # 6. SAVE VOLUNTEER
        pending_volunteer = PendingVolunteer.objects.create(
            payment_reference=payment_reference,
            event_slug=event.slug,
            form_data=dict(serializer.validated_data),
        )

        # 7. Generate bKash token
        token = bkash_generate_token()


        pending_volunteer.token = token

        pending_volunteer.save(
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
            "/api/volunteers/payment/callback/"
        )

        # 9. Create payment
        payment = bkash_create_payment(
            token=token,
            amount=event.registration_fee,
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
        pending_volunteer.payment_id = payment_id

        pending_volunteer.save(
            update_fields=["payment_id"]
        )
        return Response({"bkash_url": bkash_url}, status=status.HTTP_200_OK)

    
class VolunteerPaymentCallbackView(APIView):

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
        # FIND PENDING VOLUNTEER
        # ----------------------------------------

        try:
            pending_volunteer = PendingVolunteer.objects.get(
                payment_id=payment_id
            )

        except PendingVolunteer.DoesNotExist:

            print(
                "Pending volunteer not found for payment:",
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

            pending_volunteer.delete()

            return Response(
                {
                    "message": "Payment was cancelled or failed."
                },
                status=status.HTTP_400_BAD_REQUEST,
            )
        token = pending_volunteer.token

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
            slug=pending_volunteer.event_slug,
        )

        form_data = pending_volunteer.form_data

        # ----------------------------------------
        # PREPARE GOOGLE SHEET ROW
        # ----------------------------------------

        row = [
            form_data.get("full_name"),
            form_data.get("email"),
            form_data.get("phone"),
            form_data.get("institution"),
            form_data.get("department"),
            form_data.get("occupation"),
            form_data.get("tshirt_size"),
            form_data.get("previous_experience"),
            form_data.get("emergency_contact_name"),
            form_data.get("emergency_contact_number"),
            "bKash",
            str(event.registration_fee),
            "Paid",
            payment_result.get("paymentID"),
            "Pending",
            datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        ]

        # ----------------------------------------
        # APPEND TO GOOGLE SHEET
        # ----------------------------------------

        try:

            append_row(
                spreadsheet_id=event.volunteer_sheet_id,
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

        pending_volunteer.delete()

        # Decrease available seats
        event.available_seats -= 1

        event.save(
            update_fields=["available_seats"]
        )
        url=config("FRONTEND_URL")

        return redirect(f"{url}/volunteer/registration-success")

class BkashApiTest(APIView):

    def get(self, request):

        token = bkash_generate_token()

        if not token:
            return Response(
                {
                    "detail": "Unable to generate bKash token."
                },
                status=status.HTTP_500_INTERNAL_SERVER_ERROR,
            )

        return Response(
            {
                "message": "bKash token generated successfully.",
                "token": token,
            },
            status=status.HTTP_200_OK,
        )