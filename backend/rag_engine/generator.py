
import os
from pathlib import Path
import time
from google.genai import errors 

from dotenv import load_dotenv
from google import genai


# Load environment variables
BASE_DIR = Path(__file__).resolve().parent.parent
ENV_PATH = BASE_DIR / ".env"

load_dotenv(ENV_PATH, override=True)


class LegalAnswerGenerator:

    def __init__(self):

        api_key = os.getenv("GEMINI_API_KEY")
        model_name = os.getenv(
            "GEMINI_MODEL",
            "gemini-3.8-flash"
        )

        print("Gemini environment file:", ENV_PATH)
        print("Environment file exists:", ENV_PATH.exists())
        print("Gemini API key loaded:", bool(api_key))
        print("Gemini model:", model_name)

        if not api_key:
            raise ValueError(
                "GEMINI_API_KEY is missing from backend/.env"
            )

        self.client = genai.Client(api_key=api_key)
        self.model_name = model_name

    def generate_answer(
        self,
        question,
        retrieved_chunks,
        history=None
    ):

        if not retrieved_chunks:
            return (
                "I could not find relevant information "
                "in the available IPC documents."
            )

        # Build retrieved legal context
        context_parts = []

        for index, chunk in enumerate(
            retrieved_chunks,
            start=1
        ):

            metadata = chunk.get("metadata", {})

            context_parts.append(
                f"""
                SOURCE {index}
                Metadata: {metadata}
                Content:
                {chunk.get("content", "")}
                """
            )

        context = "\n\n".join(context_parts)

        # Build conversation history
        history_text = ""

        if history:
            for message in history[-6:]:

                role = message.get("role", "")

                if role not in ["user", "assistant"]:
                    continue

                content = message.get("content", "")

                if content:
                    history_text += (
                        f"{role.upper()}: {content}\n"
                    )

        system_prompt = """
        You are ChatVocate, a legal information assistant.

        Answer questions using the provided legal context.

        RULES:

        1. Prioritize the retrieved legal documents.
        2. Never invent sections, punishments or legal facts.
        3. If the context is insufficient, say so.
        4. Explain legal provisions in simple language.
        5. Mention relevant IPC section numbers when supported.
        6. Distinguish document information from general explanation.
        7. Do not claim to be a lawyer.
        8. Recommend consulting a qualified lawyer for
           advice about an actual legal case.
        """

        prompt = f"""
        {system_prompt}

        CONVERSATION HISTORY:
        {history_text}

        RETRIEVED IPC DOCUMENTS:
        {context}

        USER QUESTION:
        {question}

        Provide a clear answer based on the retrieved documents.
        """

        # Generate answer using Gemini
        response = None

        for attempt in range(3):
            try:
                response = self.client.models.generate_content(
                    model=self.model_name,
                    contents=prompt
                )
                break

            except errors.ServerError as e:
                if getattr(e, "code", None) != 503 or attempt == 2:
                    raise

                wait_time = 2 ** (attempt + 1)

                print(
                    f"Gemini is temporarily unavailable. "
                    f"Retrying in {wait_time} seconds..."
                )

                time.sleep(wait_time)

        if response is None:
            raise RuntimeError("Gemini failed to generate a response.")

        if not response.text:
            raise RuntimeError("Gemini returned an empty response.")

        print("Gemini response received successfully.")

        return response.text