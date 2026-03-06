from datetime import datetime, timedelta, time
from ..models import TimeSlot


def bulk_generate_slots(
    start_date, end_date, day_of_week, start_time_obj, end_time_obj, duration_mins=60
):
    """
    start_date/end_date: date objects
    day_of_week: int (0=Mon, 5=Sat)
    start_time_obj/end_time_obj: time objects
    """
    slots_created = 0
    current_date = start_date

    while current_date <= end_date:
        if current_date.weekday() == day_of_week:
            # Combine date and time into a datetime object
            current_slot_start = datetime.combine(current_date, start_time_obj)
            final_stop_time = datetime.combine(current_date, end_time_obj)

            while (
                current_slot_start + timedelta(minutes=duration_mins) <= final_stop_time
            ):
                # Check for existing slots at this exact time to avoid duplicates
                if not TimeSlot.objects.filter(start_time=current_slot_start).exists():  # type: ignore
                    TimeSlot.objects.create(  # type: ignore
                        start_time=current_slot_start,
                        end_time=current_slot_start + timedelta(minutes=duration_mins),
                    )
                    slots_created += 1

                # Move to the next block
                current_slot_start += timedelta(minutes=duration_mins)

        current_date += timedelta(days=1)

    return slots_created
