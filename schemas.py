import pydantic as pydantic
import datetime as datetime

class UserBase(pydantic.BaseModel):
    email: str
    name: str
    phone: str

class UserRequest(UserBase):
    password: str

    model_config = {
        "from_attributes": True
    }

class UserResponse(UserBase):
    id: int
    created_at: datetime.datetime

    model_config = {
        "from_attributes": True
    }

class PostBase(pydantic.BaseModel):
    post_title: str
    post_description: str
    image: str

class PostRequest(PostBase):
    pass

    model_config = {"from_attributes": True}

class PostResponse(PostBase):
    id: int
    user_id: int
    created_at: datetime.datetime

    model_config = {"from_attributes": True}