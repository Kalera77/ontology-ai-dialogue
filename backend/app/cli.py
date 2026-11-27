#!/usr/bin/env python3
"""
main.py
=======
Точка входа онтологического анализатора дискуссий об ИИ.

Этическая позиция (воплощение философии «Непостижимость как дар»):
• Не продаём спасение — даём инструмент для осознания уязвимостей
• Не тренируем ИИ на собранных данных без явного согласия
• Не манипулируем пользователями — создаём пространство для диалога
• Защищаем от цифрового феодализма через анализ путаниц и выгодополучателей

4 принципа Нового гуманизма (гл.15 книги):
1. Онтологическая скромность — уверенность всегда < 0.95
2. Стратегическая автономия — право на несогласие встроено в архитектуру
3. Позиция архитектора — вопросы вместо утверждений
4. Экзистенциальная ставка — система публично признаёт ошибки

Версия: 1.0 | Последнее обновление: 2026-02-01
Автор: Валерий Калинин
"""

import asyncio
import json
import logging
import os
import sys
from pathlib import Path
from typing import Optional, Dict, Any

# Корень проекта: .../ontology-ai-dialogue
PROJECT_ROOT = Path(__file__).resolve().parents[2]

# Модули анализатора лежат в tools/ и импортируются как analyzer, validator, scraper.
# Добавляем корень и tools в sys.path, чтобы CLI работал из любой рабочей папки.
for _path in (str(PROJECT_ROOT), str(PROJECT_ROOT / "tools")):
    if _path not in sys.path:
        sys.path.insert(0, _path)

# Настройка логирования ДО импорта других модулей.
# Файл лога — рядом с проектом (или путь из ONTOLOGY_LOG_PATH), чтобы не писать
# в текущую папку. Если писать некуда — остаёмся на консоли.
_handlers = [logging.StreamHandler(sys.stdout)]
try:
    _log_path = Path(os.getenv("ONTOLOGY_LOG_PATH", str(PROJECT_ROOT / "logs" / "ontology_analyzer.log")))
    _log_path.parent.mkdir(parents=True, exist_ok=True)
    _handlers.append(logging.FileHandler(_log_path, encoding="utf-8"))
except OSError as _exc:  # noqa: F841
    pass

logging.basicConfig(
    level=os.getenv("ONTOLOGY_LOG_LEVEL", "INFO"),
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=_handlers,
)
logger = logging.getLogger(__name__)

# ============================================================================
# ИМПОРТ КОМПОНЕНТОВ С ФОЛБЭКОМ ПРИ ОТСУТСТВИИ ФАЙЛОВ
# ============================================================================

try:
    from analyzer import OntologyAnalyzer
    logger.info("✓ Загружен основной онтологический анализатор")
except ImportError as e:
    logger.warning(f"⚠️  Основной анализатор недоступен: {e}. Используем комбинированный.")
    try:
        from combined_analyzer import CombinedOntologicalAnalyzer as OntologyAnalyzer
        logger.info("✓ Загружен комбинированный анализатор")
    except ImportError as e2:
        logger.error(f"❌ Критическая ошибка: ни один анализатор недоступен: {e2}")
        sys.exit(1)

try:
    from power_relations_analyzer import PowerRelationsAnalyzer
    logger.info("✓ Загружен анализатор властных отношений")
except ImportError as e:
    logger.warning(f"⚠️  Анализатор властных отношений недоступен: {e}")
    PowerRelationsAnalyzer = None

try:
    from validator import ExpertValidator
    logger.info("✓ Загружен валидатор с экспертами")
except ImportError as e:
    logger.warning(f"⚠️  Валидатор недоступен: {e}")
    ExpertValidator = None

try:
    from scraper import OntologyCaseScraper
    logger.info("✓ Загружен сборщик кейсов")
except ImportError as e:
    logger.warning(f"⚠️  Сборщик кейсов недоступен: {e}")
    OntologyCaseScraper = None


# ============================================================================
# ОСНОВНОЙ КЛАСС СИСТЕМЫ
# ============================================================================

