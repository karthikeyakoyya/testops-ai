from rest_framework import generics, permissions
from .serializers import UserSerializer


class MeView(generics.RetrieveAPIView):
    """GET /api/v1/accounts/me/ — returns the currently authenticated user's profile.
    Frontend calls this right after login to know the user's role (engineer/manager/viewer)
    and display name, without needing to decode the JWT payload client-side."""
    serializer_class = UserSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_object(self):
        return self.request.user
