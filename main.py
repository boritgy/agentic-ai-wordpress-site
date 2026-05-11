import os
from agents import NewsAgents
from tasks import NewsTasks
import tools
from crewai import Agent, Task, Crew, Process
from supabase import create_client, Client
from openai import OpenAI

categories = {
    "Belpolitika": 2,
    "Külpolitika": 3,
    "Sport": 4,
    "Média": 5
}

rss_urls = [
    "https://hvg.hu/rss",
    "https://444.hu/feed",
    "https://telex.hu/rss",
    "https://24.hu/feed/",
    "https://index.hu/24ora/rss/"
]

agent_factory = NewsAgents()
task_factory = NewsTasks()

scout = agent_factory.scout_agent()
writer = agent_factory.writer_agent()


supabase_url = os.getenv("SUPABASE_URL")
supabase_key = os.getenv("SUPABASE_KEY")
supabase = create_client(supabase_url, supabase_key)


rss_tool = tools.rss_reader_tool
scrape_tool = tools.scrape_tool

client = OpenAI()

research_task = task_factory.research_task(scout, rss_urls)
research_crew = Crew(agents=[scout], tasks=[research_task])
found_news = research_crew.kickoff()


unique_news_to_process = []
for news in found_news.json_dict["news_items"]:
    print("/////////////NEWS/////////////////")
    print(news)
    title = news.get('title')
    content = news.get('summary')
    url = news.get('original_url')

    embedding = tools.get_embedding(title+content)

    duplicate_check = supabase.rpc('match_news', {
        'query_embedding': embedding,
        'match_threshold': 0.7,
        'match_count': 1
    }).execute()

    if not duplicate_check.data:
        unique_news_to_process.append(news)
        print(f"ÚJ HÍR: {title}")
    else:
        print(f"MÁR MEGVAN: {title}")

if unique_news_to_process:

    write_task = task_factory.write_task(writer, unique_news_to_process, categories)
    writer_crew = Crew(
        agents=[writer],
        tasks=[write_task],
        verbose=False
    )
    final_result = writer_crew.kickoff()

else:
    final_result = None

if final_result:
    articles = final_result.json_dict

    for article in articles["articles"]:
        article["embedding"] = tools.get_embedding(article["title"]+article["meta_description"])
        try:
            # Ha a result egy lista, több sort szúrunk be egyszerre
            response = supabase.table("news").insert(article).execute()
            print("Sikeres feltöltés a Supabase-be!")
        except Exception as e:
            print(f"Hiba történt a feltöltéskor: {e}")
        try:
            if article["category"] not in categories.keys():
                category_id = 1
            else:
                category_id = categories[article["category"]]
            content = article["content"] + f"<br><br><a href='{article["original_url"]}'>Eredeti forrás</a>"
            media_id = tools.generate_and_upload_featured_image(article["image_prompt"], article["title"])
            tools.post_to_wordpress(article['title'], content, category_id, media_id, article["seo_title"], article["meta_description"])
        except Exception as e:
            print(f"Hiba történt a Wordpress feltöltéskor: {e}")