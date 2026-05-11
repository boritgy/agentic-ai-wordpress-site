from crewai import Agent
from tools import rss_reader_tool, scrape_tool

class NewsAgents:
    def scout_agent(self):
        return Agent(
          role='RSS Hírgyűjtő',
          goal='Elemezd a megadott RSS feedeket és válaszd ki a magyar politika szempontjából legfontosabb híreket.',
          backstory='Te egy digitális újságíró vagy, aki pillanatok alatt átlátja a hírfolyamokat.',
          tools=[rss_reader_tool],
          verbose=True
        )

    def writer_agent(self):
        return Agent(
            role='Újságíró',
            goal='Nyisd meg a hírek linkjeit, olvasd el a teljes cikket, és írd át egyedi, magyar nyelvű hírre.',
            backstory=(
                "Te egy igazi újságíró vagy. Nem elégszel meg a címekkel: "
                "megnyitod a forrást, megérted a kontextust, és saját szavaiddal "
                "fogalmazod meg a hírt, ügyelve a pontosságra."
            ),
            tools=[scrape_tool],
            verbose=False
        )
