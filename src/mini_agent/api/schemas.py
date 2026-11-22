from pydantic import BaseModel, Field, ConfigDict
from typing import Literal

MAX_MESSAGE_CHARS = 2000

class RunRequest(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True, extra='forbid')
    message : str = Field(min_length=1, max_length=MAX_MESSAGE_CHARS)

class RunResponse(BaseModel):
    request_id : str
    status : Literal['success', 'incomplete']
    answer : str | None
    termination : str
    tool_calls : int

class ErrorResponse(BaseModel):
    request_id : str
    error : str
    detail : str