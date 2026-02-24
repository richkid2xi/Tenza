from rest_framework_simplejwt.authentication import JWTAuthentication
from rest_framework_simplejwt.exceptions import InvalidToken, TokenError

class CustomJWTAuthentication(JWTAuthentication):
    
    """
    Authenticate using access JWT from HttpOnly cookies.
    Must not raise on missing/expired tokens.
    """

    def authenticate(self, request):

        access_token = request.COOKIES.get("access_token")

        if not access_token:
            print("No access token in cookies")
            return None

        try:
            validated_token = self.get_validated_token(access_token)
        except (InvalidToken, TokenError) as e:
            # IMPORTANT: skip auth instead of raising
            # print("Invalid or expired token:", str(e))
            return None

        user = self.get_user(validated_token)
        #print(user)
        return (user, validated_token)
