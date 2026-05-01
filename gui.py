import streamlit as st
import os
import re
import pdfkit
import markdown2
from crewai import Crew, Process
from agents import SEOAgents
from tasks import SEOTasks
from main import sanitize_input, get_filename_from_url

def create_pdf(markdown_text, filename, lang="ru"):
    # Convert Markdown to HTML
    html_content = markdown2.markdown(markdown_text, extras=["tables", "fenced-code-blocks"])
    
    # Define styles for the PDF
    styles = """
    <style>
        body { 
            font-family: 'DejaVu Sans', 'Arial', sans-serif; 
            line-height: 1.6; 
            color: #333; 
            padding: 20px;
        }
        h1 { color: #007aff; border-bottom: 2px solid #007aff; padding-bottom: 10px; }
        h2 { color: #5856d6; margin-top: 25px; }
        h3 { color: #1d1d1f; }
        table { border-collapse: collapse; width: 100%; margin: 20px 0; }
        th, td { border: 1px solid #ddd; padding: 12px; text-align: left; }
        th { background-color: #f5f5f7; }
        code { background-color: #f0f0f0; padding: 2px 5px; border-radius: 4px; }
    </style>
    """
    
    full_html = f"""
    <html>
        <head>
            <meta charset="utf-8">
            {styles}
        </head>
        <body>
            {html_content}
        </body>
    </html>
    """
    
    options = {
        'encoding': "UTF-8",
        'quiet': '',
        'no-outline': None,
        'margin-top': '0.75in',
        'margin-right': '0.75in',
        'margin-bottom': '0.75in',
        'margin-left': '0.75in',
    }
    
    path = f"output/seo_report_{lang}_{filename}.pdf"
    pdfkit.from_string(full_html, path, options=options)
    return path

st.set_page_config(page_title="SEO AI Agent", page_icon="🔍")

st.title("🔍 SEO Multi-Agent System")
st.markdown("Управление AI-агентами для полного SEO анализа сайта.")

# Sidebar configuration
st.sidebar.header("Параметры анализа")
url = st.sidebar.text_input("URL сайта:", placeholder="https://example.com")
niche_option = st.sidebar.radio("Определение ниши:", ["Автоматически", "Вручную"])

manual_topic = ""
if niche_option == "Вручную":
    manual_topic = st.sidebar.text_input("Введите тему/нишу:")

# Main area
if st.sidebar.button("Запустить анализ"):
    if not url:
        st.error("Пожалуйста, введите URL сайта.")
    else:
        filename_suffix = get_filename_from_url(url)
        sanitized_url = sanitize_input(url)
        sanitized_topic = sanitize_input(manual_topic) if manual_topic else None
        
        with st.status("🚀 Агенты приступают к работе...", expanded=True) as status:
            agents = SEOAgents()
            tasks = SEOTasks()

            auditor = agents.auditor_agent()
            researcher = agents.researcher_agent()
            strategist = agents.strategist_agent()
            generalist = agents.general_specialist_agent()
            niche_analyst = agents.niche_analyst_agent()

            audit = tasks.audit_task(auditor, sanitized_url)
            general = tasks.general_analysis_task(generalist, sanitized_url)
            all_tasks = [audit, general]

            if sanitized_topic:
                research = tasks.research_task(researcher, sanitized_topic, sanitized_url)
                all_tasks.append(research)
                kickoff_topic = sanitized_topic
            else:
                st.write("🕵️ Определение ниши...")
                detect_niche = tasks.detect_niche_task(niche_analyst, sanitized_url)
                all_tasks.append(detect_niche)
                research = tasks.research_task(researcher, "{niche_output}", sanitized_url)
                research.context = [detect_niche]
                all_tasks.append(research)
                kickoff_topic = "will be determined by Niche Analyst"

            st.write("📝 Формирование отчетов (RU/EN)...")
            strategy_ru = tasks.strategy_task_ru(strategist, all_tasks, sanitized_url, filename_suffix)
            strategy_en = tasks.strategy_task_en(strategist, all_tasks, sanitized_url, filename_suffix)
            all_tasks.extend([strategy_ru, strategy_en])

            crew = Crew(
                agents=[auditor, researcher, strategist, generalist, niche_analyst],
                tasks=all_tasks,
                process=Process.sequential,
                verbose=True
            )

            result = crew.kickoff(inputs={
                'url': sanitized_url, 
                'topic': kickoff_topic, 
                'niche_output': 'the detected niche'
            })
            
            status.update(label="✅ Анализ завершен!", state="complete")

        st.success("Отчеты успешно созданы!")

        # Show reports
        tabs = st.tabs(["🇷🇺 Русский отчет", "🇺🇸 English Report"])
        
        ru_file = f"output/seo_report_ru_{filename_suffix}.md"
        en_file = f"output/seo_report_en_{filename_suffix}.md"

        with tabs[0]:
            if os.path.exists(ru_file):
                with open(ru_file, "r") as f:
                    ru_content = f.read()
                    st.markdown(ru_content)
                    
                    # PDF Generation
                    if st.button("Генерировать PDF (RU)"):
                        with st.spinner("Создание PDF..."):
                            pdf_path = create_pdf(ru_content, filename_suffix, "ru")
                            with open(pdf_path, "rb") as pdf_file:
                                st.download_button("Скачать PDF (RU)", pdf_file, file_name=f"report_ru_{filename_suffix}.pdf")
                    
                    st.download_button("Скачать Markdown (RU)", ru_content, file_name=f"report_ru_{filename_suffix}.md")
            else:
                st.warning("Файл русского отчета не найден.")

        with tabs[1]:
            if os.path.exists(en_file):
                with open(en_file, "r") as f:
                    en_content = f.read()
                    st.markdown(en_content)
                    
                    # PDF Generation
                    if st.button("Generate PDF (EN)"):
                        with st.spinner("Generating PDF..."):
                            pdf_path = create_pdf(en_content, filename_suffix, "en")
                            with open(pdf_path, "rb") as pdf_file:
                                st.download_button("Download PDF (EN)", pdf_file, file_name=f"report_en_{filename_suffix}.pdf")
                                
                    st.download_button("Скачать Markdown (EN)", en_content, file_name=f"report_en_{filename_suffix}.md")
            else:
                st.warning("Файл английского отчета не найден.")
else:
    st.info("Введите данные в боковой панели и нажмите 'Запустить анализ'.")
