from fastapi.responses import JSONResponse
from fastapi.encoders import jsonable_encoder

def success_response(message:str="success",data = None):    #data这里不指定类型，则将来传什么类型就是什么类型
    content = {
        "code": 200,
        "message": message,
        "data": data
    }
    #目标：把任何的FastAPI，Pydantic，ORM对象 都要正常响应 ——> code，message，data
    return JSONResponse(content = jsonable_encoder(content))