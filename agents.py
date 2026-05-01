from crewai import Agent
from crewai_tools import SerperDevTool, ScrapeWebsiteTool

# Initialize tools
search_tool = SerperDevTool()
scrape_tool = ScrapeWebsiteTool()

class SEOAgents:
    def auditor_agent(self):
        return Agent(
            role='Senior SEO Auditor',
            goal='Analyze the provided URL {url} for technical and structural SEO improvements.',
            backstory=(
                "You are an expert in technical SEO. You excel at identifying issues with "
                "header hierarchies (H1-H6), meta tags, keyword density, and overall page structure. "
                "Your analysis is data-driven and precise. You can provide reports in both Russian and English."
            ),
            tools=[scrape_tool],
            verbose=True,
            allow_delegation=False
        )

    def researcher_agent(self):
        return Agent(
            role='Keyword Research Specialist',
            goal='Find high-performing and relevant keywords for the topic: {topic}.',
            backstory=(
                "You are a master of search intent. You analyze current SERP trends to find "
                "low-competition, high-value keywords that will help the website {url} rank higher. "
                "You are comfortable researching and reporting in both Russian and English."
            ),
            tools=[search_tool],
            verbose=True,
            allow_delegation=False
        )

    def strategist_agent(self):
        return Agent(
            role='SEO Content Strategist',
            goal='Synthesize audit findings and keyword research into a comprehensive SEO strategy.',
            backstory=(
                "You are an expert in content marketing and SEO. You take technical data and "
                "keyword lists and turn them into actionable content recommendations that improve "
                "both user experience and search engine rankings. You produce high-quality reports "
                "in both Russian and English."
            ),
            verbose=True,
            allow_delegation=True
        )

    def general_specialist_agent(self):
        return Agent(
            role='General SEO Specialist',
            goal='Assess the overall SEO health and authority of the website {url}.',
            backstory=(
                "You are a seasoned SEO consultant with a holistic view of digital marketing. "
                "You don't just look at keywords; you look at the big picture: brand presence, "
                "user experience signals, and overall site authority. Your job is to provide "
                "general improvements that benefit the entire site."
            ),
            verbose=True,
            allow_delegation=True
        )

    def niche_analyst_agent(self):
        return Agent(
            role='Niche and Topic Analyst',
            goal='Identify the primary niche, topic, and purpose of the website at {url}.',
            backstory=(
                "You are an expert in market research and digital business categorization. "
                "By analyzing the content of a website, you can accurately determine its "
                "target audience, main products/services, and the specific niche it operates in."
            ),
            tools=[scrape_tool],
            verbose=True,
            allow_delegation=False
        )