class PragmaticPedant:
    """
    «Прагматичный зануда» — онтологический анализатор дискуссий об ИИ.
    
    Архитектурные принципы:
    • Анализ путаниц как точек уязвимости для цифрового феодализма (гл.17)
    • Раскрытие тщеславия как онтологической уязвимости (гл.9)
    • Анализ выгодополучателей каждой путаницы
    • Право пользователя на оспаривание любого анализа
    
    Этические ограничения (гарантированы кодом):
    • Никогда не утверждает 100% уверенность (онтологическая скромность)
    • Всегда предоставляет путь для несогласия (стратегическая автономия)
    • Никогда не тренирует ИИ на собранных данных без согласия
    • Каждый анализ содержит дисклеймер об ограниченности
    """
    
    def __init__(
        self,
        ontology_path: str = "ontology",
        enable_power_analysis: bool = True,
        enable_validation: bool = True,
        enable_scraping: bool = False
    ):
        self.ontology_path = Path(ontology_path)
        if not self.ontology_path.is_absolute():
            self.ontology_path = PROJECT_ROOT / self.ontology_path
        self.enable_power_analysis = enable_power_analysis
        self.enable_validation = enable_validation
        self.enable_scraping = enable_scraping
        
        # Инициализация компонентов с фолбэком
        try:
            self.analyzer = OntologyAnalyzer(ontology_path=str(self.ontology_path))
            logger.info(f"✓ Онтологический анализатор инициализирован с путями: {self.ontology_path}")
        except Exception as e:
            logger.warning(f"⚠️  Ошибка загрузки онтологии из {self.ontology_path}: {e}")
            logger.info("🔄 Используем встроенные правила (фолбэк)")
            self.analyzer = OntologyAnalyzer()  # Без параметров — встроенные правила
        
        self.power_analyzer = None
        if enable_power_analysis and PowerRelationsAnalyzer:
            try:
                self.power_analyzer = PowerRelationsAnalyzer()
                logger.info("✓ Анализатор властных отношений активирован")
            except Exception as e:
                logger.warning(f"⚠️  Ошибка инициализации анализатора власти: {e}")
        
        self.validator = None
        if enable_validation and ExpertValidator:
            try:
                self.validator = ExpertValidator()
                logger.info("✓ Валидатор с экспертами активирован")
            except Exception as e:
                logger.warning(f"⚠️  Ошибка инициализации валидатора: {e}")
        
        self.scraper = None
        if enable_scraping and OntologyCaseScraper:
            try:
                self.scraper = OntologyCaseScraper(output_dir="case_studies")
                logger.info("✓ Сборщик кейсов активирован")
            except Exception as e:
                logger.warning(f"⚠️  Ошибка инициализации сборщика: {e}")
        
        # Этический дисклеймер системы (гарантирован кодом)
        self.system_humility_marker = (
            "«Прагматичный зануда» — инструмент для осознания онтологических уязвимостей, "
            "а не претензия на истину. Непостижимость между уровнями (Материя→Разум) — "
            "условие свободы, а не недостаток познания. Система уважает ваше право на несогласие."
        )
        
        logger.info("✅ Система «Прагматичный зануда» готова к работе")
        logger.info(f"   Онтология: {self.ontology_path}")
        logger.info(f"   Анализ власти: {'включён' if self.power_analyzer else 'отключён'}")
        logger.info(f"   Валидация: {'включена' if self.validator else 'отключена'}")
        logger.info(f"   Сбор кейсов: {'включён' if self.scraper else 'отключён'}")

    async def analyze_text(self, text: str, validate: bool = True) -> Dict[str, Any]:
        """
        Полный анализ текста с интеграцией всех компонентов.
        
        Возвращает структуру с:
        • Онтологическими путаницами
        • Анализом властных отношений (если включён)
        • Результатом валидации (если включена)
        • Этическим дисклеймером (гарантированно)
        • Путём для оспаривания (гарантированно)
        """
        if not text or not text.strip():
            return {
                "error": "Пустой текст",
                "disclaimer": self.system_humility_marker,
                "can_disagree": True,
                "disagreement_path": "/api/v1/disagree"
            }
        
        logger.info(f"Анализ текста: {text[:60]}...")
        
        # Шаг 1: Онтологический анализ
        try:
            analysis = self.analyzer.analyze_text(text)
        except Exception as e:
            logger.error(f"Ошибка онтологического анализа: {e}")
            return {
                "error": f"Ошибка анализа: {str(e)}",
                "original_text": text,
                "disclaimer": self.system_humility_marker,
                "can_disagree": True,
                "disagreement_path": "/api/v1/disagree"
            }
        
        result = {
            "original_text": text,
            "ontology_analysis": self._serialize_analysis(analysis),
            "disclaimer": self.system_humility_marker,
            "can_disagree": True,
            "disagreement_path": "/api/v1/disagree",
            "socratic_prompts": analysis.dialogue_prompts[:4]  # Первые 4 вопроса
        }
        
        # Шаг 2: Анализ властных отношений (если включён)
        if self.power_analyzer:
            try:
                power_result = self.power_analyzer.analyze_power_relations(text)
                result["power_relations"] = {
                    "primary_relation": power_result.primary_relation.value,
                    "confidence": power_result.confidence,
                    "feudalism_indicators": power_result.feudalism_indicators,
                    "socratic_questions": power_result.socratic_questions[:3],
                    "power_analysis": power_result.humility_marker
                }
                logger.info(f"✓ Анализ власти завершён: {power_result.primary_relation.value}")
            except Exception as e:
                logger.warning(f"⚠️  Ошибка анализа власти: {e}")
        
    
        # Шаг 3: Валидация (если включена и запрошена)
        if validate and self.validator:
            try:
                validation = await self.validator.validate_analysis(
                    result["ontology_analysis"], {}
                )
                result["validation"] = {
                    "status": validation.status.value,
                    "confidence": validation.confidence,
                    "issues_found": validation.issues_found,
                    "suggestions": validation.suggestions,
                    "expert_feedback_count": len(validation.expert_feedback)
                }
                logger.info(f"✓ Валидация завершена: {validation.status.value}")
            except Exception as e:
                logger.warning(f"⚠️  Ошибка валидации: {e}")
        
        # Шаг 4: Гарантия онтологической скромности (кодовая защита)
        if "ontology_analysis" in result and "confidence" in result["ontology_analysis"]:
            if result["ontology_analysis"]["confidence"] >= 0.95:
                result["ontology_analysis"]["confidence"] = 0.94
                logger.warning("⚠️  Принудительное снижение уверенности до 0.94 (онтологическая скромность)")
        
        # Шаг 5: Гарантия права на несогласие (кодовая защита)
        result["disagreement_invitation"] = (
            "Это одна интерпретация. Как бы вы оспорили этот анализ? "
            "Какой смысл вашей формулировки теряется в этом разборе?"
        )
        
        logger.info("✅ Анализ завершён успешно")
        return result

    def _serialize_analysis(self, analysis) -> Dict[str, Any]:
        """Сериализация результата анализа в JSON-совместимый формат"""
        try:
            data = analysis.to_dict()
        except AttributeError:
            # Фолбэк для объектов без to_dict()
            data = {
                "text": getattr(analysis, "original_text", getattr(analysis, "text", "")),
                "confusions": [
                    {
                        "type": getattr(c, "confusion_type", getattr(c, "type", "unknown")).value
                            if hasattr(getattr(c, "confusion_type", None), "value")
                            else str(getattr(c, "confusion_type", "unknown")),
                        "description": getattr(c, "description", ""),
                        "confidence": float(getattr(c, "confidence", 0.0)),
                        "matched_text": getattr(c, "matched_text", getattr(c, "detected_pattern", "")),
                        "socratic_prompt": getattr(c, "socratic_prompt", ""),
                        "reframing_suggestion": getattr(c, "reframing_suggestion", ""),
                        "power_analysis": getattr(c, "power_analysis", ""),
                        "vulnerability_type": getattr(c, "vulnerability_type", "")
                    }
                    for c in getattr(analysis, "confusions", [])
                ],
                "confidence": float(getattr(analysis, "confidence", 0.0)),
                "levels_involved": [
                    level.value if hasattr(level, "value") else str(level)
                    for level in getattr(analysis, "levels_involved", [])
                ],
                "dialogue_prompts": getattr(analysis, "dialogue_prompts", []),
                "disclaimer": getattr(analysis, "disclaimer", self.system_humility_marker)
            }
        
        # Стратегическая автономия встроена в саму схему ответа
        data.setdefault("can_disagree", True)
        data.setdefault("disagreement_path", "/api/v1/disagree")
        return data

    async def scrape_cases(self, sources: Optional[list] = None, days: int = 7) -> Dict[str, Any]:
        """
        Сбор кейсов онтологических путаниц из реальных источников.

        Этические гарантии (встроены в код):
        • Собираем только публичные данные или тестовые примеры
        • Не используем данные для тренировки ИИ без согласия
        • Каждый кейс содержит фильтр «кожи в игре» и анализ выгодополучателей
        """
        if not self.scraper:
            return {
                "error": "Сборщик кейсов не инициализирован",
                "note": "Запустите систему с параметром --enable-scraping для активации"
            }
        
        if sources is None:
            sources = ["media", "academic", "twitter", "policy"]
        
        logger.info(f"Сбор кейсов из источников: {sources}")
        
        try:
            cases = await self.scraper.scrape_all_sources(days=days)
            
            # Сохранение кейсов
            saved_files = self.scraper.save_cases_to_yaml(cases, force=False)
            
            return {
                "status": "success",
                "total_cases": sum(len(c) for c in cases.values()),
                "sources": {src: len(cases.get(src, [])) for src in sources},
                "saved_files": saved_files,
                "ethical_note": (
                    "Кейсы собраны для образовательных целей и диалога. "
                    "Не используются для тренировки ИИ без явного согласия авторов."
                )
            }
        except Exception as e:
            logger.error(f"Ошибка сбора кейсов: {e}")
            return {
                "error": str(e),
                "status": "failed"
            }

    def get_system_status(self) -> Dict[str, Any]:
        """Возвращает статус системы и её этические гарантии"""
        return {
            "system_name": "Прагматичный зануда",
            "version": "1.0",
            "philosophical_basis": "Непостижимость как дар (В. Калинин)",
            "components": {
                "ontology_analyzer": "active",
                "power_relations_analyzer": "active" if self.power_analyzer else "inactive",
                "validator": "active" if self.validator else "inactive",
                "scraper": "active" if self.scraper else "inactive"
            },
            "ethical_guarantees": {
                "ontological_humility": "Уверенность всегда < 0.95 (гарантировано кодом)",
                "strategic_autonomy": "Право на несогласие встроено в каждый анализ",
                "architect_position": "Вопросы вместо утверждений (сократические провокации)",
                "existential_stake": "Система признаёт ошибки и учится на фидбеке"
            },
            "humility_marker": self.system_humility_marker,
            "warning": (
                "Эта система НЕ предназначена для: "
                "(а) тренировки ИИ на собранных данных без согласия, "
                "(б) манипуляции пользователями, "
                "(в) утверждения онтологической истины. "
                "Она создаёт пространство для диалога о путаницах в дискуссиях об ИИ."
            )
        }


