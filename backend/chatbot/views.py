
# from rest_framework.decorators import api_view
# from rest_framework.response import Response
# from rest_framework import status

# from .models import ChatSession, ChatMessage
# from .serializers import ChatSessionSerializer

# from rag_engine.pipeline import LegalRAGPipeline


# # Initialize RAG pipeline once when Django loads this module
# rag_pipeline = None


# def get_rag_pipeline():
#     global rag_pipeline

#     if rag_pipeline is None:
#         rag_pipeline = LegalRAGPipeline()

#     return rag_pipeline


# @api_view(["GET"])
# def health_check(request):
#     return Response({
#         "status": "success",
#         "message": "ChatVocate backend is running!",
#         "project": "ChatVocate",
#         "version": "1.0"
#     })


# @api_view(["POST"])
# def chat(request):

#     question = request.data.get("question", "").strip()
#     session_id = request.data.get("session_id")

#     # Validate question
#     if not question:
#         return Response(
#             {"error": "Question cannot be empty."},
#             status=status.HTTP_400_BAD_REQUEST
#         )

#     # Get existing session or create a new one
#     if session_id:
#         try:
#             session = ChatSession.objects.get(id=session_id)
#         except ChatSession.DoesNotExist:
#             return Response(
#                 {"error": "Chat session not found."},
#                 status=status.HTTP_404_NOT_FOUND
#             )
#     else:
#         session = ChatSession.objects.create(
#             title=question[:50]
#         )

#     # Save user message
#     user_message = ChatMessage.objects.create(
#         session=session,
#         role="user",
#         content=question
#     )

#     # Retrieve conversation history
#     previous_messages = session.messages.exclude(
#         id=user_message.id
#     ).order_by("created_at")

#     history = [
#         {
#             "role": message.role,
#             "content": message.content
#         }
#         for message in previous_messages
#     ]

#     try:
#         # Call RAG pipeline
#         pipeline = get_rag_pipeline()

#         result = pipeline.ask(
#             question=question,
#             history=history
#         )

#         answer = result.get("answer", "")
#         sources = result.get("sources", [])

#         if not answer:
#             raise ValueError("The RAG pipeline returned an empty answer.")

#         # Save assistant response
#         assistant_message = ChatMessage.objects.create(
#             session=session,
#             role="assistant",
#             content=answer,
#             source=sources
#         )

#         session.save()

#         return Response({
#             "session_id": session.id,
#             "question": user_message.content,
#             "answer": assistant_message.content,
#             "sources": sources
#         }, status=status.HTTP_200_OK)

#     except Exception as e:

#         return Response(
#             {
#                 "error": "Unable to generate an answer.",
#                 "details": str(e)
#             },
#             status=status.HTTP_500_INTERNAL_SERVER_ERROR
#         )


# @api_view(["GET"])
# def chat_history(request):

#     sessions = ChatSession.objects.all().order_by("-updated_at")

#     serializer = ChatSessionSerializer(
#         sessions,
#         many=True
#     )

#     return Response(serializer.data)


# @api_view(["GET", "DELETE"])
# def chat_session_detail(request, session_id):

#     try:
#         session = ChatSession.objects.get(id=session_id)
#     except ChatSession.DoesNotExist:
#         return Response(
#             {"error": "Chat session not found."},
#             status=status.HTTP_404_NOT_FOUND
#         )

#     if request.method == "DELETE":
#         session.delete()

#         return Response(
#             {"message": "Chat session deleted successfully."},
#             status=status.HTTP_200_OK
#         )

#     serializer = ChatSessionSerializer(session)

#     return Response(serializer.data)
