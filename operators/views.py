from urllib import request

from django.shortcuts import render
from rest_framework import generics, status
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from rest_framework.views import APIView

from .models import Operator
from .serializers import (
    
    OperatorSerializer,
    OperatorRegistrationSerializer,
    OperatorUpdateSerializer
)
from rest_framework.permissions import BasePermission
from rest_framework_simplejwt.views import TokenObtainPairView

class IsOperator(BasePermission):
    def has_permission(self, request, view):
        return (
            request.user.is_authenticated and
            hasattr(request.user, "operator_profile") and
            request.user.operator_profile is not None
        )


class OperatorRegisterView(generics.CreateAPIView):
    serializer_class = OperatorRegistrationSerializer

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        operator = serializer.save()
        return Response({
            "message": "Operator created successfully",
            "operator": OperatorSerializer(operator).data
        }, status=status.HTTP_201_CREATED)
class OperatorProfileView(generics.RetrieveAPIView):
    serializer_class = OperatorSerializer
    permission_classes = [IsAuthenticated, IsOperator]

    def get_object(self):
        return self.request.user.operator_profile
    
class OperatorUpdateView(generics.UpdateAPIView):
    serializer_class = OperatorUpdateSerializer
    permission_classes = [IsAuthenticated, IsOperator]

    def get_object(self):
        return self.request.user.operator_profile
    
class OperatorDashboardView(APIView):
    permission_classes = [IsAuthenticated, IsOperator]

    def get(self, request):
        operator = request.user.operator_profile

        return Response({
            "message": f"Welcome {operator.company_name}",
            "operator_id": operator.id
        })





