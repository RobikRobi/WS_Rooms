from fastapi import APIRouter, WebSocket, WebSocketDisconnect, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from src.db import Session, get_session
from src.manager import manager
from src.models.chats import Room, Message
from src.schemas import RoomCreate, RoomOut, MessageOut


app = APIRouter(tags=["Chats"])


async def room_out(room: Room) -> RoomOut:
    return RoomOut(
        id=room.id,
        name=room.name,
        created_at=room.created_at,
        online=await manager.online(room.id),
    )


@app.post("/rooms", response_model=RoomOut)
async def create_room(data: RoomCreate, session: AsyncSession = Depends(get_session)):
    room = Room(name=data.name)
    session.add(room)
    await session.commit()
    await session.refresh(room)
    return await room_out(room)


@app.get("/rooms", response_model=list[RoomOut])
async def get_rooms(session: AsyncSession = Depends(get_session)):
    result = await session.scalars(select(Room).order_by(Room.created_at))
    return [await room_out(room) for room in result.all()]


@app.get("/rooms/{room_id}", response_model=RoomOut)
async def get_room(room_id: int, session: AsyncSession = Depends(get_session)):
    room = await session.get(Room, room_id)
    if room is None:
        raise HTTPException(status_code=404, detail="Комната не найдена")
    return await room_out(room)


@app.get("/rooms/{room_id}/messages", response_model=list[MessageOut])
async def get_messages(room_id: int, session: AsyncSession = Depends(get_session)):
    room = await session.get(Room, room_id)
    if room is None:
        raise HTTPException(status_code=404, detail="Комната не найдена")
    result = await session.scalars(
        select(Message).where(Message.room_id == room_id).order_by(Message.created_at)
    )
    return result.all()


@app.websocket("/ws/{room_id}")
async def connect(websocket: WebSocket, room_id: int, username: str = "anon"):
    async with Session() as session:
        room = await session.get(Room, room_id)
    if room is None:
        await websocket.close(code=1008)
        return

    await manager.connect(room_id, websocket)
    try:
        while True:
            text = await websocket.receive_text()
            async with Session() as session:
                session.add(Message(room_id=room_id, username=username, text=text))
                await session.commit()
            await manager.broadcast(room_id, f"{username}: {text}")
    except WebSocketDisconnect:
        pass
    finally:
        await manager.disconnect(room_id, websocket)
