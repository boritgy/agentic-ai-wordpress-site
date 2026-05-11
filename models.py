from pydantic import BaseModel, Field
from typing import List


class FoundNews(BaseModel):
    """Az RSS feedben talált hír."""
    title: str = Field(..., description="A hír eredeti címe.")
    original_url: str = Field(..., description="A hír közvetlen linkje.")
    summary: str = Field(..., description="A hír leadje.")

class FoundNewsList(BaseModel):
    """A kutató agent által talált hírek gyűjteménye."""
    news_items: List[FoundNews]


# 2. Modell az Író (Writer) ágens számára
class NewsArticle(BaseModel):
    """A kész, megírt hír minden szükséges adattal a WordPress-hez és SEO-hoz."""
    title: str = Field(..., description="A hír végleges, magyar címe.")
    content: str = Field(..., description="A hír 2-3 bekezdéses magyar összefoglalója HTML formázással.")
    original_url: str = Field(..., description="A forráslink.")
    category: str = Field(..., description="A hír kategóriája (pl. Tech, AI, Tudomány).")
    importance_score: int = Field(..., description="A hír fontossága 1 és 10 között.")

    # SEO mezők
    seo_title: str = Field(..., description="SEO barát cím (max 60 karakter).")
    meta_description: str = Field(..., description="Kattintásvadász meta leírás (max 155 karakter).")

    # Képgenerálás
    image_prompt: str = Field(..., description="Részletes angol nyelvű leírás a DALL-E számára.")

class NewsArticleList(BaseModel):
    """Az író agent által generált összes kész cikk listája."""
    articles: List[NewsArticle]