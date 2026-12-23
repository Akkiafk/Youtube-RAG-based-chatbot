from pydantic import BaseModel, Field


class VideoRequest(BaseModel):
    url: str = Field(min_length=1)


class VideoResponse(BaseModel):
    session_id: str
    video_id: str
    message: str


class ChatRequest(BaseModel):
    session_id: str
    question: str = Field(min_length=1)


class ChatResponse(BaseModel):
    answer: str


class SummaryRequest(BaseModel):
    session_id: str


class SummaryResponse(BaseModel):
    summary: str

class ClearHistoryRequest(BaseModel):
    session_id: str