from sqlalchemy.ext.asyncio import async_sessionmaker,AsyncSession,create_async_engine

#数据库URL
ASYNC_DATABASE_URL = "mysql+aiomysql://root:root@localhost:3306/news_app?charset=utf8mb4"
#创建异步引擎
engine = create_async_engine(
    ASYNC_DATABASE_URL,
    echo = True, #可选，输出SQL日志
    pool_size = 10, #设置连接池活跃的连接数
    max_overflow = 20, #允许额外的连接数
)

#创建异步会话工厂
AsyncSessionlocal = async_sessionmaker(
    bind = engine,
    class_ = AsyncSession, #指定会话类
    expire_on_commit = False #提交后会话不过期，不会重新查询数据库
)

#依赖项
async def get_db():
    async with AsyncSessionlocal() as session:
        try:
            yield session            #返回数据库会话给路由处理函数
            await session.close()    #提交事务
        except Exception:
            await session.rollback()  #有异常，回滚
            raise
        finally:
            await session.close()     #关闭会话