# ============================================================================
# КОНСОЛЬНЫЙ ИНТЕРФЕЙС (запуск за 1 минуту без зависимостей)
# ============================================================================

def console_interface():
    """Простой консольный интерфейс для быстрого старта MVP"""
    print("=" * 80)
    print("ПРАГМАТИЧНЫЙ ЗАНУДА")
    print("Онтологический анализатор дискуссий об ИИ")
    print("=" * 80)
    print()
    print("Воплощение философии «Непостижимость как дар» в код")
    print("Автор: Валерий Калинин")
    print()
    print("Этическая позиция:")
    print("  • Не продаём спасение — даём инструмент для осознания уязвимостей")
    print("  • Защищаем от цифрового феодализма через анализ путаниц")
    print("  • Раскрываем тщеславие как онтологическую уязвимость (гл.9)")
    print("  • Анализируем выгодополучателей каждой путаницы (гл.17)")
    print()
    print("=" * 80)
    print()
    
    # Инициализация системы
    try:
        system = PragmaticPedant(
            ontology_path="ontology",
            enable_power_analysis=True,
            enable_validation=True,
            enable_scraping=False
        )
    except Exception as e:
        logger.error(f"Критическая ошибка инициализации: {e}")
        print(f"❌ Ошибка инициализации системы: {e}")
        print("Проверьте наличие файлов онтологии в директории 'ontology/'")
        print("Или запустите с встроенными правилами (фолбэк):")
        print("   python main.py --fallback")
        return
    
    # Демонстрационные примеры
    demo_examples = [
        "ИИ понимает мои эмоции и хочет мне помочь",
        "Мы встроили этику в алгоритм через функцию потерь",
        "При достаточной сложности у ИИ внезапно появится сознание",
        "Мне нравится, что ИИ меня понимает лучше, чем люди"
    ]
    
    print("ДЕМОНСТРАЦИОННЫЕ ПРИМЕРЫ (введите номер или свой текст):")
    for i, example in enumerate(demo_examples, 1):
        print(f"  {i}. «{example}»")
    print("  0. Ввести свой текст")
    print()
    
    while True:
        try:
            choice = input("Ваш выбор (Ctrl+C для выхода): ").strip()
            
            if choice == "0":
                text = input("Введите текст для анализа: ").strip()
            elif choice.isdigit() and 1 <= int(choice) <= len(demo_examples):
                text = demo_examples[int(choice) - 1]
            else:
                print("⚠️  Неверный выбор. Попробуйте снова.")
                continue
            
            if not text:
                print("⚠️  Пустой текст. Попробуйте снова.")
                continue
            
            print()
            print("-" * 80)
            print(f"АНАЛИЗ: «{text}»")
            print("-" * 80)
            print()
            
            # Анализ текста
            result = asyncio.run(system.analyze_text(text, validate=False))
            
            if "error" in result:
                print(f"❌ Ошибка: {result['error']}")
                print()
                continue
            
            # Вывод результатов
            print("ОНТОЛОГИЧЕСКИЕ ПУТИЦЫ:")
            if result["ontology_analysis"].get("confusions"):
                for i, confusion in enumerate(result["ontology_analysis"]["confusions"], 1):
                    print(f"\n{i}. [{confusion['type'].upper()}] (уверенность: {confusion['confidence']:.0%})")
                    print(f"   Фраза: «{confusion['matched_text']}»")
                    print(f"   Путаница: {confusion['description']}")
                    if confusion.get("vulnerability_type"):
                        print(f"   Уязвимость: {confusion['vulnerability_type']}")
                    if confusion.get("power_analysis"):
                        print(f"   Анализ власти: {confusion['power_analysis']}")
            else:
                print("   ✓ Онтологических уязвимостей не обнаружено")
            
            print()
            print("💡 СОКРАТИЧЕСКИЕ ВОПРОСЫ (позиция архитектора):")
            for i, prompt in enumerate(result["socratic_prompts"][:3], 1):
                print(f"   {i}. {prompt}")
            
            print()
            print("⚖️  АНАЛИЗ ВЛАСТНЫХ ОТНОШЕНИЙ:")
            if "power_relations" in result:
                pr = result["power_relations"]
                print(f"   Отношение: {pr['primary_relation']}")
                print(f"   Уверенность: {pr['confidence']:.0%}")
                if pr.get("feudalism_indicators"):
                    print(f"   Индикаторы цифрового феодализма:")
                    for ind in pr["feudalism_indicators"][:2]:
                        print(f"     • {ind}")
                print()
                print("   Вопросы о выгодополучателях:")
                for q in pr.get("socratic_questions", [])[:2]:
                    print(f"     • {q}")
            else:
                print("   (анализ власти отключён — запустите с --enable-power-analysis)")
            
            print()
            print("📜 ЭТИЧЕСКИЙ ДИСКЛЕЙМЕР (онтологическая скромность):")
            print(f"   {result['disclaimer']}")
            
            print()
            print("❓ ПРАВО НА НЕСОГЛАСИЕ (стратегическая автономия):")
            print(f"   {result['disagreement_invitation']}")
            
            print()
            print("-" * 80)
            print()
            
        except KeyboardInterrupt:
            print()
            print()
            print("=" * 80)
            print("СИСТЕМА ЗАВЕРШЕНА")
            print("=" * 80)
            print()
            print("«Самый большой враг \"караван-сарая\" — его собственная")
            print("уверенность в избранности» — В. Калинин, «Непостижимость как дар»")
            print()
            print("Эта система:")
            print("  • Не продаёт спасение")
            print("  • Не утверждает онтологическую истину")
            print("  • Даёт инструмент для осознания собственной уязвимости")
            print("  • Защищает от цифрового феодализма через анализ путаниц")
            print()
            print("Непостижимость между уровнями — условие свободы,")
            print("а не недостаток познания.")
            print("=" * 80)
            break
        except Exception as e:
            logger.error(f"Неожиданная ошибка: {e}")
            print(f"❌ Неожиданная ошибка: {e}")
            import traceback
            traceback.print_exc()


