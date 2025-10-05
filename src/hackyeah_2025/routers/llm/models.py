from pydantic import BaseModel, Field


class UserInput(BaseModel):
    user_input: str = Field(..., description="The input provided by the user")
    session_id: str = Field(..., description="The session ID for tracking the conversation")
    user_info: dict = Field(..., description="Dictionary containing user information, e.g., {'name': 'Jan', 'age': 25}")
