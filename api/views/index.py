from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework import status


class APIStatusView(APIView):
    """
    get:
    Returns a message indicating that the API is up and running.

    Useful for monitoring or testing if the backend is live.

    Example Response:
    {
        "message": "API is working 🚀",
        "status": "success"
    }
    """

    def get(self, request):
        """
        Handle GET request and return API health status.
        """
        return Response({
            "message": "API is working 🚀",
            "status": "success"
        }, status=status.HTTP_200_OK)
