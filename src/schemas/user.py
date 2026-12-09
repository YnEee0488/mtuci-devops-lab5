from pydantic import BaseModel


class CreateUser(BaseModel):
    name: str
    email: str


class UserInfo(CreateUser):
    id: int
