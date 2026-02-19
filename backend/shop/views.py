
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status, permissions
from .models import Product, Reservation
from .serializers import ProductCreateSerializer, ProductReadSerializer, ReservationCreateSerializer
from core.utils.sanitize import validate_request_data
from django.core.exceptions import ValidationError

import logging

logger = logging.getLogger(__name__)

class ProductView(APIView):
    """
    GET: Returns all active products.
    POST: Creates a new product.
    """
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        products = Product.objects.filter(is_active=True) # type: ignore
        serializer = ProductReadSerializer(products, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)
    
    def post(self, request):
        """Creates a new product. Can create category if category_data is provided."""
        try:
            clean = validate_request_data(request.data, content_length=2000)
        except ValidationError as e:
            logger.error(f"Validation error: {e}")
            return Response(
                {'error': str(e)},
                status=status.HTTP_400_BAD_REQUEST
            )
        serializer = ProductCreateSerializer(data=clean)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        logger.error(f"Validation error: {serializer.errors}")
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class ReservationView(APIView):
    """
    POST: Creates a new reservation.
    """
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        """Creates a new reservation."""
        try:
            clean = validate_request_data(request.data, content_length=500)
        except ValidationError as e:
            logger.error(f"Validation error: {e}")
            return Response(
                {'error': str(e)},
                status=status.HTTP_400_BAD_REQUEST)
        
        serializer = ReservationCreateSerializer(data=clean)
        if serializer.is_valid():
            serializer.save()
            logger.info(f"Reservation created: {serializer.data}")
            return Response({"message": "Reservation received! Find me at the park to pay and pick it up."}, status=status.HTTP_201_CREATED)
        logger.error(f"Validation error: {serializer.errors}")
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class ProductVariantView(APIView):
    """
    GET: Returns all product variants.
    POST: Creates a new product variant.
    """
    permission_classes = [permissions.IsAuthenticated]