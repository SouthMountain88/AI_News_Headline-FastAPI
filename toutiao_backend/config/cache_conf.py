import json
from typing import Any

import redis.asyncio as redis

REDIS_HOST = "localhost"
REDIS_PORT = 6379
REDIS_DB = 0

#创建 Redis 的连接对象
redis_client = redis.Redis(
    host=REDIS_HOST,        #Redis 服务器的主机地址
    port=REDIS_PORT,        #Redis 端口号
    db=REDIS_DB,            #Redis 数据库编号，0-15
    decode_responses=True   #是否将字节数据解码为字符串(因为Redis存的是字节形式的数据，要输出必须解码为字符串)
)

#设置 和 读取（字符串 和 列表或字典）"[{}]"
#读取: 字符串
async def get_cache(key:str):
    #return await redis_client.get(key)
    try:
        return await redis_client.get(key)
    except Exception as e:         #捕获所有类型的异常，并将异常对象赋值给变量 e
        print(f"获取缓存失败:{e}")
        return None


#读取: 列表或字典
async def get_json_cache(key:str):
    try:
        data = await redis_client.get(key)
        if data:
            return json.loads(data)            #序列化，json.loads()是 Python 中用于将 JSON 字符串解析为 Python 对象的方法，相当于把引号剥掉
        return None
    except Exception as e:
        print(f"获取JSON缓存失败:{e}")
        return None

#设置缓存  setex(key,expire,value)
async def set_cache(key:str, value:Any,expire:int = 3600):      #Any:表示任何类型都可以,expire:int=3600 设置默认过期时间为3600秒
    try:
        if isinstance(value, (dict, list)):       #判断前者的类型是否属于后者，是则true，否则false
            #转字符串再存
            value = json.dumps(value,ensure_ascii=False)     #json.dumps()是 Python 中将 Python 对象转换为 JSON 字符串的方法 ensure_ascii=False保留中文不转义
        await redis_client.setex(key, expire, value)
        return True
    except Exception as e:
        print(f"设置缓存失败:{e}")
        return False