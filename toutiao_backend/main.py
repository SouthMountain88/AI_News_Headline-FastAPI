from fastapi import FastAPI
from sqlalchemy.sql.functions import user

from routers import news,users,favorite,history
from fastapi.middleware.cors import CORSMiddleware
import uvicorn

from utils.exception_handlers import register_exception_handlers

app = FastAPI()


#注册异常处理器
register_exception_handlers(app)

#cors中间件，允许前端vue访问后端
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],      #允许的源，开发时可以写*，上线时要换上真正的前端来源，否则风险太高
    allow_credentials=True,   #允许携带cookie
    allow_methods=["*"],      #允许的请求方法
    allow_headers=["*"],      #允许的请求头
)

@app.get("/")
async def root():
    return {"message": "Hello World"}

#挂载路由/注册路由
app.include_router(news.router)
app.include_router(users.router)
app.include_router(favorite.router)
app.include_router(history.router)



#代码中启动
if __name__ == "__main__":
    uvicorn.run(
        "main:app",
        host="0.0.0.0",  # 关键：监听所有网络接口
        port=8000,
        reload=True  # 开发模式
    )