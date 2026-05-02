import streamlit as st
import os
import re
import pdfkit
import markdown2
import traceback

# Disable crewAI telemetry
os.environ["OTEL_SDK_DISABLED"] = "true"

from crewai import Crew, Process
from agents import SEOAgents
from tasks import SEOTasks
from main import sanitize_input, get_filename_from_url

# 1. Инициализация состояния (выполняется один раз при запуске)
if 'ru_report_content' not in st.session_state:
    st.session_state['ru_report_content'] = None
if 'en_report_content' not in st.session_state:
    st.session_state['en_report_content'] = None
if 'suffix' not in st.session_state:
    st.session_state['suffix'] = None
if 'pdf_ru_generated' not in st.session_state:
    st.session_state['pdf_ru_generated'] = False
if 'pdf_en_generated' not in st.session_state:
    st.session_state['pdf_en_generated'] = False

def create_pdf(markdown_text, filename, lang="ru"):
    try:
        html_content = markdown2.markdown(markdown_text, extras=["tables", "fenced-code-blocks"])
        styles = """
        <style>
            body { font-family: 'DejaVu Sans', sans-serif; line-height: 1.6; color: #333; padding: 20px; }
            h1 { color: #007aff; border-bottom: 2px solid #007aff; padding-bottom: 10px; }
            h2 { color: #5856d6; margin-top: 25px; }
            table { border-collapse: collapse; width: 100%; margin: 20px 0; }
            th, td { border: 1px solid #ddd; padding: 12px; text-align: left; }
            th { background-color: #f5f5f7; }
        </style>
        """
        full_html = f"<html><head><meta charset='utf-8'>{styles}</head><body>{html_content}</body></html>"
        
        # Конфигурация для Docker (Debian Bookworm)
        config = pdfkit.configuration(wkhtmltopdf='/usr/bin/wkhtmltopdf')
        
        options = {
            'encoding': "UTF-8",
            'quiet': '',
            'disable-javascript': None,
            'enable-local-file-access': None
        }
        
        path = f"output/seo_report_{lang}_{filename}.pdf"
        pdfkit.from_string(full_html, path, options=options, configuration=config)
        return path
    except Exception as e:
        st.error(f"Ошибка PDF: {str(e)}")
        st.text(traceback.format_exc())
        return None

st.set_page_config(page_title="SEO AI Agent", page_icon="🔍", layout="wide")
st.title("🔍 SEO Multi-Agent System")

# SIDEBAR
with st.sidebar:
    st.header("Настройки анализа")
    url_input = st.text_input("URL сайта:", placeholder="https://example.com")
    niche_option = st.radio("Ниша/Топик:", ["Автоматически", "Вручную"])
    
    manual_topic = ""
    if niche_option == "Вручную":
        manual_topic = st.text_input("Введите тему:")

    start_button = st.button("🚀 Запустить анализ", use_container_width=True)
    
    if st.button("♻️ Сбросить всё"):
        for key in list(st.session_state.keys()):
            del st.session_state[key]
        st.rerun()

