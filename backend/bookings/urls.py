from django.urls import path

from .views import BookingView, BulkGenerateSlotsView

urlpatterns = [
    path("", BookingView.as_view(), name="booking"),
    path("bulk-generate/", BulkGenerateSlotsView.as_view(), name="bulk-generate-slots"),
]
