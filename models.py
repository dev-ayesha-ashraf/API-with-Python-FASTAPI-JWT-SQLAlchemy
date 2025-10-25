import datetime
import sqlalchemy as sqlalchemy
import sqlalchemy.orm as orm
from passlib.hash import bcrypt
from python_backend.database import Base


class UserModel(Base):
    __tablename__ = "users"

    id = sqlalchemy.Column(sqlalchemy.Integer, primary_key=True, index=True)
    email = sqlalchemy.Column(sqlalchemy.String, unique=True, index=True)
    name = sqlalchemy.Column(sqlalchemy.String)
    phone = sqlalchemy.Column(sqlalchemy.String)
    password = sqlalchemy.Column(sqlalchemy.String)
    created_at = sqlalchemy.Column(sqlalchemy.DateTime, default=datetime.datetime.utcnow)
    posts = orm.relationship("PostModel", back_populates="user")

    def verify_password(self, password: str):
        return bcrypt.verify(password[:72].encode('utf-8'), self.password)

class PostModel(Base):
    __tablename__ = "posts"

    id = sqlalchemy.Column(sqlalchemy.Integer, primary_key=True, index=True)
    user_id = sqlalchemy.Column(sqlalchemy.Integer, sqlalchemy.ForeignKey("users.id"))
    post_title = sqlalchemy.Column(sqlalchemy.String, index=True)
    post_description = sqlalchemy.Column(sqlalchemy.String, index=True)
    image = sqlalchemy.Column(sqlalchemy.String)
    created_at = sqlalchemy.Column(sqlalchemy.DateTime, default=datetime.datetime.utcnow)
    user = orm.relationship("UserModel", back_populates="posts")
