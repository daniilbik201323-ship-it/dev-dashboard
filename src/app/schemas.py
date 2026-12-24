from pydantic import BaseModel

class Urls(BaseModel):
    urls: list[str]