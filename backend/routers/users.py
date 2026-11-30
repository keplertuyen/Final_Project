from fastapi import APIRouter, HTTPException, Header
from pydantic import BaseModel, EmailStr
from typing import Optional
from datetime import datetime, timedelta, timezone
from jose import jwt
import uuid, sys, os, bcrypt
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from database import get_user, create_user, update_user, get_orders

SECRET_KEY = os.getenv("SECRET_KEY", "beautyai-secret-key-2024-change-in-prod")
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 60 * 24 * 7  # 7 ngày

router = APIRouter()


def hash_password(password: str) -> str:
    pwd_bytes = password.encode('utf-8')
    salt = bcrypt.gensalt()
    return bcrypt.hashpw(pwd_bytes, salt).decode('utf-8')


def verify_password(plain: str, hashed: str) -> bool:
    plain_bytes = plain.encode('utf-8')
    hashed_bytes = hashed.encode('utf-8')
    try:
        return bcrypt.checkpw(plain_bytes, hashed_bytes)
    except Exception:
        return False


def create_token(user_id: str) -> str:
    expire = datetime.now(timezone.utc) + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    return jwt.encode({"sub": user_id, "exp": expire}, SECRET_KEY, algorithm=ALGORITHM)


def decode_token(token: str) -> Optional[str]:
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        return payload.get("sub")
    except Exception:
        return None


class RegisterRequest(BaseModel):
    email: str
    password: str
    name: str
    gender: Optional[str] = ""
    skin_type: Optional[str] = ""


class LoginRequest(BaseModel):
    email: str
    password: str


class UpdateProfileRequest(BaseModel):
    name: Optional[str] = None
    gender: Optional[str] = None
    skin_type: Optional[str] = None
    avatar_url: Optional[str] = None


@router.post("/register")
def register(req: RegisterRequest):
    # Check email unique
    from database import get_user_by_email
    if get_user_by_email(req.email):
        raise HTTPException(status_code=400, detail="Email đã được sử dụng")
    
    user_id = str(uuid.uuid4())
    user_data = {
        "user_id": user_id,
        "email": req.email,
        "name": req.name,
        "gender": req.gender,
        "skin_type": req.skin_type,
        "avatar_url": "",
        "password_hash": hash_password(req.password),
        "created_at": datetime.now().isoformat(),
        "role": "user",
    }
    create_user(user_id, user_data)
    token = create_token(user_id)
    return {
        "message": "Đăng ký thành công!",
        "token": token,
        "user": {k: v for k, v in user_data.items() if k != "password_hash"},
    }


@router.post("/login")
def login(req: LoginRequest):
    from database import get_user_by_email
    udata = get_user_by_email(req.email)
    if udata:
        if verify_password(req.password, udata.get("password_hash", "")):
            token = create_token(udata["user_id"])
            return {
                "message": "Đăng nhập thành công!",
                "token": token,
                "user": {k: v for k, v in udata.items() if k != "password_hash"},
            }
        else:
            raise HTTPException(status_code=401, detail="Sai mật khẩu")
    raise HTTPException(status_code=404, detail="Email không tồn tại")


@router.get("/me")
def get_me(authorization: Optional[str] = Header(None)):
    # Lấy token từ header
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Chưa đăng nhập")
    token = authorization.replace("Bearer ", "")
    user_id = decode_token(token)
    if not user_id:
        raise HTTPException(status_code=401, detail="Token không hợp lệ")
    user = get_user(user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User không tồn tại")
    return {k: v for k, v in user.items() if k != "password_hash"}


@router.put("/me")
def update_profile(req: UpdateProfileRequest, authorization: Optional[str] = Header(None)):
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Chưa đăng nhập")
    token = authorization.replace("Bearer ", "")
    user_id = decode_token(token)
    if not user_id:
        raise HTTPException(status_code=401, detail="Token không hợp lệ")
    updates = {k: v for k, v in req.model_dump().items() if v is not None}
    update_user(user_id, updates)
    user = get_user(user_id)
    return {k: v for k, v in user.items() if k != "password_hash"}


@router.get("/orders")
def get_user_orders(authorization: Optional[str] = Header(None)):
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Chưa đăng nhập")
    token = authorization.replace("Bearer ", "")
    user_id = decode_token(token)
    if not user_id:
        raise HTTPException(status_code=401, detail="Token không hợp lệ")
    return {"orders": get_orders(user_id)}