# LOGIC: RUN ANALYSIS
if start_button:
    if not url_input:
        st.error("Ошибка: Введите URL!")
    else:
        # Сброс старых результатов
        st.session_state['ru_report_content'] = None
        st.session_state['en_report_content'] = None
        st.session_state['pdf_ru_generated'] = False
        st.session_state['pdf_en_generated'] = False
        
        try:
            with st.status("🚀 Агенты приступают к работе...", expanded=True) as status:
                suffix = get_filename_from_url(url_input)
                st.session_state['suffix'] = suffix
                
                s_url = sanitize_input(url_input)
                s_topic = sanitize_input(manual_topic) if manual_topic else None
                
                agents = SEOAgents()
                tasks = SEOTasks()
                
                auditor = agents.auditor_agent()
                researcher = agents.researcher_agent()
                strategist = agents.strategist_agent()
                generalist = agents.general_specialist_agent()
                niche_analyst = agents.niche_analyst_agent()

                audit = tasks.audit_task(auditor, s_url)
                general = tasks.general_analysis_task(generalist, s_url)
                all_tasks = [audit, general]

                if s_topic:
                    research = tasks.research_task(researcher, s_topic, s_url)
                    all_tasks.append(research)
                    k_topic = s_topic
                else:
                    st.write("🔍 Определение тематики...")
                    detect = tasks.detect_niche_task(niche_analyst, s_url)
                    all_tasks.append(detect)
                    research = tasks.research_task(researcher, "{niche_output}", s_url)
                    research.context = [detect]
                    all_tasks.append(research)
                    k_topic = "auto-detected"

                st.write("📝 Формирование стратегии...")
                strategy_ru = tasks.strategy_task_ru(strategist, all_tasks, s_url, suffix)
                strategy_en = tasks.strategy_task_en(strategist, all_tasks, s_url, suffix)
                all_tasks.extend([strategy_ru, strategy_en])

                crew = Crew(
                    agents=[auditor, researcher, strategist, generalist, niche_analyst],
                    tasks=all_tasks,
                    process=Process.sequential,
                    verbose=True
                )

                crew.kickoff(inputs={'url': s_url, 'topic': k_topic, 'niche_output': 'the detected niche'})
                
                # Загружаем результаты в память
                ru_path = f"output/seo_report_ru_{suffix}.md"
                en_path = f"output/seo_report_en_{suffix}.md"
                
                if os.path.exists(ru_path):
                    with open(ru_path, "r") as f: st.session_state['ru_report_content'] = f.read()
                if os.path.exists(en_path):
                    with open(en_path, "r") as f: st.session_state['en_report_content'] = f.read()
                
                status.update(label="✅ Анализ завершен!", state="complete")
        except Exception as e:
            st.error(f"Ошибка при работе агентов: {e}")
            st.text(traceback.format_exc())

# LOGIC: DISPLAY RESULTS (Persistent)
if st.session_state['ru_report_content'] or st.session_state['en_report_content']:
    st.divider()
    tabs = st.tabs(["🇷🇺 Отчет RU", "🇺🇸 Report EN"])
    suffix = st.session_state['suffix']

    with tabs[0]:
        content_ru = st.session_state['ru_report_content']
        if content_ru:
            col1, col2 = st.columns([1, 4])
            with col1:
                if st.button("🛠 Подготовить PDF", key="gen_ru"):
                    with st.spinner("⏳..."):
                        path = create_pdf(content_ru, suffix, "ru")
                        if path: st.session_state['pdf_ru_generated'] = True
            
            with col2:
                if st.session_state.get('pdf_ru_generated'):
                    pdf_path = f"output/seo_report_ru_{suffix}.pdf"
                    if os.path.exists(pdf_path):
                        with open(pdf_path, "rb") as f:
                            st.download_button("📥 Скачать готовый PDF", f, file_name=f"seo_{suffix}_ru.pdf", mime="application/pdf")
            
            st.markdown(content_ru)
    
    with tabs[1]:
        content_en = st.session_state['en_report_content']
        if content_en:
            col1, col2 = st.columns([1, 4])
            with col1:
                if st.button("🛠 Prepare PDF", key="gen_en"):
                    with st.spinner("⏳..."):
                        path = create_pdf(content_en, suffix, "en")
                        if path: st.session_state['pdf_en_generated'] = True
            
            with col2:
                if st.session_state.get('pdf_en_generated'):
                    pdf_path = f"output/seo_report_en_{suffix}.pdf"
                    if os.path.exists(pdf_path):
                        with open(pdf_path, "rb") as f:
                            st.download_button("📥 Download ready PDF", f, file_name=f"seo_{suffix}_en.pdf", mime="application/pdf")
            
            st.markdown(content_en)
else:
    st.info("👈 Введите URL в боковой панели и нажмите кнопку запуска.")
