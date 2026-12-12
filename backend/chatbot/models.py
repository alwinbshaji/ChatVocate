from django.db import models

class ChatSession(models.Model):
    title = models.CharField(max_length=255,default="New chat")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.title

class ChatMessage(models.Model):

    ROLE_CHOICES =[
        ("user",'User'),
        ("assistant","Assistant"),
    ]

    session = models.ForeignKey(
        ChatSession,
        on_delete=models.CASCADE,
        related_name="messages"
    )

    role = models.CharField(
        max_length=20,
        choices = ROLE_CHOICES
    )

    content = models.TextField()
    source = models.JSONField(default=list,blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["created_at"]

    def __str__(self):
        return f"{self.role}: {self.content[:50]}"
