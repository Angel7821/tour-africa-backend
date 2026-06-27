from rest_framework import serializers
from .models import User
from django.core.mail import EmailMultiAlternatives
from rest_framework_simplejwt.tokens import RefreshToken
from django.conf import settings
from django.urls import reverse
from .utils import token_generator
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer
from rest_framework.exceptions import AuthenticationFailed
from django.utils.http import urlsafe_base64_encode
from django.utils.encoding import force_bytes
from django.contrib.auth.tokens import default_token_generator
from django.utils.http import urlsafe_base64_decode
from django.utils.encoding import force_str
from django.contrib.auth import authenticate
class UserRegisterSerializer(serializers.ModelSerializer):
    password2 = serializers.CharField(write_only=True)

    class Meta:
        model = User
        fields = [
            "first_name",
            "last_name",
            "username",
            "email",
            "password",
            "password2",
            "phone_number",
            "country",
        ]
        extra_kwargs = {"password": {"write_only": True}}

    def validate(self, attrs):
        if attrs["password"] != attrs["password2"]:
            raise serializers.ValidationError("Passwords do not match")
        return attrs

    def create(self, validated_data):
        validated_data.pop("password2")

        request = self.context.get("request")

        user = User.objects.create(
            **validated_data,
            user_type="user",
            is_active=False,
            is_verified=False
        )
        user.set_password(validated_data["password"])  
        user.save()
        token = token_generator.make_token(user)
        
        
        uid = urlsafe_base64_encode(force_bytes(user.pk))
        verify_url = f"http://localhost:3000/verify-email/{uid}/{token}"
        
    
        verify_url = verify_url.replace("\n", "").replace("\r", "")

        text_content = f"Click to verify your account: {verify_url}"

        html_content = f"""
        <p>Click the button below to verify your account:</p>
        <p>
        <a href="{verify_url}"
            style="padding:10px 20px;
                    background:#4CAF50;
                    color:white;
                    text-decoration:none;
                    border-radius:5px;">
            Verify Account
        </a>
        </p>
        """

        email = EmailMultiAlternatives(
            subject="Verify your account",
            body=text_content,
            from_email=settings.EMAIL_HOST_USER,
            to=[user.email],
        )

        email.attach_alternative(html_content, "text/html")
        email.send()

        return user
    
    
        

class UserLoginSerializer(TokenObtainPairSerializer):
     username_field = "email"

     def validate(self, attrs):
        email = attrs.get("email")
        password = attrs.get("password")

        user = authenticate(username=email, password=password)

        if user is None:
            raise AuthenticationFailed("Invalid email or password")

        if not user.is_active:
            raise AuthenticationFailed("Account not active")

        refresh = self.get_token(user)

        return {
            "refresh": str(refresh),
            "access": str(refresh.access_token),
            "user": {
                "email": user.email,
                "username": user.username
            }
        }
    

class PasswordResetRequestSerializer(serializers.Serializer):
    email = serializers.EmailField()

    def validate_email(self, value):
        if not User.objects.filter(email=value).exists():
            raise serializers.ValidationError("User not found")
        return value

    def save(self):
        request = self.context.get("request")
        email = self.validated_data["email"]
        user = User.objects.get(email=email)

        uid = urlsafe_base64_encode(force_bytes(user.pk))
        token = default_token_generator.make_token(user)

        reset_url = f"http://localhost:3000/password-reset-confirm/{uid}/{token}"

        html_message = f"""
        <p>Reset your password</p>
        <a href="{reset_url}">Click here to reset</a>
        """

        email_msg = EmailMultiAlternatives(
            subject="Password Reset",
            body=f"Reset link: {reset_url}",
            from_email=settings.EMAIL_HOST_USER,
            to=[email],
        )

        email_msg.attach_alternative(html_message, "text/html")
        email_msg.send()

        return user 
    


class PasswordResetConfirmSerializer(serializers.Serializer):
    password = serializers.CharField(write_only=True)
   

    def save(self, uid, token):
        password = self.validated_data["password"]

        try:
            user_id = force_str(urlsafe_base64_decode(uid))
            user = User.objects.get(pk=user_id)

            if not default_token_generator.check_token(user, token):
                raise serializers.ValidationError("Invalid or expired token")

            user.set_password(password)
            user.save()

            return user

        except Exception:
            raise serializers.ValidationError("Invalid reset link")