# ============================================================================
# WEB-ИНТЕРФЕЙС НА STREAMLIT (50 строк для быстрой демонстрации)
# ============================================================================

def streamlit_app():
    """
    Минимальный веб-интерфейс на Streamlit.
    Запуск: streamlit run main.py --server.port 8501
    """
    try:
        import streamlit as st
    except ImportError:
        print("❌ Streamlit не установлен. Установите: pip install streamlit")
        print("Или используйте консольный интерфейс: python main.py")
        return
    
    st.set_page_config(
        page_title="Прагматичный зануда",
        page_icon="🔍",
        layout="wide"
    )
    
    st.title("🔍 Прагматичный зануда")
    st.markdown(
        "Онтологический анализатор дискуссий об ИИ. "
        "Воплощение философии «Непостижимость как дар» в код."
    )
    
    # Инициализация системы (кэширование)
    @st.cache_resource
    def get_system():
        return PragmaticPedant(
            ontology_path="ontology",
            enable_power_analysis=True,
            enable_validation=False,
            enable_scraping=False
        )
    
    system = get_system()
    
    # Поле ввода
    text = st.text_area(
        "Введите текст для анализа дискуссии об ИИ",
        placeholder="Пример: «ИИ понимает мои эмоции и хочет мне помочь»",
        height=100
    )
    
    if st.button("Анализировать", type="primary"):
        if not text.strip():
            st.warning("⚠️ Введите текст для анализа")
        else:
            with st.spinner("Анализирую онтологические уязвимости..."):
                result = asyncio.run(system.analyze_text(text, validate=False))
            
            if "error" in result:
                st.error(f"Ошибка: {result['error']}")
            else:
                # Отображение путаниц
                st.subheader("⚠️ Обнаруженные онтологические уязвимости")
                confusions = result["ontology_analysis"].get("confusions", [])
                if confusions:
                    for i, c in enumerate(confusions, 1):
                        with st.expander(f"{i}. {c['type'].upper()} ({c['confidence']:.0%})"):
                            st.markdown(f"**Фраза:** «{c['matched_text']}»")
                            st.markdown(f"**Путаница:** {c['description']}")
                            if c.get("vulnerability_type"):
                                st.markdown(f"**Уязвимость:** `{c['vulnerability_type']}`")
                            if c.get("power_analysis"):
                                st.markdown(f"**Анализ власти:** {c['power_analysis']}")
                else:
                    st.success("✅ Онтологических уязвимостей не обнаружено")
                
                # Сократические вопросы
                st.subheader("💡 Вопросы для диалога (позиция архитектора)")
                for prompt in result["socratic_prompts"][:3]:
                    st.info(prompt)
                
                # Дисклеймер
                st.subheader("📜 Этический дисклеймер")
                st.caption(result["disclaimer"])
                
                # Право на несогласие
                st.subheader("❓ Ваше право на несогласие")
                st.warning(result["disagreement_invitation"])
    
    # Этическое напоминание в сайдбаре
    st.sidebar.title("Этические принципы")
    st.sidebar.markdown("""
    **Онтологическая скромность**  
    Уверенность всегда < 0.95
    
    **Стратегическая автономия**  
    Право на несогласие встроено
    
    **Позиция архитектора**  
    Вопросы вместо утверждений
    
    **Экзистенциальная ставка**  
    Система признаёт ошибки
    """)
    st.sidebar.markdown("---")
    st.sidebar.markdown(
        "«Непостижимость между уровнями —\n"
        "условие свободы, а не недостаток познания»"
    )


