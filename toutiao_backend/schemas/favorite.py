from datetime import datetime

from pydantic import BaseModel, Field, ConfigDict

from schemas.base import NewsItemBase


class FavoriteCheckResponse(BaseModel):
    is_favorite: bool = Field(...,alias="isFavorite")    #... 就是“没有默认值，必须由调用方提供”的意思。不加省略号时必须给一个具体的默认值。


class FavoriteAddrequest(BaseModel):
    news_id: int = Field(...,alias="newsId")    #从前端传来的 JSON 中获取 newsId 字段的值，然后赋值给 Python 变量 news_id


# 规划两个类：一个是新闻模型类 + 收藏模型类
class FavoriteNewsItemResponse(NewsItemBase):
    favorite_id: int = Field(alias="favoriteId")          #... 就是“没有默认值，必须由调用方提供”的意思。不加省略号时必须给一个具体的默认值。
    favorite_time: datetime = Field(alias="favoriteTime")

    model_config = ConfigDict(
        populate_by_name=True,
        from_attributes=True
    )


#收藏列表接口响应模型类
class FavoriteListResponse(BaseModel):
    list: list[FavoriteNewsItemResponse]
    total: int
    has_more: bool = Field(...,alias="hasMore")

    #允许字段名和别名兼容：
    model_config = ConfigDict(
        populate_by_name=True,
        from_attributes=True
    )