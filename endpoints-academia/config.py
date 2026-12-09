from dotenv import load_dotenv
from fastapi.security import OAuth2PasswordBearer
from passlib.context import CryptContext
import os

load_dotenv()

SECRET_KEY = os.getenv("SECRET_KEY", "chave-local-desenvolvimento-trocar")
ALGORITHM = os.getenv("ALGORITHM", "HS256")
ACESS_TOKEN_EXPIREM = int(os.getenv("ACESS_TOKEN_EXPIREM", "30"))
REFRESH_TOKEN_EXPIREM = int(os.getenv("REFRESH_TOKEN_EXPIREM", "90"))

bcrypt_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

oauth2_usuario = OAuth2PasswordBearer(tokenUrl="/usuario/login", scheme_name="OAuth2Usuario", auto_error=False)
oauth2_instrutor = OAuth2PasswordBearer(tokenUrl="/instrutor/login", scheme_name="OAuth2Instrutor", auto_error=False)
