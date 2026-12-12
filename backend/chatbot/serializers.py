from rest_framework import serializers
from .models import ChatSession,ChatMessage

class ChatMessageSerializer(serializers.Serializer):

    class Meta:
        model = ChatMessage
        fields = __all__
        fields = [
            "id",
            "role",
            "content",
            "sources",
            "created_at",
        ]

class ChatSessionSerializer(serializers.Serializer):

    messages = ChatMessageSerializer(many=True,read_only=True)

    class Meta:
        model = ChatSession
        fields = [
            "id",
            "title",
            "created_at",
            "updated_at",
            "messages",
        ]