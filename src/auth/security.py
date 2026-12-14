from passlib.context import CryptContext
from jose import jwt, JWTError
from datetime import datetime, timedelta, timezone
from config.settings import settings
pwd=CryptContext(schemes=['bcrypt'],deprecated='auto')
def hash_password(value): return pwd.hash(value)
def verify_password(value,hashed): return pwd.verify(value,hashed)
def create_token(email):
    exp=datetime.now(timezone.utc)+timedelta(minutes=settings.access_token_minutes)
    return jwt.encode({'sub':email,'exp':exp},settings.jwt_secret,algorithm=settings.jwt_algorithm)
def decode_token(token):
    try: return jwt.decode(token,settings.jwt_secret,algorithms=[settings.jwt_algorithm]).get('sub')
    except JWTError: return None
