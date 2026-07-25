from pydantic import BaseModel

# Request model
class TicketRequest(BaseModel):
    query: str
