from pydantic import BaseModel


class QuizeRequest(BaseModel):
    course_name: str
    topic_name: str
