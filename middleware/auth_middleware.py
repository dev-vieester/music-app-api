from fastapi import HTTPException, Header, status
import jwt
from config import settings

def auth_middleware(x_auth_token = Header()):
    try:
        if not x_auth_token:
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="No Auth token, access denied")
        verified_token = jwt.decode(x_auth_token, settings.secret_value, algorithms=['HS256'])

        if not verified_token:
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail='Token verification failed, authorization denied!')

        uid = verified_token.get('sub')
        return {'uid': uid, 'token': x_auth_token}
    except jwt.PyJWTError:
        raise HTTPException(status_code=401, detail='Token is not valid, authorization failed.')
