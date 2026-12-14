from datetime import datetime
from pydantic import BaseModel, ConfigDict


class TicketDetails(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: str
    subject: str
    description: str
    category: str
    priority: str
    status: str
    created_at: datetime
