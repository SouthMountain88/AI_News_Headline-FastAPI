from fastapi.encoders import jsonable_encoder
from sqlalchemy import select, func, update
from sqlalchemy.ext.asyncio import AsyncSession

from cache.news_cache import set_cached_categories, get_cached_categories, get_cache_news_list, set_cache_news_list
from models.news import Category, News
from schemas.base import NewsItemBase


async def get_categories(db:AsyncSession,skip: int = 0, limit: int = 100):
    #先尝试从缓存中获取数据
    cached_categories = await get_cached_categories()
    if cached_categories:
        return cached_categories

    stmt = select(Category).offset(skip).limit(limit)
    result = await db.execute(stmt)
    categories = result.scalars().all()      #categories是ORM结果

    #写入缓存
    if categories:
        categories = jsonable_encoder(categories)        #将ORM对象转为json认识的格式(字典，列表，字符串等格式)
        await set_cached_categories(categories)

    #返回数据
    return categories

async def get_news_list(db:AsyncSession,category_id:int,skip: int = 0, limit: int = 10):
    #先尝试从缓存获取新闻列表
    #跳过的数量skip = (页码-1) * 每页数量   -> 页码 = 跳过的数量 // 每页的数量 + 1
    page = skip // limit + 1
    cached_list = await get_cache_news_list(category_id,page,limit)
    if cached_list:
        return [News(**item) for item in cached_list]       #要的是ORM格式的

    #查询的是指定分类下的所有新闻
    stmt = select(News).where(News.category_id == category_id).offset(skip).limit(limit)
    result = await db.execute(stmt)
    news_list = result.scalars().all()

    #写入缓存
    if news_list:
        #将ORM格式的数据转换成字典,才能写入缓存
        #ORM 转成Pydantic 再转为字典
        news_data = [NewsItemBase.model_validate(item).model_dump(mode="json",by_alias=False) for item in news_list]
        await set_cache_news_list(category_id,page,limit,news_data)



    return news_list

async def get_news_count(db:AsyncSession,category_id:int):
    #查询的是指定分类下的新闻数量
    stmt = select(func.count(News.id)).where(News.category_id == category_id)
    result = await db.execute(stmt)
    return result.scalar_one()    #只能有一个结果,否则报错

async def get_news_detail(db:AsyncSession,news_id:int):
    stmt = select(News).where(News.id == news_id)
    result = await db.execute(stmt)
    return result.scalar_one_or_none()

async def increase_news_views(db:AsyncSession,news_id:int):
    stmt = update(News).where(News.id == news_id).values(views=News.views + 1)
    result = await db.execute(stmt)
    await db.commit()

    #更新-> 检查数据库是否真的命中了数据 -> 命中了返回True
    return result.rowcount > 0     #result.rowcount获取命中的行数

async def get_related_news(db:AsyncSession,news_id:int,category_id:int,limit:int = 5):
    #order_by 排序：浏览量和发布时间
    stmt = select(News).where(
        News.id != news_id,
        News.category_id == category_id,
    ).order_by(
        News.views.desc(),      #默认升序，.desc（）采用降序
        News.publish_time.desc()
    ).limit(limit)
    result = await db.execute(stmt)
    # return result.scalars().all()
    related_news = result.scalars().all()
    #列表推导式 推到出新闻的核心数据，然后在 return
    return [{
        "id": news_detail.id,
        "title": news_detail.title,
        "content": news_detail.content,
        "image": news_detail.image,
        "author": news_detail.author,
        "publishTime": news_detail.publish_time,
        "categoryId": news_detail.category_id,
        "views": news_detail.views,              #不再要数据库里的全量属性，只要这几个
    } for news_detail in related_news]

