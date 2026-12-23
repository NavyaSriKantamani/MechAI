
import logging
import os

from typing import Literal
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from openai import OpenAIError

from ai_assistant import get_ai_response
from database import (
    init_db,
    create_conversation,
    update_conversation,
    get_all_conversations,
    get_conversation,
    delete_conversation
)
from routes.calculators import router as calculator_router


# =========================================
# LOGGING CONFIGURATION
# =========================================

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)

logger = logging.getLogger("mechai")


# =========================================
# DATABASE LIFESPAN
# =========================================

@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    logger.info("MechAI database initialized successfully.")
    yield


# =========================================
# FASTAPI APPLICATION
# =========================================

app = FastAPI(
    title="MechAI - Mechanical Engineering Formula Solver",
    description="AI-powered mechanical engineering calculation API",
    version="1.2.0",
    lifespan=lifespan
)

# Register calculator routes.
app.include_router(calculator_router)


# =========================================
# CORS CONFIGURATION
# =========================================

frontend_origins = [
    origin.strip()
    for origin in os.getenv(
        "FRONTEND_ORIGINS",
        "http://localhost:5173,http://127.0.0.1:5173"
    ).split(",")
    if origin.strip()
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=frontend_origins,
    allow_credentials=True,
    allow_methods=["GET", "POST", "DELETE", "OPTIONS"],
    allow_headers=["Content-Type", "Authorization"],
)


# =========================================
# AI ASSISTANT INPUT MODELS
# =========================================

class ChatMessage(BaseModel):
    role: Literal["user", "assistant"]
    content: str = Field(min_length=1, max_length=6000)


class AssistantChatInput(BaseModel):
    messages: list[ChatMessage] = Field(
        min_length=1,
        max_length=20
    )

    conversation_id: int | None = Field(
        default=None,
        gt=0
    )


# =========================================
# HOME API
# =========================================

@app.get("/")
def home():
    return {
        "message": "MechAI backend is running!",
        "status": "success"
    }


# =========================================
# AI ENGINEERING ASSISTANT
# =========================================

@app.post("/api/assistant/chat")
def assistant_chat(data: AssistantChatInput):

    if data.messages[-1].role != "user":
        raise HTTPException(
            status_code=400,
            detail="The latest message must be from the user."
        )

    try:
        chat_messages = [
            message.model_dump()
            for message in data.messages
        ]

        # Check whether this is an existing conversation.

        if data.conversation_id is not None:

            existing_conversation = get_conversation(
                data.conversation_id
            )

            if existing_conversation is None:
                raise HTTPException(
                    status_code=404,
                    detail="Conversation not found."
                )

        # Get AI response.

        ai_response = get_ai_response(chat_messages)

        answer = ai_response.get("reply")
        calculation = ai_response.get("calculation")

        if not isinstance(answer, str) or not answer.strip():
            raise HTTPException(
                status_code=502,
                detail="The AI returned an empty response."
            )

        # Add AI response to conversation.

        complete_messages = chat_messages + [
            {
                "role": "assistant",
                "content": answer
            }
        ]

        # Save new conversation or update existing one.

        if data.conversation_id is None:

            conversation_id = create_conversation(
                complete_messages
            )

        else:

            update_conversation(
                data.conversation_id,
                complete_messages
            )

            conversation_id = data.conversation_id

        logger.info(
            "Conversation %s saved successfully.",
            conversation_id
        )

        return {
            "reply": answer,
            "calculation": calculation,
            "conversation_id": conversation_id,
            "status": "success"
        }

    except HTTPException:
        raise

    except ValueError as error:
        logger.warning("Invalid assistant request: %s", error)

        raise HTTPException(
            status_code=400,
            detail=str(error)
        )

    except OpenAIError:
        logger.exception("AI service communication failed")

        raise HTTPException(
            status_code=502,
            detail="Unable to communicate with the AI service. Please try again."
        )

    except Exception:
        logger.exception("Unexpected assistant error")

        raise HTTPException(
            status_code=500,
            detail="An unexpected error occurred while processing your question."
        )


# =========================================
# CHAT HISTORY APIs
# =========================================

# GET ALL CONVERSATIONS

@app.get("/api/conversations")
def list_conversations():

    return {
        "conversations": get_all_conversations(),
        "status": "success"
    }


# GET ONE CONVERSATION

@app.get("/api/conversations/{conversation_id}")
def read_conversation(conversation_id: int):

    conversation = get_conversation(conversation_id)

    if conversation is None:
        raise HTTPException(
            status_code=404,
            detail="Conversation not found."
        )

    return {
        "conversation": conversation,
        "status": "success"
    }


# DELETE CONVERSATION

@app.delete("/api/conversations/{conversation_id}")
def remove_conversation(conversation_id: int):

    deleted = delete_conversation(conversation_id)

    if not deleted:
        raise HTTPException(
            status_code=404,
            detail="Conversation not found."
        )

    return {
        "message": "Conversation deleted successfully.",
        "status": "success"
    }
