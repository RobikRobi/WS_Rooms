import asyncio

from fastapi import WebSocket

from src.redis_client import redis_client


class ConnectionManager:
    def __init__(self):
        # Локальные WebSocket-подключения этого процесса по комнатам
        self.active_rooms: dict[int, list[WebSocket]] = {}
        self._listeners: dict[int, asyncio.Task] = {}

    def _online_key(self, room_id: int) -> str:
        return f"room:{room_id}:online"

    def _channel(self, room_id: int) -> str:
        return f"room:{room_id}"

    async def connect(self, room_id: int, websocket: WebSocket):
        await websocket.accept()
        self.active_rooms.setdefault(room_id, []).append(websocket)
        await redis_client.incr(self._online_key(room_id))
        if room_id not in self._listeners:
            self._listeners[room_id] = asyncio.create_task(self._listen(room_id))

    async def disconnect(self, room_id: int, websocket: WebSocket):
        if room_id in self.active_rooms and websocket in self.active_rooms[room_id]:
            self.active_rooms[room_id].remove(websocket)
            await redis_client.decr(self._online_key(room_id))
            if not self.active_rooms[room_id]:
                del self.active_rooms[room_id]
                listener = self._listeners.pop(room_id, None)
                if listener:
                    listener.cancel()

    async def online(self, room_id: int) -> int:
        value = await redis_client.get(self._online_key(room_id))
        return int(value) if value else 0

    async def broadcast(self, room_id: int, message: str):
        # Публикация в Redis: сообщение получат все экземпляры приложения
        await redis_client.publish(self._channel(room_id), message)

    async def _listen(self, room_id: int):
        pubsub = redis_client.pubsub()
        await pubsub.subscribe(self._channel(room_id))
        try:
            async for event in pubsub.listen():
                if event["type"] == "message":
                    for websocket in self.active_rooms.get(room_id, []):
                        await websocket.send_text(event["data"])
        except asyncio.CancelledError:
            pass
        finally:
            await pubsub.unsubscribe(self._channel(room_id))
            await pubsub.close()


manager = ConnectionManager()