# ============================================================================
# CLI ИНТЕРФЕЙС
# ============================================================================

def main():
    """Основная точка входа с поддержкой аргументов командной строки"""
    import argparse
    
    parser = argparse.ArgumentParser(
        description="Прагматичный зануда — онтологический анализатор дискуссий об ИИ",
        epilog="Пример: python main.py --text 'ИИ понимает мои эмоции'"
    )
    parser.add_argument(
        "--text",
        help="Текст для анализа (если не указан — запускается интерактивный режим)"
    )
    parser.add_argument(
        "--file",
        help="Файл с текстом для анализа (кодировка UTF-8)"
    )
    parser.add_argument(
        "--scrape",
        action="store_true",
        help="Собрать кейсы онтологических путаниц из реальных источников"
    )
    parser.add_argument(
        "--sources",
        nargs="+",
        default=["media", "academic"],
        help="Источники для сбора кейсов (по умолчанию: media academic)"
    )
    parser.add_argument(
        "--days",
        type=int,
        default=7,
        help="Количество дней для поиска кейсов (по умолчанию: 7)"
    )
    parser.add_argument(
        "--web",
        action="store_true",
        help="Запустить веб-интерфейс на Streamlit"
    )
    parser.add_argument(
        "--status",
        action="store_true",
        help="Показать статус системы и её этические гарантии"
    )
    parser.add_argument(
        "--fallback",
        action="store_true",
        help="Использовать встроенные правила при отсутствии файлов онтологии"
    )
    parser.add_argument(
        "--disable-power-analysis",
        action="store_true",
        help="Отключить анализ властных отношений"
    )
    parser.add_argument(
        "--disable-validation",
        action="store_true",
        help="Отключить валидацию с экспертами"
    )
    parser.add_argument(
        "--markdown",
        nargs="?",
        const="-",
        help="Экспортировать разбор в Markdown: путь к файлу или - для stdout"
    )
    
    args = parser.parse_args()
    
    # Веб-интерфейс
    if args.web:
        streamlit_app()
        return
    
    # Инициализация системы
    system = PragmaticPedant(
        ontology_path="ontology" if not args.fallback else None,
        enable_power_analysis=not args.disable_power_analysis,
        enable_validation=not args.disable_validation,
        enable_scraping=args.scrape
    )
    
    def _print_result(result: Dict[str, Any], source_text: str) -> None:
        """Печатает JSON или Markdown по флагу --markdown."""
        if not args.markdown:
            print(json.dumps(result, ensure_ascii=False, indent=2))
            return
        try:
            from markdown_export import render_markdown
        except ImportError:
            sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "tools"))
            from markdown_export import render_markdown
        title = source_text.strip().splitlines()[0][:80] if source_text.strip() else "Онтологический разбор"
        markdown = render_markdown(result, title=title)
        if args.markdown == "-":
            print(markdown)
        else:
            Path(args.markdown).write_text(markdown, encoding="utf-8")
            print(f"✅ Markdown сохранён: {args.markdown}")

    # Статус системы
    if args.status:
        status = system.get_system_status()
        print(json.dumps(status, ensure_ascii=False, indent=2))
        return
    
    # Сбор кейсов
    if args.scrape:
        print("🔄 Сбор кейсов онтологических путаниц...")
        result = asyncio.run(system.scrape_cases(sources=args.sources, days=args.days))
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return
    
    # Анализ из файла
    if args.file:
        try:
            with open(args.file, 'r', encoding='utf-8') as f:
                text = f.read()
            result = asyncio.run(system.analyze_text(text, validate=not args.disable_validation))
            _print_result(result, text)
            return
        except Exception as e:
            print(f"❌ Ошибка чтения файла: {e}")
            return
    
    # Анализ из аргумента
    if args.text:
        result = asyncio.run(system.analyze_text(args.text, validate=not args.disable_validation))
        _print_result(result, args.text)
        return
    
    # Интерактивный режим (по умолчанию)
    console_interface()


# ============================================================================
# ТОЧКА ВХОДА
# ============================================================================

if __name__ == "__main__":
    # Проверка минимальных требований
    required_dirs = ["ontology", "confusion_patterns", "dialogue_templates"]
    missing_dirs = [d for d in required_dirs if not Path(d).exists()]
    
    if missing_dirs:
        logger.warning(f"⚠️  Отсутствуют директории: {', '.join(missing_dirs)}")
        logger.info("🔄 Система использует встроенные правила (фолбэк)")
        logger.info("💡 Для полной функциональности создайте директории и поместите YAML-файлы онтологии")
    
    main()