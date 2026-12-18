import hashlib
from collections import OrderedDict

from app.schemas.chat import ChatResponse


def cache_key(masked_text: str, summary: str) -> str:
    return hashlib.sha256(f"{masked_text}\x1f{summary}".encode()).hexdigest()


class ResponseCache:
    def __init__(self, max_size: int = 256):
        self.max_size = max_size
        self._data: OrderedDict[str, ChatResponse] = OrderedDict()
        self.hits = 0
        self.misses = 0

    def get(self, key: str) -> ChatResponse | None:
        value = self._data.get(key)
        if value is None:
            self.misses += 1
            return None
        self._data.move_to_end(key)
        self.hits += 1
        return value

    def put(self, key: str, value: ChatResponse) -> None:
        self._data[key] = value
        self._data.move_to_end(key)
        while len(self._data) > self.max_size:
            self._data.popitem(last=False)

    def __len__(self) -> int:
        return len(self._data)


response_cache = ResponseCache()
