from django.conf import settings
from django.core.mail import send_mail
from django.contrib.auth import get_user_model
from rest_framework import serializers

User = get_user_model()

class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ["id", "username", "email", "first_name", "last_name", "role"]
        read_only_fields = ["id", "role"]  # Non-admins cannot set role via this serializer

    def to_representation(self, instance):
        data = super().to_representation(instance)
        request = self.context.get("request")
        if request and request.user.is_authenticated and request.user.is_admin:
            # Admins can see role (already included) — keeping as is
            pass
        else:
            # For regular users, keep role visible but immutable (per requirements)
            pass
        return data


class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, min_length=8)

    class Meta:
        model = User
        fields = ["id", "username", "email", "first_name", "last_name", "password"]
        read_only_fields = ["id"]

    def create(self, validated_data):
        # Always force default role = user
        user = User.objects.create_user(
            username=validated_data["username"],
            email=validated_data.get("email", ""),
            first_name=validated_data.get("first_name", ""),
            last_name=validated_data.get("last_name", ""),
            password=validated_data["password"],
        )
        # Send welcome email
        if user.email:
            subject = "Welcome to our app"
            message = f"Hi {user.first_name or user.username},\n\nWelcome! Your account has been created successfully."
            send_mail(subject, message, settings.DEFAULT_FROM_EMAIL, [user.email], fail_silently=True)
        return user


class RoleUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ["role"]

    def validate(self, attrs):
        request = self.context.get("request")
        if not request or not request.user.is_authenticated or not request.user.is_admin:
            raise serializers.ValidationError("Only admins can change user roles.")
        return attrs
