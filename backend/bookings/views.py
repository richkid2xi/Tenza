
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status, permissions
from django.utils import timezone
from datetime import date, time

from .models import Service, TimeSlot
from .serializers import (
    ServiceReadSerializer, 
    TimeSlotReadSerializer, 
    BookingCreateSerializer
)
from .utils.slots import bulk_generate_slots
from core.utils.sanitize import validate_request_data
from django.core.exceptions import ValidationError

import logging

logger = logging.getLogger(__name__)

class BookingView(APIView):
    """
    GET: Returns all active services and unreserved future time slots.
    Used to populate the booking form on the landing page.
    """
    permission_classes = [permissions.AllowAny]

    def get(self, request):
        services = Service.objects.filter(is_active=True) # type: ignore
        slots = TimeSlot.objects.filter( # type: ignore
            is_reserved=False, 
            start_time__gt=timezone.now()
        ) # type: ignore

        serializer = TimeSlotReadSerializer(slots, many=True)
        return Response({
            'services': ServiceReadSerializer(services, many=True).data,
            'available_slots': serializer.data
        }, status=status.HTTP_200_OK)

    def post(self, request):

        """
        POST: Submits a booking request. 
        Locks the slot upon successful validation.
        """
        try:
            clean = validate_request_data(request.data, content_length=500)
        except ValidationError as e:
            logger.error(f"Validation error: {e}")
            return Response(
                {'error': str(e)},
                status=status.HTTP_400_BAD_REQUEST
            )

        serializer = BookingCreateSerializer(data=clean)
        if serializer.is_valid():
            serializer.save()
            return Response({"message": "Request received! See you at the park."}, status=status.HTTP_201_CREATED)
        logger.error(f"Validation error: {serializer.errors}")
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

class BulkGenerateSlotsView(APIView):
    """
    POST: Admin-only utility to flood the calendar with slots.
    Expects: start_date, end_date, day_of_week, start_time, end_time, location
    """
    permission_classes = [permissions.IsAdminUser]

    def post(self, request):

        try:
            clean = validate_request_data(request.data, content_length=500)
        except ValidationError as e:
            logger.error(f"Validation error: {e}")
            return Response(
                {'error': str(e)},
                status=status.HTTP_400_BAD_REQUEST
            )

        try:
            # Extracting data from request
            s_date = date.fromisoformat(clean['start_date'])
            e_date = date.fromisoformat(clean['end_date'])
            day_idx = int(clean['day_of_week']) # 0-6
            s_time = time.fromisoformat(clean['start_time'])
            e_time = time.fromisoformat(clean['end_time'])
            loc = clean.get('location', 'Local Park')

            count = bulk_generate_slots(s_date, e_date, day_idx, s_time, e_time, loc)
            
            return Response(
                {"message": f"Success! Created {count} slots."}, 
                status=status.HTTP_201_CREATED
            )
        except (KeyError, ValueError) as e:
            return Response(
                {"error": f"Invalid data format: {str(e)}"}, 
                status=status.HTTP_400_BAD_REQUEST
            )