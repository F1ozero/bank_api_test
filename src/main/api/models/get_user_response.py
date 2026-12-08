from src.main.api.models.base_model import BaseModel


class GetUserResponse(BaseModel):
    id: int
    username: str
    role: str