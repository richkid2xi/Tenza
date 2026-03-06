import re
from rest_framework import serializers
from django.core.validators import EmailValidator
from django.core.exceptions import ValidationError as DjangoValidationError
from django.utils import timezone

from .models import Service, TimeSlot, Booking

# ============== Service Serializers ==============


class ServiceReadSerializer(serializers.ModelSerializer):
    """GET serializer for Service (list/retrieve)."""

    class Meta:
        model = Service
        fields = [
            "id",
            "title",
            "price_cash",
            "duration_minutes",
            "description",
        ]
        read_only_fields = fields


class ServiceCreateSerializer(serializers.ModelSerializer):
    """POST serializer for creating/updating Service with validation."""

    class Meta:
        model = Service
        fields = [
            "id",
            "title",
            "price_cash",
            "duration_minutes",
            "description",
        ]
        read_only_fields = ["id"]
        extra_kwargs = {
            "title": {"required": True, "max_length": 100},
            "price_cash": {"required": True},
            "duration_minutes": {"required": True},
            "description": {"required": True},
        }

    def validate_title(self, value):
        if not value or not value.strip():
            raise serializers.ValidationError("Title is required.")
        if len(value) > 100:
            raise serializers.ValidationError("Title must be 100 characters or fewer.")
        return value.strip()

    def validate_price_cash(self, value):
        if not value:
            raise serializers.ValidationError("Price is required.")
        try:
            cleaned = str(value).replace("₵", "").replace(",", "").strip()
            float(cleaned)
        except ValueError:
            raise serializers.ValidationError("Price must be a valid number.")
        return value

    def validate_duration_minutes(self, value):
        if not value:
            raise serializers.ValidationError("Duration is required.")
        try:
            minutes = int(str(value).strip())
            if minutes <= 0:
                raise serializers.ValidationError("Duration must be greater than 0.")
        except ValueError:
            raise serializers.ValidationError("Duration must be a valid number.")
        return value


# ============== TimeSlot Serializers ==============


class TimeSlotReadSerializer(serializers.ModelSerializer):
    """GET serializer for TimeSlot (list/retrieve)."""

    is_available = serializers.SerializerMethodField()

    class Meta:
        model = TimeSlot
        fields = [
            "id",
            "start_time",
            "end_time",
            "location",
            "is_reserved",
            "is_available",
        ]
        read_only_fields = fields

    def get_is_available(self, obj):
        if obj.is_reserved:
            return False
        return obj.end_time > timezone.now()


class TimeSlotCreateSerializer(serializers.ModelSerializer):
    """POST serializer for creating/updating TimeSlot with validation."""

    class Meta:
        model = TimeSlot
        fields = [
            "id",
            "start_time",
            "end_time",
            "location",
            "is_reserved",
        ]
        read_only_fields = ["id"]
        extra_kwargs = {
            "start_time": {"required": True},
            "end_time": {"required": True},
            "location": {"required": False, "allow_blank": True},
            "is_reserved": {"required": False, "default": False},
        }

    def validate(self, attrs):
        start_time = attrs.get("start_time")
        end_time = attrs.get("end_time")

        if start_time and end_time:
            if end_time <= start_time:
                raise serializers.ValidationError(
                    {"end_time": "End time must be after start time."}
                )
            if start_time < timezone.now():
                raise serializers.ValidationError(
                    {"start_time": "Cannot create time slots in the past."}
                )

        return attrs

    def validate_location(self, value):
        if not value:
            return "Local Park"
        return value


# ============== Booking Serializers ==============


class BookingReadSerializer(serializers.ModelSerializer):
    """GET serializer for Booking (list/retrieve)."""

    service_id = serializers.UUIDField(source="service.id", read_only=True)
    service_title = serializers.CharField(source="service.title", read_only=True)
    slot_id = serializers.UUIDField(source="slot.id", read_only=True)
    slot_start_time = serializers.DateTimeField(
        source="slot.start_time", read_only=True
    )
    slot_end_time = serializers.DateTimeField(source="slot.end_time", read_only=True)
    slot_location = serializers.CharField(source="slot.location", read_only=True)

    class Meta:
        model = Booking
        fields = [
            "id",
            "service_id",
            "service_title",
            "slot_id",
            "slot_start_time",
            "slot_end_time",
            "slot_location",
            "customer_name",
            "customer_phone",
            "customer_email",
            "status",
            "created_at",
        ]
        read_only_fields = fields


class BookingCreateSerializer(serializers.ModelSerializer):
    """POST serializer for creating/updating Booking with validation."""

    service = serializers.PrimaryKeyRelatedField(
        queryset=Service.objects.all(), required=True  # type: ignore
    )
    slot = serializers.PrimaryKeyRelatedField(
        queryset=TimeSlot.objects.all(), required=True  # type: ignore
    )

    class Meta:
        model = Booking
        fields = [
            "id",
            "service",
            "slot",
            "customer_name",
            "customer_phone",
            "customer_email",
            "status",
            "created_at",
        ]
        read_only_fields = ["id", "created_at"]
        extra_kwargs = {
            "customer_name": {"required": True},
            "customer_phone": {"required": True},
            "customer_email": {"required": True},
            "status": {"required": False, "default": "PENDING"},
        }

    def validate_customer_email(self, value):
        if not value:
            raise serializers.ValidationError("Customer email is required.")
        email_validator = EmailValidator()
        try:
            email_validator(value)
        except DjangoValidationError:
            raise serializers.ValidationError("Enter a valid email address.")
        return value.lower()

    def validate_customer_phone(self, value):
        if not value:
            raise serializers.ValidationError("Customer phone is required.")
        cleaned = re.sub(r"[\s\-\(\)]", "", value)
        if not re.match(r"^\+?\d{10,15}$", cleaned):
            raise serializers.ValidationError(
                "Phone number must contain 10-15 digits and can start with +."
            )
        return value

    def validate_status(self, value):
        valid_statuses = ["PENDING", "CONFIRMED", "COMPLETED", "CANCELLED"]
        if value not in valid_statuses:
            raise serializers.ValidationError(
                f"Status must be one of: {', '.join(valid_statuses)}"
            )
        return value

    def validate(self, attrs):
        slot = attrs.get("slot")
        instance = self.instance

        if slot:
            if slot.is_reserved:
                existing = Booking.objects.filter(slot=slot)  # type: ignore
                if instance:
                    existing = existing.exclude(id=instance.id)
                if existing.exists():
                    raise serializers.ValidationError(
                        {"slot": "This time slot is already booked."}
                    )

            if slot.start_time < timezone.now():
                raise serializers.ValidationError(
                    {"slot": "Cannot book time slots in the past."}
                )

        return attrs
