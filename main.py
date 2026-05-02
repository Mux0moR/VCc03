import os
import sys

# DEBUG: Print immediately on start
print(">>> SCRIPT STARTED <<<", flush=True)

# Disable crewAI telemetry
os.environ["OTEL_SDK_DISABLED"] = "true"

import re
from dotenv import load_dotenv

# Load environment variables
load_dotenv()
print(f">>> DEBUG: SEO_URL in env = '{os.getenv('SEO_URL')}'", flush=True)

from crewai import Crew, Process
from agents import SEOAgents
from tasks import SEOTasks

# Load environment variables from .env file
load_dotenv()

def sanitize_input(text):
    if not text:
        return text
    # Remove surrogate characters that cause UnicodeEncodeError
    return text.encode('utf-8', 'ignore').decode('utf-8')

def get_filename_from_url(url):
    # Remove http, https, www and non-alphanumeric characters
    name = re.sub(r'https?://', '', url)
    name = re.sub(r'www\.', '', name)
    name = re.sub(r'[^a-zA-Z0-9]', '_', name)
    return name.strip('_')

def run_seo_crew():
    print("## Welcome to the SEO Analysis Crew", flush=True)
    print('-------------------------------', flush=True)
    
    # Check if URL is provided via env or args
    env_url = os.getenv("SEO_URL")
    arg_url = sys.argv[1] if len(sys.argv) > 1 else None
    
    print(f"DEBUG: env_url='{env_url}', arg_url='{arg_url}'", flush=True)
    
    if env_url and env_url.strip():
        raw_url = env_url
        print(f"Using URL from environment: {raw_url}", flush=True)
    elif arg_url and arg_url.strip():
        raw_url = arg_url
        print(f"Using URL from arguments: {raw_url}", flush=True)
    else:
        print("Enter the URL you want to analyze: ", end='', flush=True)
        raw_url = input()

    url = sanitize_input(raw_url)
    filename_suffix = get_filename_from_url(url)

    print("\nHow would you like to define the niche/topic?", flush=True)
    print("1. Enter manually", flush=True)
    print("2. Determine automatically (AI analysis of the site)", flush=True)
    print("Select an option (1 or 2): ", end='', flush=True)
    choice = input()

    manual_topic = None
    if choice == "1":
        print("Enter the main topic/niche of this site: ", end='', flush=True)
        raw_topic = input()
        manual_topic = sanitize_input(raw_topic)
    
    agents = SEOAgents()
    tasks = SEOTasks()

    # Define Agents
    auditor = agents.auditor_agent()
    researcher = agents.researcher_agent()
    strategist = agents.strategist_agent()
    generalist = agents.general_specialist_agent()
    niche_analyst = agents.niche_analyst_agent()

    # Define common tasks
    audit = tasks.audit_task(auditor, url)
    general = tasks.general_analysis_task(generalist, url)
    
    all_tasks = [audit, general]
    
    # Handle Niche/Topic
    if manual_topic:
        topic_context = manual_topic
        research = tasks.research_task(researcher, topic_context, url)
        all_tasks.append(research)
    else:
        print("Determining niche automatically...")
        detect_niche = tasks.detect_niche_task(niche_analyst, url)
        all_tasks.append(detect_niche)
        # We need to create the research task but it will rely on the output of detect_niche
        # In crewAI, we can pass the task object itself as the topic in the description template
        research = tasks.research_task(researcher, "{niche_output}", url)
        research.context = [detect_niche]
        all_tasks.append(research)
        topic_context = "Automatically determined by AI"

    strategy_ru = tasks.strategy_task_ru(strategist, all_tasks, url, filename_suffix)
    strategy_en = tasks.strategy_task_en(strategist, all_tasks, url, filename_suffix)
    
    all_tasks.extend([strategy_ru, strategy_en])

    # Instantiate Crew
    crew = Crew(
        agents=[auditor, researcher, strategist, generalist, niche_analyst],
        tasks=all_tasks,
        process=Process.sequential,
        verbose=True
    )

    # Kickoff the process
    # If using auto-detection, we pass a placeholder for topic
    kickoff_topic = manual_topic if manual_topic else "will be determined by Niche Analyst"
    result = crew.kickoff(inputs={'url': url, 'topic': kickoff_topic, 'niche_output': 'the detected niche from previous task'})

    print("\n\n########################")
    print("## SEO Analysis Results")
    print("########################\n")
    print(result)
    print(f"\nReports saved to: output/seo_report_ru_{filename_suffix}.md and output/seo_report_en_{filename_suffix}.md")

if __name__ == "__main__":
    # Ensure all output is flushed immediately
    run_seo_crew()
