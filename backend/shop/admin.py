
from django.contrib import admin
from .models import Reservation

"""class ReservationItemInline(admin.TabularInline):
    model = Reservation.items.through # type: ignore
    extra = 0
    readonly_fields = ['variant', 'quantity']
    
    @admin.action(description="Cancel and Return Stock")
    def mark_as_cancelled(self, request, queryset):
        for reservation in queryset:
            if reservation.status != 'CANCELLED':
                reservation.status = 'CANCELLED'
                reservation.save() # This triggers our release_stock logic
        self.message_user(request, "Selected reservations cancelled and stock returned.") # type: ignore

    @admin.action(description="Complete (Paid Cash)")
    def mark_as_completed(self, request, queryset):
        queryset.update(status='COMPLETED')
        self.message_user(request, "Marked as Paid & Delivered.") # type: ignore"""