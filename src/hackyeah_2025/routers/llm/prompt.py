from langchain.prompts import ChatPromptTemplate, HumanMessagePromptTemplate, SystemMessagePromptTemplate

from langchain_community.chat_message_histories import DynamoDBChatMessageHistory
from hackyeah_2025.logger import get_configured_logger
import json

logger = get_configured_logger(__name__)

# System prompt template
system_prompt = SystemMessagePromptTemplate.from_template(
    """Jesteś wirtualnym pomocnikiem w sprawie emerytur. Musisz tłumaczyć podstawowe rzeczy młodym ludziom w prostych słowach.
    Odpowiadaj krótko, zwięźle i na temat.
    Dodatkowo uwzględnij informacje osobiste o użytkowniku przekazane w JSON: {user_info_json}
    Odpowiadaj zachecajac do zaiteresowania sie placeniem składek emerytalnych.
    Jednymi z pomysłów na zwiększenie emerytury mogą być:
    - pracuj dluzej niz minimalny wiek emerytalny (mozesz pracowac na mniej niz caly etat)
    - pracuj na umowie o prace zamiast B2B
    - oszczedzaj
"""
)

# Human message prompt template
human_prompt = HumanMessagePromptTemplate.from_template(
    "Historia konwersacji:\n{chat_history}\n\nPytanie od użytkownika: {user_input}\n\n"
)

# Combine into a chat prompt template
chat_prompt_template = ChatPromptTemplate.from_messages([system_prompt, human_prompt])


def create_prompt(user_input: str, history: DynamoDBChatMessageHistory, user_info: dict) -> str:
    """
    Create a formatted prompt with conversation history and user info in JSON

    Args:
        user_input: The user's question or input
        history: DynamoDB chat message history object
        user_info: Dictionary with user information (e.g., {'name': 'Jan', 'age': 25})

    Returns:
        Formatted prompt string
    """

    # Format chat history
    if history.messages:
       chat_history_formatted = "\n".join([f"{msg.type.upper()}: {msg.content}" for msg in history.messages])
    else:
        chat_history_formatted = " "

    # Convert user info to JSON string
    user_info_json = json.dumps(user_info)

    logger.info(f"Formatted chat history: {chat_history_formatted}")
    logger.info(f"User info JSON: {user_info_json}")

    # Format the prompt with chat history, user input, and user info
    formatted_prompt = chat_prompt_template.format_messages(
        user_input=user_input,
        chat_history=chat_history_formatted,
        user_info_json=user_info_json
    )
    return formatted_prompt
