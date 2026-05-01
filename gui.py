import streamlit as st
import os
import re
from fpdf import FPDF
from crewai import Crew, Process
from agents import SEOAgents
from tasks import SEOTasks
from main import sanitize_input, get_filename_from_url

# Utility for PDF generation
class PDF(FPDF):
    def header(self):
        self.set_font('Arial', 'B', 15)
        self.cell(0, 10, 'SEO Analysis Report', 0, 1, 'C')
        self.ln(10)

def create_pdf(text, filename):
    pdf = FPDF()
    pdf.add_page()
    # Using a core font that supports basic latin. 
    # For full Cyrillic support in PDF, a .ttf font file would be needed.
    pdf.set_font("Arial", size=12)
    
    # Simple markdown to text cleaning for PDF
    clean_text = text.replace('#', '').replace('*', '')
    
    pdf.multi_cell(0, 10, clean_text.encode('latin-1', 'replace').decode('latin-1'))
    path = f"output/{filename}.pdf"
    pdf.output(path)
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
                    st.download_button("Скачать Markdown (RU)", ru_content, file_name=f"report_ru_{filename_suffix}.md")
            else:
                st.warning("Файл русского отчета не найден.")

        with tabs[1]:
            if os.path.exists(en_file):
                with open(en_file, "r") as f:
                    en_content = f.read()
                    st.markdown(en_content)
                    st.download_button("Скачать Markdown (EN)", en_content, file_name=f"report_en_{filename_suffix}.md")
            else:
                st.warning("Файл английского отчета не найден.")
else:
    st.info("Введите данные в боковой панели и нажмите 'Запустить анализ'.")
