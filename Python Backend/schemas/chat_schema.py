from pydantic import BaseModel, Field


class suggestRequest(BaseModel):
    userMsg: str
    botMsg: str


class NeedsUserDataResponse(BaseModel):
    needs_user_data: bool = Field(
        description="Does this query need the student's learning data?"
    )
