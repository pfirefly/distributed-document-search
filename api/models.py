from pydantic import BaseModel

class Document(BaseModel):
    tenant_id: str
    title: str
    content: str
