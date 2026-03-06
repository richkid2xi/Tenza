import re
from rest_framework import serializers
from django.core.validators import URLValidator
from django.core.exceptions import ValidationError as DjangoValidationError

from .models import Category, Product, ProductVariant, Reservation

# ============== Category Serializers ==============


class CategoryReadSerializer(serializers.ModelSerializer):
    """GET serializer for Category (list/retrieve)."""

    class Meta:
        model = Category
        fields = [
            "id",
            "name",
            "slug",
        ]
        read_only_fields = fields


class CategoryCreateSerializer(serializers.ModelSerializer):
    """POST serializer for creating/updating Category with validation."""

    class Meta:
        model = Category
        fields = [
            "id",
            "name",
            "slug",
        ]
        read_only_fields = ["id"]
        extra_kwargs = {
            "name": {"required": True, "max_length": 100},
            "slug": {"required": False},  # Auto-generated if not provided
        }

    def validate_name(self, value):
        if not value or not value.strip():
            raise serializers.ValidationError("Category name is required.")
        if len(value) > 100:
            raise serializers.ValidationError(
                "Category name must be 100 characters or fewer."
            )
        return value.strip()

    def validate_slug(self, value):
        if value:
            # Validate slug format
            if not re.match(r"^[a-z0-9]+(?:-[a-z0-9]+)*$", value):
                raise serializers.ValidationError(
                    "Slug must contain only lowercase letters, numbers, and hyphens."
                )
        return value

    def create(self, validated_data):
        # Auto-generate slug from name if not provided
        if "slug" not in validated_data or not validated_data["slug"]:
            name = validated_data["name"]
            slug = name.lower().replace(" ", "-")
            slug = re.sub(r"[^a-z0-9-]", "", slug)
            validated_data["slug"] = slug

        return super().create(validated_data)

    def update(self, instance, validated_data):
        # Auto-generate slug from name if name is updated and slug not provided
        if "name" in validated_data and (
            "slug" not in validated_data or not validated_data.get("slug")
        ):
            name = validated_data["name"]
            slug = name.lower().replace(" ", "-")
            slug = re.sub(r"[^a-z0-9-]", "", slug)
            validated_data["slug"] = slug

        return super().update(instance, validated_data)


# ============== Product Serializers ==============


class ProductReadSerializer(serializers.ModelSerializer):
    """GET serializer for Product (list/retrieve)."""

    # Only show variants that are in stock
    variants = serializers.SerializerMethodField(read_only=True)
    category_id = serializers.IntegerField(source="category.id", read_only=True)
    category_name = serializers.CharField(source="category.name", read_only=True)
    category_slug = serializers.SlugField(source="category.slug", read_only=True)

    class Meta:
        model = Product
        fields = [
            "id",
            "category_id",
            "category_name",
            "category_slug",
            "name",
            "description",
            "price_cash",
            "image_url",
            "is_active",
            "created_at",
        ]
        read_only_fields = fields

    def get_variants(self, obj):
        # Filters out out-of-stock sizes so the user doesn't get frustrated
        active_variants = obj.variants.filter(stock__gt=0)
        return ProductVariantReadSerializer(active_variants, many=True).data


class ProductCreateSerializer(serializers.ModelSerializer):
    """POST serializer for creating/updating Product with validation.
    Accepts category as ID (existing) or nested object (creates new).
    """

    category = serializers.SerializerMethodField(read_only=True)
    category_id = serializers.IntegerField(
        required=False, write_only=True, allow_null=True
    )
    category_data = CategoryCreateSerializer(required=False, write_only=True)

    class Meta:
        model = Product
        fields = [
            "id",
            "category",
            "category_id",
            "category_data",
            "name",
            "description",
            "price_cash",
            "image_url",
            "is_active",
            "created_at",
        ]
        read_only_fields = ["id", "created_at"]
        extra_kwargs = {
            "name": {"required": True},
            "description": {"required": True},
            "price_cash": {"required": True},
            "image_url": {"required": False, "allow_blank": True},
            "is_active": {"required": False, "default": True},
        }

    def get_category(self, obj):
        """Return category data in read format."""
        if obj.category:
            return CategoryReadSerializer(obj.category).data
        return None

    def validate(self, attrs):
        """Validate that either category_id or category_data is provided."""
        category_id = attrs.get("category_id")
        category_data = attrs.get("category_data")

        if category_id is None and not category_data:
            raise serializers.ValidationError(
                {"category": "Either category_id or category_data must be provided."}
            )

        if category_id is not None and category_data:
            raise serializers.ValidationError(
                {"category": "Provide either category_id or category_data, not both."}
            )

        return attrs

    def create(self, validated_data):
        """Create product, creating category if needed."""
        category_id = validated_data.pop("category_id", None)
        category_data = validated_data.pop("category_data", None)

        # Handle category creation or lookup
        if category_data:
            # Create new category
            category_serializer = CategoryCreateSerializer(data=category_data)
            category_serializer.is_valid(raise_exception=True)
            category = category_serializer.save()
        elif category_id is not None:
            # Use existing category
            try:
                category = Category.objects.get(id=category_id)  # type: ignore
            except Category.DoesNotExist:  # type: ignore
                raise serializers.ValidationError(
                    {"category_id": f"Category with id {category_id} does not exist."}
                )
        else:
            raise serializers.ValidationError(
                {"category": "Either category_id or category_data must be provided."}
            )

        # Create product with the category
        validated_data["category"] = category
        return super().create(validated_data)

    def update(self, instance, validated_data):
        """Update product, updating category if needed."""
        category_id = validated_data.pop("category_id", None)
        category_data = validated_data.pop("category_data", None)

        # Handle category update or lookup
        if category_data:
            # Create new category
            category_serializer = CategoryCreateSerializer(data=category_data)
            category_serializer.is_valid(raise_exception=True)
            category = category_serializer.save()
            validated_data["category"] = category

        elif category_id is not None:
            # Use existing category
            try:
                category = Category.objects.get(id=category_id)  # type: ignore
                validated_data["category"] = category
            except Category.DoesNotExist:  # type: ignore
                raise serializers.ValidationError(
                    {"category_id": f"Category with id {category_id} does not exist."}
                )
        # If neither provided, keep existing category

        return super().update(instance, validated_data)

    def validate_name(self, value):
        if not value or not value.strip():
            raise serializers.ValidationError("Product name is required.")

        if len(value) > 100:
            raise serializers.ValidationError(
                "Product name must be 100 characters or fewer."
            )

        if not re.match(r"^[a-zA-Z\s]+$", value):
            raise serializers.ValidationError(
                "Product name must contain only letters and spaces."
            )
        return value.strip()

    def validate_price_cash(self, value):
        if not value:
            raise serializers.ValidationError("Price is required.")
        try:
            cleaned = str(value).replace("₵", "").replace(",", "").strip()
            price = float(cleaned)
            if price < 0:
                raise serializers.ValidationError("Price must be 0 or greater.")
        except ValueError:
            raise serializers.ValidationError("Price must be a valid number.")
        return value

    def validate_image_url(self, value):
        if value:
            url_validator = URLValidator()
            try:
                url_validator(value)
            except DjangoValidationError:
                raise serializers.ValidationError("Enter a valid URL.")
        return value or ""


