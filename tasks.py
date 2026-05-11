from crewai import Task
from models import FoundNewsList, NewsArticleList

class NewsTasks:
    def research_task(self, agent, rss_urls):
        return Task(
          description=f"Nézd meg az alábbi RSS feedeket: {', '.join(rss_urls)}. "
                      "Válaszd ki a legfontosabb híreket. Ne legyen köztük ugyanaz a hír! Ne legyen közte véleménycikk!",
          expected_output="3 hír kivonata forráslinkkel, JSON formátumban, title, link és summary mezőkkel'.",
          agent=agent,
          output_json=FoundNewsList
        )

    def write_task(self, agent, context_news, categories):
        # A 'context_news' a szűrt hírek listája
        return Task(
            description=(
                f"Feldolgozandó hírek listája: {context_news}\n\n"
                "1. Nyisd meg a linkeket a ScrapeWebsiteTool segítségével. "
                "2. Csak a cikk ÉRDEMI részét olvasd el (a hirdetéseket és menüket hagyd ki). "
                "3. Ha a szöveg túl hosszú, csak az első 2000 szóra koncentrálj. "
                "4. Írd át a cikket a saját szavaiddal. Csak az eredeti cikk tartalma szerepeljen benne!"
                "5. Írj új, JSON-kompatibilis címet a cikknek, és az legyen a title."
                f"6. Válaszd ki a kategóriát szigorúan ezek közül: {categories.keys()}"
                "7. Emellett készíts egy részletes, angol nyelvű képleírást (image_prompt), ami vizuálisan illusztrálja a hír lényegét, fotorealisztikus stílusban. Ne legyen benne olyan a prompt, ami megszegi az irányelveket."
            ),
            expected_output="Egy LISTA, ami több különálló NewsArticle objektumot tartalmaz JSON formátumban.",
            output_json=NewsArticleList,
            agent=agent
        )