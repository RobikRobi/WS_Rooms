import datetime

from pydantic import BaseModel, Field, ConfigDict


class RoomCreate(BaseModel):
    name: str = Field(min_length=1, description="Название комнаты, не пустое")


class RoomOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    created_at: datetime.datetime
    online: int = 0


class MessageOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    room_id: int
    username: str
    text: str
    created_at: datetime.datetime
