from datetime import datetime, timedelta
from typing import Optional
from jose import JWTError, jwt
from passlib.context import CryptContext
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session
from database import get_db
from models import User

# --- Configuration ---
SECRET_KEY = "eefea80907892b9a85d9767726e31f0d702f3877ee818434e21c844b60f00d9d"
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30

pwd_rules = CryptContext(schemes=["bcrypt"] , deprecated="auto")

def verify_password(plain_text , hash_pwd):
    return pwd_rules.verify(plain_text , hash_pwd)

def get_password_hash(plain_text):
    return pwd_rules.hash(plain_text)

def create_access_token(data: dict , expires_delta: Optional[timedelta] = None):
    to_encode = data.copy()
    if(expires_delta):
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=15)
        
    to_encode.update({"exp" , expire})
    encoded_jwt = jwt.encode(to_encode , SECRET_KEY , algorithm=ALGORITHM)
    return encoded_jwt

oauth_scheme = OAuth2PasswordBearer(tokenUrl="api/users/login")

def get_current_user(token: str = Depends(oauth_scheme) , db: Session = Depends(get_db)):
    credentials_exception = HTTPException(
        status_code = status.HTTP_401_UNAUTHORIZED,
        detail = "couldn't validate creds",
        headers={"WWW-Authenticate" : "Bearer"}
    )    
    try:
        payload =jwt.decode(token , SECRET_KEY , alsorithms=[ALGORITHM])
        username : str = payload.get("sub")
        if username is None:
            return credentials_exception
    except JWTError:
            raise credentials_exception
                
    user = db.query(User).filter(User.username == username).first()
    if user is None:
        raise credentials_exception
    return user
        
    