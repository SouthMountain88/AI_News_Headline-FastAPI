from sqlalchemy import select, delete, func
from sqlalchemy.ext.asyncio import AsyncSession

from models.favorite import Favorite
from models.news import News


#检查当前用户是否收藏了这条新闻
async def is_news_favorite(
        db: AsyncSession,
        user_id: int,
        news_id: int,
):
    query = select(Favorite).where(Favorite.user_id == user_id,Favorite.news_id == news_id)
    result = await db.execute(query)
    #是否有收藏记录
    return result.scalar_one_or_none() is not None      #有就返回True，没有返回False


async def add_news_favorite(
        db:AsyncSession,
        user_id: int,
        news_id: int,
):
    favorite = Favorite(user_id=user_id,news_id=news_id)
    db.add(favorite)
    await db.commit()
    await db.refresh(favorite)    #从数据库中刷新（重新加载）favorite这个对象的最新数据。
    return favorite


async def remove_news_favorite(
        db: AsyncSession,
        user_id: int,
        news_id: int,
):
    stmt =  delete(Favorite).where(Favorite.user_id == user_id,Favorite.news_id == news_id)
    result = await db.execute(stmt)
    await db.commit()
    return result.rowcount > 0    #result.rowcount:被删除的行数

#获取收藏列表：获取的是某个用户的收藏列表 + 分页功能
async def get_favorite_list(
        db: AsyncSession,
        user_id: int,
        page: int = 1,
        page_size: int = 10
):
    # 总量 + 收藏的新闻列表
    count_query = select(func.count()).where(Favorite.user_id == user_id)
    count_result = await db.execute(count_query)
    total = count_result.scalar_one()

    #获取收藏列表 - 联表查询 join() + 收藏时间的排序 + 分页
    #select(查询主体模型类,字段起别名).join(联合查询的模型类，联合查询的条件).where().order_by().offset().limit()
    # 未来rows获得的列表形式：
    # [
    #  (新闻对象，收藏时间，收藏id)
    # ]
    offset = (page - 1) * page_size
    query = (select(News,Favorite.created_at.label("favorite_time"),Favorite.id.label("favorite_id"))
             .join(Favorite,Favorite.news_id == News.id)
             .where(Favorite.user_id == user_id)
             .order_by(Favorite.created_at.desc())    #根据收藏时间降序排序
             .offset(offset).limit(page_size)         #offset:跳过的数量,limit:每页限制最多page_size条
             )
    result = await db.execute(query)
    rows = result.all()
    return rows,total


#清空收藏列表：当前用户的收藏列表
async def remove_all_favorites(
        db:AsyncSession,
        user_id: int,
):
    stmt = delete(Favorite).where(Favorite.user_id == user_id)
    result = await db.execute(stmt)
    await db.commit()

    #返回一个删除的数量
    return result.rowcount or 0