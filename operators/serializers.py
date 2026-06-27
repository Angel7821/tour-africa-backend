from rest_framework import serializers
from django.contrib.auth import get_user_model
from .models import Operator


User = get_user_model()


class OperatorSerializer(serializers.ModelSerializer):
    email = serializers.EmailField(
        source="user.email",
        read_only=True
    )

    class Meta:
        model = Operator
        fields = [
            "id",
            "email",
            "company_name",
            "license_number",
            "contact_person",
            "phone_number",
            "business_address",
            "description",
            "created_at",
        ]


class OperatorRegistrationSerializer(serializers.ModelSerializer):
    email = serializers.EmailField()
    password = serializers.CharField(write_only=True)
    password2 = serializers.CharField(write_only=True)

    class Meta:
        model = Operator
        fields = [
            "email",
            "password",
            "password2",
            "company_name",
            "license_number",
            "contact_person",
            "phone_number",
            "business_address",
            "description",
        ]

    def validate(self, attrs):
        if attrs["password"] != attrs["password2"]:
            raise serializers.ValidationError(
                {"password": "Passwords do not match"}
            )

        if User.objects.filter(email=attrs["email"]).exists():
            raise serializers.ValidationError(
                {"email": "Email already exists"}
            )

        return attrs

    def create(self, validated_data):
        email = validated_data.pop("email").lower()
        password = validated_data.pop("password")
        validated_data.pop("password2")
        
    
        user = User.objects.create_user(
            username=email,
            email=email,
            password=password,
            user_type="operator"
        )

        operator = Operator.objects.create(
            user=user,
            **validated_data
        )

        return operator
    
        
class OperatorUpdateSerializer(serializers.ModelSerializer):

    class Meta:
        model = Operator
        fields = [
            "company_name",
            "license_number",
            "contact_person",
            "phone_number",
            "business_address",
            "description",
        ]
        

        