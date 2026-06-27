from rest_framework import generics
from rest_framework_simplejwt.views import TokenObtainPairView
from rest_framework.decorators import api_view,permission_classes
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework_simplejwt.tokens import RefreshToken
from .models import User
from django.utils import timezone
from .utils import token_generator
from .serializers import UserRegisterSerializer,UserLoginSerializer,PasswordResetConfirmSerializer,PasswordResetRequestSerializer
from django.http import JsonResponse
from django.utils.http import urlsafe_base64_decode
from django.utils.encoding import force_str
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status



# REGISTER
class UserRegisterView(generics.CreateAPIView):
    queryset = User.objects.all()
    serializer_class = UserRegisterSerializer
    
    def get_serializer_context(self):
        return {"request": self.request}

# LOGIN (JWT)


class UserLoginView(TokenObtainPairView):
    serializer_class = UserLoginSerializer
    

    def post(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        data = serializer.validated_data

        response = Response({
            "message": "Login successful",
            "access": data["access"],
            "refresh": data["refresh"],
        })
        print("RESPONSE:", response.data)
        return response


# LOGOUT
@api_view(["POST"])
@permission_classes([IsAuthenticated])
def user_logout_view(request):
    try:
        refresh = request.data["refresh"]
        token = RefreshToken(refresh)
        token.blacklist()

        response = Response({"message": "Logged out successfully"})
        print("RESPONSE:", response.data)
        return response
    except Exception:
        return Response({"error": "Invalid token"}, status=400)
    

def verify_email(request, uid, token):

    if uid == "undefined" or token == "undefined":
        return JsonResponse({"error": "Invalid verification link"}, status=400)

    try:
        uid = force_str(urlsafe_base64_decode(uid))
    except Exception:
        return JsonResponse({"error": "Invalid UID format"}, status=400)

    user = User.objects.filter(pk=uid).first()

    if not user:
        return JsonResponse({"error": "User not found"}, status=404)

    if user.verification_used:
        return JsonResponse({"error": "Link already used"}, status=400)

    if token_generator.check_token(user, token):

        user.is_verified = True
        user.is_active = True
        user.verification_used = True  # 🔥 FIX IMPORTANT
        user.save()
        return JsonResponse({"message": "Email verified successfully"})

    return JsonResponse({"error": "Invalid or expired token"}, status=400)

# 
# def verify_email(request, uid, token):
    
#     if uid == "undefined" or token == "undefined":
#         return JsonResponse(
#             {"error": "Invalid verification link"},
#             status=400
#         )

#     try:
#         uid = force_str(urlsafe_base64_decode(uid))
#     except Exception:
#         return JsonResponse(
#             {"error": "Invalid UID format"},
#             status=400
#         )

#     user = User.objects.filter(pk=uid).first()

#     if not user:
#         return JsonResponse({"error": "User not found"}, status=404)
#     if user.verification_used:
#         return Response({"detail": "Link already used"}, status=400)
#     if token_generator.check_token(user, token):
#         user.is_verified = True
#         user.is_active = True
#         user.verification_used = True  # 🔥 FIX IMPORTANT
#         user.save()
        
#         return JsonResponse({"message": "Email verified successfully"})

#     return JsonResponse({"error": "Invalid token"}, status=400)

class PasswordResetRequestView(APIView):
    def post(self, request):
        serializer = PasswordResetRequestSerializer(data=request.data, context={"request": request})
        if serializer.is_valid():
            serializer.save()
            return Response({"message": "Reset email sent"})
        return Response(serializer.errors, status=400)


class PasswordResetConfirmView(APIView):
    permission_classes = [AllowAny]
    def post(self, request, uid, token):
        serializer = PasswordResetConfirmSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save(uid, token)
            return Response({"message": "Password reset successful"})
        return Response(serializer.errors, status=400)
    
