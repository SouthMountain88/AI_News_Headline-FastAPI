from passlib.context import CryptContext

#创建密码上下文
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

#密码加密
def get_hash_password(password:str):
    return pwd_context.hash(password)

#密码验证: verify 返回值为布尔型
def verify_password(plain_password, hashed_password):    #第一个代表明文密码  第二个代表密文密码
    return pwd_context.verify(plain_password, hashed_password)
