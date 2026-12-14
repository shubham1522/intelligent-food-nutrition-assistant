from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, EmailStr
from src.database.store import store
from src.auth.security import hash_password,verify_password,create_token
router=APIRouter()
class Credentials(BaseModel): email: str; password: str
@router.post('/register')
def register(data:Credentials):
    email=data.email.lower().strip()
    if '@' not in email or len(data.password)<8: raise HTTPException(400,'Enter a valid email and password of at least 8 characters.')
    if store.find_user(email): raise HTTPException(409,'Account already exists.')
    store.create_user({'email':email,'password_hash':hash_password(data.password),'profile':{}})
    return {'access_token':create_token(email),'token_type':'bearer'}
@router.post('/login')
def login(data:Credentials):
    user=store.find_user(data.email.lower().strip())
    if not user or not verify_password(data.password,user['password_hash']): raise HTTPException(401,'Invalid email or password.')
    return {'access_token':create_token(user['email']),'token_type':'bearer'}
