import json
import os

from dotenv import load_dotenv
from fastapi import APIRouter
from langchain_anthropic import ChatAnthropic
from langchain.prompts import ChatPromptTemplate, HumanMessagePromptTemplate, SystemMessagePromptTemplate
from langchain_community.chat_message_histories import (
    DynamoDBChatMessageHistory,
)
from langchain_core.messages import (
    AIMessage,
    HumanMessage,
    SystemMessage,
    BaseMessage,
)
from hackyeah_2025.routers.llm.models import UserInput
from hackyeah_2025.routers.llm.prompt import create_prompt

llm_router = APIRouter(prefix="/llm", tags=["llm"])
load_dotenv()

TEST_VAR = "HackYeah 2025"
llm = ChatAnthropic(
    model="claude-sonnet-4-20250514",
    temperature=0,
    max_tokens=1024,
    timeout=None,
    max_retries=2,
)


@llm_router.post("/completion")
async def llm_completion(user_input: UserInput):
    table_name = os.getenv("DYNAMODB_TABLE_NAME", "chat_history")
    history = DynamoDBChatMessageHistory(table_name=table_name, session_id=user_input.session_id)
    #user_input = "Co zrobic zeby miec wieksza emeryture?"
    prompt = create_prompt(user_input.user_input, history, user_input.user_info)
    response = llm.invoke(prompt)
    history.add_user_message(HumanMessage(content=user_input))
    history.add_ai_message(AIMessage(content=response.content))
    return {"response": json.dumps(response.content, indent=2, ensure_ascii=False)}


@llm_router.get("/history/{session_id}")
async def get_chat_history(session_id: str):
    table_name = os.getenv("DYNAMODB_TABLE_NAME", "chat_history")
    history = DynamoDBChatMessageHistory(table_name=table_name, session_id=session_id)
    messages = history.messages
    return {"history": messages}