# ============== ProductVariant Serializers ==============


class ProductVariantReadSerializer(serializers.ModelSerializer):
    """GET serializer for ProductVariant (list/retrieve)."""

    product_id = serializers.UUIDField(source="product.id", read_only=True)
    product_name = serializers.CharField(source="product.name", read_only=True)

    class Meta:
        model = ProductVariant
        fields = [
            "id",
            "product_id",
            "product_name",
            "size",
            "stock",
        ]
        read_only_fields = fields


class ProductVariantCreateSerializer(serializers.ModelSerializer):
    """POST serializer for creating/updating ProductVariant with validation."""

    product = serializers.PrimaryKeyRelatedField(
        queryset=Product.objects.all(), required=True  # type: ignore
    )

    class Meta:
        model = ProductVariant
        fields = [
            "id",
            "product",
            "size",
            "stock",
        ]
        read_only_fields = ["id"]
        extra_kwargs = {
            "size": {"required": True, "max_length": 50},
            "stock": {"required": True},
        }

    def validate_size(self, value):
        if not value or not value.strip():
            raise serializers.ValidationError("Size is required.")
        if len(value) > 50:
            raise serializers.ValidationError("Size must be 50 characters or fewer.")
        return value.strip()

    def validate_stock(self, value):
        if value is None or value == "":
            raise serializers.ValidationError("Stock is required.")
        try:
            stock = int(str(value).strip())
            if stock < 0:
                raise serializers.ValidationError("Stock must be 0 or greater.")
        except ValueError:
            raise serializers.ValidationError("Stock must be a valid integer.")
        return value


# ============== Reservation Serializers ==============


class ReservationReadSerializer(serializers.ModelSerializer):
    """GET serializer for Reservation (list/retrieve)."""

    class Meta:
        model = Reservation
        fields = [
            "id",
            "customer_name",
            "customer_contact",
            "status",
            "total_price",
            "created_at",
        ]
        read_only_fields = fields


class ReservationCreateSerializer(serializers.ModelSerializer):
    """POST serializer for creating/updating Reservation with validation."""

    class Meta:
        model = Reservation
        fields = [
            "id",
            "customer_name",
            "customer_contact",
            "status",
            "total_price",
            "created_at",
        ]
        read_only_fields = ["id", "created_at"]
        extra_kwargs = {
            "customer_name": {"required": True},
            "customer_contact": {"required": True},
            "status": {"required": False, "default": "PENDING"},
            "total_price": {"required": True},
        }

    def validate_customer_name(self, value):
        if not value or not value.strip():
            raise serializers.ValidationError("Customer name is required.")

        if len(value) > 100:
            raise serializers.ValidationError(
                "Customer name must be 100 characters or fewer."
            )

        if not re.match(r"^[a-zA-Z\s]+$", value):
            raise serializers.ValidationError(
                "Customer name must contain only letters and spaces."
            )

        return value.strip()

    def validate_customer_contact(self, value):
        if not value or not value.strip():
            raise serializers.ValidationError("Customer contact is required.")

        if len(value) > 15:
            raise serializers.ValidationError(
                "Customer contact must be 15 characters or fewer."
            )

        if not re.match(r"^[0-9\s\+]+$", value):
            raise serializers.ValidationError(
                "Customer contact must contain only numbers, + and spaces."
            )

        return value.strip()

    def validate_status(self, value):
        valid_statuses = ["PENDING", "COMPLETED", "CANCELLED"]

        if len(str(value)) > 10:
            raise serializers.ValidationError("Status must be 10 characters or fewer.")

        if value not in valid_statuses:
            raise serializers.ValidationError(
                f"Status must be one of: {', '.join(valid_statuses)}"
            )
        return value

    def validate_total_price(self, value):
        if not value:
            raise serializers.ValidationError("Total price is required.")
        try:
            cleaned = str(value).replace("₵", "").replace(",", "").strip()
            price = float(cleaned)
            if price < 0:
                raise serializers.ValidationError("Total price must be 0 or greater.")
        except ValueError:
            raise serializers.ValidationError("Total price must be a valid number.")
        return value
