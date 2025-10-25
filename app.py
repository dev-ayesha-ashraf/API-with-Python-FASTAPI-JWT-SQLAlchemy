from http.client import responses

import fastapi as fastapi
import sqlalchemy.orm as orm
import fastapi.security as security
from sqlalchemy.util import await_only
from fastapi.middleware.cors import CORSMiddleware
import schemas as schemas
import services as services
import models as models
from database import engine
from typing import List

app = fastapi.FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origin = ["*"],
    allow_credentials = True,
    allow_Methods= ["GET", "POST" , "PUT" , "PATCH" , "DELETE"],
    allow_headers = ["*"],
)

models.Base.metadata.create_all(bind=engine)
@app.post("/api/v1/users")
async def register_user (
        user: schemas.UserRequest,
        db: orm.Session = fastapi.Depends(services.get_db)
):
    # CHECK IF USER WITH EMAIL ALREADY EXISTS

    db_user = await services.get_user_by_email(email = user.email ,db = db)
    if db_user:
        raise fastapi.HTTPException(status_code = 400 , detail = "Email already registered! Try another email")

    db_user = await services.create_user(user = user , db = db)
    return await services.create_token(user = db_user)

@app.post("/api/v1/login")
async def login_user(
        form_data: security.OAuth2PasswordRequestForm = fastapi.Depends(),
        db: orm.Session = fastapi.Depends(services.get_db)
):
    db_user = await services.login(email = form_data.username,
                                               password = form_data.password,
                                               db=db)

    if not db_user:
        raise fastapi.HTTPException(status_code = 401 , detail = "Invalid Credentials")

    return await services.create_token(db_user)

@app.get("/api/users/get_user")
async def get_user (user: schemas.UserResponse = fastapi.Depends(services.current_user)):
    return user

@app.post("/api/v1/posts" , response_model=schemas.PostResponse)
async def create_post (
    post_request: schemas.PostRequest,
    user: schemas.UserResponse = fastapi.Depends(services.current_user),
    db: orm.Session = fastapi.Depends(services.get_db),

):
    return await services.create_post(user=user, db=db, post=post_request)

@app.get("/api/v1/posts_by_user" , response_model= List[schemas.PostResponse])
async def get_post_by_user (
    user: schemas.UserResponse = fastapi.Depends(services.current_user),
    db: orm.Session = fastapi.Depends(services.get_db)):
        return await services.get_post_by_user(user=user, db=db)

@app.get("/api/v1/posts_by_id/{id}" , response_model=List[schemas.PostResponse])
async def get_post_by_id (
        post_id : int,
        db:orm.Session = fastapi.Depends(services.get_db),
):
    post = await services.get_post_detail(post_id = post_id , db = db)

    return [post]

@app.get("/api/v1/users/{user_id}" , response_model = schemas.UserResponse)
async def get_user_detail(
        user_id: int,
        db: orm.Session = fastapi.Depends(services.get_db)
):
    return await services.get_user_detail(user_id = user_id , db = db)


@app.delete("/api/v1/posts/{post_id}")
async def delete_post(
    post_id : int,
    db: orm.Session = fastapi.Depends(services.get_db),
    user: schemas.UserResponse = fastapi.Depends(services.current_user),
):
    post = await services.get_post_detail(post_id = post_id , db=db)
    await services.delete_post(post = post , db=db)
    return "post deleted successfully"



@app.put("/api/v1/posts/{post_id}" , response_model=schemas.PostResponse)
async def update_post(
        post_id: int,
        post_request: schemas.PostRequest,
        db: orm.Session = fastapi.Depends(services.get_db)
):
    db_post = await services.get_post_detail(post_id = post_id, db = db)
    return await services.update_post(post_request = post_request , post = db_post , db=db)

@app.get("/api/v1/all_posts" , response_model= List[schemas.PostResponse])
async def get_all_posts (
    db: orm.Session = fastapi.Depends(services.get_db)):
        return await services.get_all_posts(db=db)