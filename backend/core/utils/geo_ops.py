
from django.contrib.gis.geoip2 import GeoIP2


def get_user_location(ip_address: str) -> dict:

    """
    Get the geographical location of a user based on their IP address.

    Args:
        ip_address (str): The IP address of the user.

    Returns:
        dict: A dictionary containing location details such as country, city, latitude, and longitude.
              Returns an empty dictionary if the location cannot be determined.
    """
    geoip = GeoIP2()
    try:
        location = geoip.city(ip_address)
        return {
            'country': location.get('country_name'),
            'city': location.get('city'),
            'country_code': location.get('country_code'),
            'latitude': location.get('latitude'),
            'longitude': location.get('longitude'),
        }
    except Exception:
        return {}