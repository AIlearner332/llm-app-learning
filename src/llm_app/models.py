"""数据模型：把 CSV 的一行变成有类型的对象。"""
from pydantic import BaseModel

class Review(BaseModel):
    """一条待分类的评论（对应reviews.csv的一行）"""
    review_id: str
    product: str = ""
    review_text: str

class LabeledReview(Review):
    """已分类的评论：在 Review 基础上多一个 sentiment 字段。"""
    sentiment: str