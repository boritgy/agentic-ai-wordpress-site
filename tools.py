from crewai_tools import ScrapeWebsiteTool
import requests
from requests.auth import HTTPBasicAuth
from supabase import create_client
from openai import OpenAI
import os
import feedparser
from crewai.tools import BaseTool

supabase_url = os.getenv("supabase_url")
supabase_key = os.getenv("SUPABASE_KEY")

supabase = create_client(supabase_url, supabase_key)
client = OpenAI()


scrape_tool = ScrapeWebsiteTool()

wp_url = os.getenv("WP_URL")
wp_user = os.getenv("WP_USER")
wp_password = os.getenv("WP_PASSWORD")

class RSSReaderTool(BaseTool):
    name: str = "RSS_Reader"
    description: str = "Beolvassa egy megadott RSS feed legfrissebb híreit és visszaadja a címeket és leírásokat."

    def _run(self, url: str) -> str:
        feed = feedparser.parse(url)
        output = ""
        for entry in feed.entries[:3]:
            output += f"Cím: {entry.title}\n"
            output += f"Link: {entry.link.split('?')[0]}\n"
            output += f"Leírás: {entry.description}\n"
            output += "---\n"
        return output

rss_reader_tool = RSSReaderTool()


def get_embedding(text):
    text = text.replace("\n", " ")
    return client.embeddings.create(
        input=[text],
        model="text-embedding-3-small"
    ).data[0].embedding


def post_to_wordpress(title, content, category_id=1, media_id=None, seo=None, meta_description=None):

    post_data = {
        "title": title,
        "content": content,
        "status": "publish", #draft
        "categories": [category_id],
        "meta": {
            "rank_math_title": seo,
            "rank_math_description": meta_description,
            "rank_math_focus_keyword": category_id
        }
    }

    if media_id:
        post_data["featured_media"] = media_id

    response = requests.post(
        wp_url,
        auth=HTTPBasicAuth(wp_user, wp_password),
        json=post_data
    )

    if response.status_code == 201:
        print(f"Siker! A hír megjelent a WordPress-en: {title}")
    else:
        print(f"Hiba a posztolásnál: {response.text}")

def generate_and_upload_featured_image(image_prompt, news_title):
    try:
        print(f"DEBUG: Kép generálása a prompt alapján: {image_prompt[:50]}...")

        response = client.images.generate(
            model="dall-e-3",
            prompt=image_prompt,
            size="1024x1024",
            n=1,
        )
        image_url = response.data[0].url

        print("DEBUG: Kép letöltése...")
        img_data = requests.get(image_url).content

        print("DEBUG: Kép feltöltése a WordPress-be...")
        file_name = f"{news_title.replace(' ', '_').replace("ő", "o").replace("ű", "u")[:20]}.png"

        headers = {
            'Content-Type': 'image/png',
            'Content-Disposition': f'attachment; filename={file_name}'
        }

        media_url = "https://fontos-hirek.hu/wp-json/wp/v2/media"

        upload_response = requests.post(
            media_url,
            auth=HTTPBasicAuth(wp_user, wp_password),
            headers=headers,
            data=img_data
        )

        if upload_response.status_code == 201:
            media_id = upload_response.json()['id']
            print(f"DONE: Kép sikeresen feltöltve. Média ID: {media_id}")
            return media_id
        else:
            print(f"ERROR: Hiba a kép feltöltésénél: {upload_response.text}")
            return None

    except Exception as e:
        print(f"ERROR: Hiba a képgenerálás/feltöltés során: {e}")
        return None