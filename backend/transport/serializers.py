from rest_framework import serializers

from .models import (
    CargoItem,
    CraneAttachment,
    CraneRequest,
    CustomUser,
    JointRequest,
    TransportAttachment,
    TransportRequest,
)


class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = CustomUser
        fields = [
            'id',
            'username',
            'email',
            'first_name',
            'last_name',
            'role',
            'department',
            'cost_center',
            'is_staff',
        ]


class JointRequestSerializer(serializers.ModelSerializer):
    requester_details = UserSerializer(source='requester', read_only=True)

    class Meta:
        model = JointRequest
        fields = '__all__'


class CargoItemSerializer(serializers.ModelSerializer):
    class Meta:
        model = CargoItem
        fields = '__all__'


class TransportAttachmentSerializer(serializers.ModelSerializer):
    uploaded_by_name = serializers.CharField(source='uploaded_by.first_name', read_only=True)

    class Meta:
        model = TransportAttachment
        fields = '__all__'


class TransportRequestSerializer(serializers.ModelSerializer):
    requester_details = UserSerializer(source='requester', read_only=True)
    joint_requests = JointRequestSerializer(many=True, read_only=True)
    cargo_items = CargoItemSerializer(many=True, read_only=True)
    attachments = TransportAttachmentSerializer(many=True, read_only=True)

    class Meta:
        model = TransportRequest
        fields = '__all__'


class CraneAttachmentSerializer(serializers.ModelSerializer):
    uploaded_by_name = serializers.CharField(source='uploaded_by.first_name', read_only=True)

    class Meta:
        model = CraneAttachment
        fields = '__all__'


class CraneRequestSerializer(serializers.ModelSerializer):
    requester_details = UserSerializer(source='requester', read_only=True)
    attachments = CraneAttachmentSerializer(many=True, read_only=True)

    class Meta:
        model = CraneRequest
        fields = '__all__'
