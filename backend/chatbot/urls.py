from django.urls import path
from . import views

urlpatterns = [
    path('health/',views.health_check, name='health_check'),
    path('chat/',views.chat ,name="chat"),
    path('history/',views.chat_history,name="chat_history"),
    path("history/<int:session_id>",views.chat_session_detail,name="chat_session_detail"),

]