from pydantic import BaseModel, Field, BeforeValidator
from typing import List, Optional, Annotated

PyObjectId = Annotated[str, BeforeValidator(str)]

class Publication(BaseModel):
    id: Optional[PyObjectId] = Field(alias="_id", default=None)
    title: str
    authors: List[str]
    publication_date: str
    summary: str
    full_text: Optional[str] = None

    class Config:
        populate_by_name = True
        arbitrary_types_allowed = True
        json_encoders = {PyObjectId: str}