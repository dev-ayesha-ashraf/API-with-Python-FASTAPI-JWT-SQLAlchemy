import sqlalchemy.orm as orm
import fastapi as fastapi
import passlib.hash as _hash
from fastapi.security import OAuth2PasswordBearer
import schemas as schemas
import database as database
import models as models
import email_validator as email_validator
import jwt as jwt_
import fastapi.security as securtiy

oauth2_schema = OAuth2PasswordBearer("/api/v1/login")
_jwt_secret = "hifjdoakslhfei8967890jnmfdrdsafdsan"

def connect_db():
    return database.Base.metadata.create_all(bind=database.engine)

def get_db():
    db = database.sessionLocal()
    try:
        yield db
    finally:
        db.close()

async def get_user_by_email(email: str , db: orm.Session):
        return db.query(models.UserModel).filter(models.UserModel.email == email).first()

async def create_user(user: schemas.UserRequest , db: orm.Session):
    try:
        is_valid = email_validator.validate_email(user.email)
        email = is_valid.normalized
    except email_validator.EmailNotValidError:
        raise fastapi.HTTPException(status_code = 400 , detail = "Email is not Valid")

    password_to_hash = user.password[:72]
    hashed_password = _hash.bcrypt.hash(password_to_hash)

    user_obj = models.UserModel(
        email = email,
        name = user.name,
        phone = user.phone,
        password=hashed_password
    )

    db.add(user_obj)
    db.commit()
    db.refresh(user_obj)
    return user_obj

async def create_token(user: models.UserModel):
    user_schemas = schemas.UserResponse.model_validate(user)
    user_dict = user_schemas.model_dump()
    del user_dict['created_at']
    token = jwt_.encode(user_dict , _jwt_secret)
    return dict(access_token = token ,  token_type = "Bearer")

async def login(email: str , password: str , db : orm.Session):
    db_user = await get_user_by_email(email = email , db=db)

    if not db_user:
        return False
    if not db_user.verify_password(password=password):
        return False

    return db_user

async def current_user(
        db: orm.Session = fastapi.Depends(get_db),
        token: str = fastapi.Depends(oauth2_schema)
):
    try:
        payload = jwt_.decode(token , _jwt_secret , algorithms = ["HS256"] )
        db_user = db.query(models.UserModel).get(payload["id"])
    except:
        raise fastapi.HTTPException(status_code = 401 , detail = "Invalid Credentials")

    return schemas.UserResponse.model_validate(db_user)

async def create_post(user: schemas.UserResponse , db: orm.Session , post: schemas.PostRequest):
    post = models.PostModel(**post.model_dump() , user_id=user.id)
    db.add(post)
    db.commit()
    db.refresh(post)

    return schemas.PostResponse.model_validate(post)

async def get_post_by_user(
        user: schemas.UserResponse ,
        db: orm.Session
):
    posts = db.query(models.PostModel).filter_by(user_id=user.id).all()
    return [schemas.PostResponse.model_validate(post) for post in posts]

async def get_post_detail(
        post_id: int,
        db: orm.Session
):
    db_post = db.query(models.PostModel).filter(models.PostModel.id==post_id).first()
    if db_post is None:
        raise fastapi.HTTPException(status_code = 404 , detail = "Post not found")

    return db_post

async def get_user_detail(
        user_id: int,
        db: orm.Session
):
    db_user = db.query(models.UserModel).filter(models.UserModel.id==user_id).first()
    if db_user is None:
        raise fastapi.HTTPException(status_code = 404 , detail = "User not found")

    return schemas.UserResponse.model_validate(db_user)

async def delete_post(
        post: models.PostModel,
        db: orm.Session
):
    db.delete(post)
    db.commit()

async def update_post(
        post_request: schemas.PostRequest,
        post: models.PostModel,
        db: orm.Session
):
    post.post_title = post_request.post_title
    post.post_description = post_request.post_description
    post.image = post_request.image

    db.commit()
    db.refresh(post)

    return schemas.PostResponse.model_validate(post)

async def get_all_posts(
        db: orm.Session
):
    posts = db.query(models.PostModel)
    return [schemas.PostResponse.model_validate(post) for post in posts]