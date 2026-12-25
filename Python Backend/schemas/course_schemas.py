from pydantic import BaseModel, ValidationError, Field
from typing import Optional, List


class NewTopic(BaseModel):
    course_name: str
    topic_names: List[str] = []


class ChatRequest(BaseModel):
    user_input: str
    user_id: str
    session_id: str
    file_id: Optional[bool] = None


class LearningResponse(BaseModel):
    new_topic: str = Field(description="The name of the new topic to be learned")
    explanation: str = Field(
        description="A beginner-friendly, thorough explanation of the topic"
    )
