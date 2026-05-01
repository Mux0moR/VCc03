from crewai import Task

class SEOTasks:
    def detect_niche_task(self, agent, url):
        return Task(
            description=(
                f"Analyze the content of {url} and determine its primary niche, topic, "
                "and target audience. Be concise."
            ),
            expected_output=(
                "A one-sentence description of the website's primary niche and main topic."
            ),
            agent=agent
        )

    def audit_task(self, agent, url):
        return Task(
            description=(
                f"Audit the following website URL: {url}. "
                "Identify technical SEO issues, header structure (H1-H3), "
                "meta description presence, and keyword usage on the page."
            ),
            expected_output=(
                "A technical SEO audit report including current state, "
                "identified issues, and recommended structural fixes."
            ),
            agent=agent
        )

    def research_task(self, agent, topic, url):
        return Task(
            description=(
                f"Research the best keywords for the topic: '{topic}' that the website {url} should target. "
                "Analyze search intent and identify 10 target keywords."
            ),
            expected_output=(
                "A list of 10-15 target keywords with search volume context (if possible) "
                "and an analysis of why they are relevant to the topic."
            ),
            agent=agent
        )

    def general_analysis_task(self, agent, url):
        return Task(
            description=(
                f"Perform a general SEO analysis of {url}. "
                "Evaluate the brand's online presence, site structure, "
                "and general technical health. Look for broad opportunities for growth."
            ),
            expected_output=(
                "A broad SEO assessment covering site authority and general UX/UI observations."
            ),
            agent=agent
        )

    def strategy_task_ru(self, agent, context_tasks, url, filename_suffix):
        return Task(
            description=(
                f"На основании технического аудита, исследования ключевых слов и общего анализа сайта подготовьте подробную "
                f"SEO-стратегию и план оптимизации контента для сайта {url}. ОТЧЕТ ДОЛЖЕН БЫТЬ НА РУССКОМ ЯЗЫКЕ."
            ),
            expected_output=(
                "Подробный SEO-отчет в формате Markdown НА РУССКОМ ЯЗЫКЕ. Отчет ДОЛЖЕН включать: "
                "\n1. Краткое резюме"
                "\n2. Общий анализ здоровья сайта и авторитетности"
                "\n3. Результаты технического аудита"
                "\n4. Рекомендации по ключевым словам"
                "\n5. Контент-стратегия (конкретные изменения в тексте и структуре)"
                "\n6. Следующие шаги"
            ),
            agent=agent,
            context=context_tasks,
            output_file=f'output/seo_report_ru_{filename_suffix}.md'
        )

    def strategy_task_en(self, agent, context_tasks, url, filename_suffix):
        return Task(
            description=(
                f"Based on the technical audit, keyword research, and general site analysis, provide a detailed "
                f"SEO strategy and content optimization plan for the website {url}. THE REPORT MUST BE IN ENGLISH."
            ),
            expected_output=(
                "A comprehensive SEO report in Markdown format IN ENGLISH. The report MUST include: "
                "\n1. Executive Summary"
                "\n2. General Site Health & Authority Assessment"
                "\n3. Technical Audit Findings"
                "\n4. Keyword Recommendations"
                "\n5. Content Strategy (specific changes to text and structure)"
                "\n6. Next Steps"
            ),
            agent=agent,
            context=context_tasks,
            output_file=f'output/seo_report_en_{filename_suffix}.md'
        )
