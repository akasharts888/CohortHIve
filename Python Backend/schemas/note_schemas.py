from pydantic import BaseModel


class Summary(BaseModel):
    content: str
    note_id: str
    user_id: str


class ChatWithNote(BaseModel):
    note_id: str
    query: str


class EditNote(BaseModel):
    currentContent: str
    prompt: str
