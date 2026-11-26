from rest_framework import viewsets
from rest_framework.permissions import IsAuthenticatedOrReadOnly
from rest_framework.permissions import AllowAny
from .models import Event
from rest_framework.views import APIView
from .serializers import EventSerializer,EventListHomeSerializer,TopEventSerializer,VoluntterPageEventCardSerializer
from rest_framework.response import Response
from rest_framework import status


class EventViewSet(viewsets.ModelViewSet):
    queryset = Event.objects.all()
    serializer_class = EventSerializer
    permission_classes = [AllowAny]
    lookup_field = "slug"

class EventListAPIView(APIView):
    permission_classes = [AllowAny]

    def get(self, request):

        events = Event.objects.all().order_by("-created_at")

        serializer = EventListHomeSerializer(
            events,
            many=True
        )

        return Response(
            serializer.data,
            status=status.HTTP_200_OK,
        )

class TopEventAPIView(APIView):
    permission_classes = [AllowAny]

    def get(self, request):

        event = Event.objects.filter(
            status="ongoing",
            volunteer_registration=True,
        ).order_by("-created_at").first()

        if not event:
            return Response(
                {
                    "detail": "No ongoing volunteer event found."
                },
<<<<<<< HEAD
                status=status.HTTP_200_OK,
=======
                status=status.HTTP_404_NOT_FOUND,
>>>>>>> origin/main
            )

        serializer = TopEventSerializer(event)

        return Response(
            serializer.data,
            status=status.HTTP_200_OK,
        )

class GridAPIView(APIView):
    permission_classes = [AllowAny]

    def get(self, request):

        events = Event.objects.filter(
        ).order_by("-created_at")

        if not events:
            return Response(
                {
                    "detail": "No ongoing volunteer event found."
                },
<<<<<<< HEAD
                status=status.HTTP_200_OK,
=======
                status=status.HTTP_404_NOT_FOUND,
>>>>>>> origin/main
            )

        serializer = TopEventSerializer( events, many=True )

        return Response(
            serializer.data,
            status=status.HTTP_200_OK,
        )    


class VoluntterPageEventCardView(APIView):
    permission_classes = [AllowAny]

    def get(self, request):

        event = Event.objects.filter(
            status__in=["ongoing", "upcoming"],
            volunteer_registration=True,
        ).order_by("-created_at")

<<<<<<< HEAD
=======
        if not event:
            return Response(
                {
                    "detail": "No ongoing volunteer event found."
                },
                status=status.HTTP_404_NOT_FOUND,
            )

>>>>>>> origin/main
        serializer = VoluntterPageEventCardSerializer(event , many=True)

        return Response(
            serializer.data,
            status=status.HTTP_200_OK,
        )

class DonationPageEventCardView(APIView):
    permission_classes = [AllowAny]

    def get(self, request):

        event = Event.objects.filter(
            status__in=["ongoing", "upcoming"]
        ).order_by("-created_at")

        if not event:
            return Response(
                {
                    "detail": "No ongoing volunteer event found."
                },
<<<<<<< HEAD
                status=status.HTTP_200_OK,
=======
                status=status.HTTP_404_NOT_FOUND,
>>>>>>> origin/main
            )

        serializer = VoluntterPageEventCardSerializer(event , many=True)

        return Response(
            serializer.data,
            status=status.HTTP_200_OK,
        )