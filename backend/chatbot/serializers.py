
from rest_framework import serializers
from .models import ChatSession, ChatMessage


class ChatMessageSerializer(serializers.ModelSerializer):

    # API field "sources" maps to model field "source"
    sources = serializers.JSONField(source="source", read_only=True)

    class Meta:
        model = ChatMessage
        fields = [
            "id",
            "role",
            "content",
            "sources",
            "created_at",
        ]


class ChatSessionSerializer(serializers.ModelSerializer):

    messages = ChatMessageSerializer(many=True, read_only=True)

    class Meta:
        model = ChatSession
        fields = [
            "id",
            "title",
            "created_at",
            "updated_at",
            "messages",
        ]
