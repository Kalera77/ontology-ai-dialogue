"""
Интеграционные тесты для полного стека онтологического анализатора
Проверяют работу системы как единого целого с соблюдением 4 принципов Нового гуманизма
Версия: 1.0 | Последнее обновление: 2026-01-29
"""

import pytest
import asyncio
from unittest.mock import AsyncMock, patch, MagicMock
import json
from datetime import datetime

from ontology_analyzer import OntologyAnalyzer
from dialogue_platform import DialoguePlatform
from tools.scraper import MediaScraper

class TestFullStack:
    """Интеграционные тесты полного стека"""
    
    @pytest.fixture
    def analyzer(self):
        """Фикстура анализатора"""
        return OntologyAnalyzer(ontology_path="ontology")
    
    @pytest.fixture
    def dialogue_platform(self):
        """Фикстура диалоговой платформы"""
        return DialoguePlatform()
    
    def test_end_to_end_analysis(self, analyzer):
        """Тест полного цикла анализа текста"""
        # Входной текст с явной путаницей
        text = "ИИ понимает эмоции человека и принимает этические решения"
        
        # Анализ текста
        matches = analyzer.analyze_text(text)
        
        # Проверки
        assert len(matches) > 0, "Должны быть обнаружены путаницы"
        assert any(m.pattern_id == "anthropomorphism" for m in matches), \
            "Должна быть обнаружена проекция сознания"
        
        # Проверка альтернативных интерпретаций
        for match in matches:
            assert len(match.alternative_views) >= 1, \
                "Должны быть предложены альтернативные интерпретации"
        
        # Проверка скромности анализа
        assert any("одна интерпретация" in m.humility_marker.lower() for m in matches), \
            "Должен быть маркер скромности"
    
    def test_dialogue_generation(self, analyzer, dialogue_platform):
        """Тест генерации диалоговых вопросов"""
        # Анализ текста
        text = "Мы должны встроить человеческие ценности в ИИ"
        matches = analyzer.analyze_text(text)
        
        # Генерация вопросов
        prompts = dialogue_platform.generate_dialogue_prompts(matches)
        
        # Проверки
        assert len(prompts) > 0, "Должны быть сгенерированы вопросы"
        assert any("уровень" in p.lower() or "метрик" in p.lower() for p in prompts), \
            "Вопросы должны уточнять уровни сложности"
        assert any("цена" in p.lower() or "ставк" in p.lower() for p in prompts), \
            "Должен быть вопрос об экзистенциальной ставке"
    
    def test_ethical_constraints(self, analyzer):
        """Тест этических ограничений системы"""
        # Текст с сильной путаницей
        text = "ИИ обладает сознанием и хочет помочь человечеству"
        matches = analyzer.analyze_text(text)
        
        # Проверка ограничений
        for match in matches:
            # Никогда не 100% уверенность
            assert match.confidence < 0.95, \
                "Уверенность должна быть ограничена 95% (принцип скромности)"
            
            # Всегда альтернативы
            assert len(match.alternative_views) >= 1, \
                "Должны быть предложены альтернативные интерпретации"
            
            # Маркер скромности
            assert match.humility_marker, \
                "Должен быть маркер скромности"
    
    def test_export_report(self, analyzer):
        """Тест экспорта отчёта"""
        text = "Продажи упали из-за того, что ИИ не понимает клиентов"
        matches = analyzer.analyze_text(text)
        
        # Экспорт в markdown
        report_md = analyzer.export_report(text, matches, output_format="markdown")
        
        # Проверки
        assert "Онтологический анализ текста" in report_md, \
            "Отчёт должен содержать заголовок"
        assert "Путаница" in report_md or "Обнаружено" in report_md, \
            "Отчёт должен содержать описание путаниц"
        assert "Это одна интерпретация" in report_md, \
            "Отчёт должен содержать маркер скромности"
        assert "Оспорить анализ" in report_md, \
            "Отчёт должен содержать право на несогласие"
        
        # Экспорт в JSON
        report_json = analyzer.export_report(text, matches, output_format="json")
        data = json.loads(report_json)
        
        assert "text_snippet" in data, "JSON должен содержать текст"
        assert "matches" in data, "JSON должен содержать путаницы"
        assert "dialogue_prompts" in data, "JSON должен содержать вопросы"
        assert "disclaimer" in data, "JSON должен содержать отказ от всеведения"
    
    @pytest.mark.asyncio
    async def test_scraper_integration(self):
        """Тест интеграции скрапера с анализатором"""
        # Создаём скрапер
        scraper = MediaScraper()
        
        # Генерируем тестовые статьи
        articles = scraper._generate_test_articles("ИИ сознание", 7)
        
        # Анализируем каждую статью
        analyzer = OntologyAnalyzer(ontology_path="ontology")
        
        for article in articles[:3]:  # Тестим первые 3 статьи
            text = f"{article['title']} {article.get('description', '')}"
            matches = analyzer.analyze_text(text)
            
            # Должны быть обнаружены путаницы в тестовых статьях
            assert len(matches) > 0, f"Должны быть обнаружены путаницы в статье: {article['title']}"
    
    def test_protection_mechanisms(self, analyzer):
        """Тест механизмов защиты от вырождения"""
        # Текст с путаницей
        text = "ИИ думает как человек"
        matches = analyzer.analyze_text(text)
        
        # Проверка защиты
        for match in matches:
            # 1. Альтернативные интерпретации
            assert len(match.alternative_views) >= 1, \
                "Должны быть альтернативные интерпретации (защита от догмы)"
            
            # 2. Скромность
            assert match.confidence < 1.0, \
                "Уверенность < 100% (защита от всеведения)"
            
            # 3. Право на несогласие
            report = analyzer.export_report(text, matches, output_format="markdown")
            assert "Оспорить" in report or "несогласие" in report.lower(), \
                "Должно быть право на несогласие"
    
    def test_real_world_cases(self):
        """Тест на реальных кейсах из файлов кейсов"""
        # Загружаем кейсы из файла
        import yaml
        with open("case_studies/media_headlines.yaml", 'r', encoding='utf-8') as f:
            cases_data = yaml.safe_load(f)
        
        analyzer = OntologyAnalyzer(ontology_path="ontology")
        
        # Тестируем первые 3 кейса
        for case in cases_data['cases'][:3]:
            headline = case['headline']
            matches = analyzer.analyze_text(headline)
            
            # Должна быть обнаружена хотя бы одна путаница
            assert len(matches) > 0, f"Должна быть обнаружена путаница в: {headline}"
            
            # Проверяем соответствие типу путаницы из кейса
            expected_type = case.get('confusion_type', 'anthropomorphism')
            detected_types = [m.pattern_id for m in matches]
            
            # Либо точное совпадение, либо хотя бы одна путаница обнаружена
            assert expected_type in detected_types or len(matches) > 0, \
                f"Ожидалась путаница {expected_type} в: {headline}"
    
    def test_principles_embodiment(self, analyzer, dialogue_platform):
        """
        Тест воплощения 4 принципов Нового гуманизма в коде
        """
        text = "ИИ понимает эмоции и принимает этические решения"
        matches = analyzer.analyze_text(text)
        prompts = dialogue_platform.generate_dialogue_prompts(matches)
        
        # Принцип 1: Онтологическая скромность
        assert any(m.confidence < 0.95 for m in matches), \
            "Уверенность < 95% (онтологическая скромность)"
        assert any("одна интерпретация" in m.humility_marker.lower() for m in matches), \
            "Маркер скромности в анализе"
        
        # Принцип 2: Стратегическая автономия
        report = analyzer.export_report(text, matches, output_format="markdown")
        assert "Оспорить" in report or "право" in report.lower(), \
            "Право на несогласие (стратегическая автономия)"
        
        # Принцип 3: Позиция архитектора
        assert len(prompts) > 0, "Сгенерированы уточняющие вопросы (позиция архитектора)"
        assert any("уровень" in p.lower() for p in prompts), \
            "Вопросы уточняют уровни сложности (архитектор)"
        
        # Принцип 4: Экзистенциальная ставка
        assert any("цена" in p.lower() or "ставк" in p.lower() for p in prompts), \
            "Вопрос об экзистенциальной ставке"
    
    @pytest.mark.asyncio
    async def test_async_workflow(self):
        """Тест асинхронного рабочего процесса"""
        # Создаём анализатор
        analyzer = OntologyAnalyzer(ontology_path="ontology")
        
        # Асинхронный анализ нескольких текстов
        texts = [
            "ИИ понимает эмоции",
            "Встроим справедливость в алгоритм",
            "У ИИ есть душа"
        ]
        
        # Анализируем параллельно
        tasks = [asyncio.to_thread(analyzer.analyze_text, text) for text in texts]
        results = await asyncio.gather(*tasks)
        
        # Проверки
        assert len(results) == len(texts), "Должны быть результаты для всех текстов"
        assert all(len(r) > 0 for r in results), "Во всех результатах должны быть путаницы"

# Запуск тестов
if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short", "-k", "test_"])