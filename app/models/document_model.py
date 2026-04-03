from pydantic import BaseModel
from typing import List, Dict

class Block(BaseModel):
    type: str   # text / image (extend later)
    content: str

class Section(BaseModel):
    title: str
    blocks: List[Block]

class DocumentResponse(BaseModel):
    status: str
    data: Dict[str, Section]