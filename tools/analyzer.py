"""
analyzer.py
===========
Ядро онтологического анализатора дискуссий об ИИ.

Философская основа:
- Онтологическая скромность: уверенность всегда < 0.95 (гл.2 книги)
- Тщеславие как онтологическая уязвимость (гл.9)
- Профессиональная деформация как бегство от диалога (гл.13)
- Цифровой феодализм через легитимацию путаниц (гл.17)

Архитектурный принцип:
Система не утверждает истину — создаёт пространство для осознания
собственной уязвимости в дискуссиях об ИИ.
"""

import re
import uuid
import yaml
from pathlib import Path
from typing import List, Dict, Optional, Tuple, Any
from enum import Enum
from dataclasses import dataclass, field
import logging

# Настройка логирования
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Маркеры, без которых LLM-проверка не нужна: техническое описание («модель
# предсказывает коллапс») или корпоративная власть — не её компетенция.
_LLM_MARKERS = re.compile(
    r"(?<![а-яёa-z])(?:понима|чувств|осозна|пережива|боится|страшн|стыдн|"
    r"хочет|жела|стремит|намерен|доверя|любит|ненавид|груст|раду|сознани|"
    r"самосознани|этик|ценност|встрои|внедри|заложи)"
    r"|(?<![a-z])(?:understand|feel|fear|want|conscious|sentient|ethic|moral|value)(?![a-z])",
    re.IGNORECASE,
)

try:
    from paraphrase import augment_rules
    from llm_reviewer import reviewer_from_env
    from linguistic_guard import check as guard_check
    from lang_en import build_en_rules
except ImportError:  # запуск как пакета
    from .paraphrase import augment_rules
    from .llm_reviewer import reviewer_from_env
    from .linguistic_guard import check as guard_check
    from .lang_en import build_en_rules


class ConfusionType(Enum):
    """Типы онтологических путаниц как точек уязвимости для контроля"""
    ANTHROPOMORPHISM = "anthropomorphism"          # Приписывание квалиа системе без них
    CATEGORY_ERROR = "category_error"               # Смешение уровней онтологии
    INTENTIONALITY_CONFUSION = "intentionality"     # Путаница оптимизации и намерения
    EMERGENCE_CONFUSION = "emergence"               # Вера в "магический порог"


@dataclass
class Confusion:
    """Онтологическая путаница как структурная уязвимость"""
    confusion_type: ConfusionType
    description: str                    # Что именно смешано
    confidence: float                   # Уверенность (всегда < 0.95 — онтологическая скромность)
    detected_pattern: str               # Конкретная фраза, вызвавшая срабатывание
    socratic_prompt: str                # Вопрос для возврата к диалогу с Другим (гл.15)
    reframing_suggestion: str           # Переформулировка без потери замысла автора
    power_analysis: str                 # Кому выгодна эта путаница? (гл.17)
    vulnerability_type: str             # Какая уязвимость раскрыта (тщеславие, деформация...)
    rule_id: str = ""                  # Какое правило сработало (для прозрачности)

    def __post_init__(self):
        """Гарантия онтологической скромности: система никогда не утверждает 100%"""
        if self.confidence >= 0.95:
            self.confidence = 0.94  # Максимум — 94%. 5% — пространство для непостижимого


@dataclass
class AnalysisResult:
    """Результат анализа как карта онтологических уязвимостей"""
    original_text: str
    confusions: List[Confusion] = field(default_factory=list)
    overall_assessment: str = ""
    dialogue_prompts: List[str] = field(default_factory=list)
    disclaimer: str = (
        "Этот анализ — одна интерпретация. Система уважает ваше право "
        "на несогласие и признаёт свои ограничения. Непостижимость между "
        "уровнями (Материя→Разум) — не недостаток знания, а условие свободы."
    )
    analysis_id: str = field(default_factory=lambda: f"analysis_{uuid.uuid4().hex[:12]}")
    llm: Dict[str, Any] = field(default_factory=dict)  # сведения о LLM-проверке (если была)
    suppressed: List[Dict[str, Any]] = field(default_factory=list)  # снято отрицанием

    @property
    def has_confusions(self) -> bool:
        return len(self.confusions) > 0

    @property
    def confidence(self) -> float:
        """Общая уверенность — среднее по путаницам, но никогда >= 0.95."""
        if not self.confusions:
            return 0.0
        avg = sum(c.confidence for c in self.confusions) / len(self.confusions)
        return min(0.94, round(avg, 3))

    @property
    def levels_involved(self) -> List[str]:
        """Уровни, затронутые путаницами (по маппингу confusion_type)."""
        mapping = {
            "anthropomorphism": ["matter", "mind"],
            "intentionality": ["mind", "matter"],
            "category_error": ["culture", "matter"],
            "emergence": ["life", "mind"],
        }
        levels = set()
        for c in self.confusions:
            key = c.confusion_type.value
            levels.update(mapping.get(key, []))
        order = ["matter", "life", "mind", "culture"]
        return [lvl for lvl in order if lvl in levels]

    def to_dict(self) -> Dict[str, Any]:
        """Сериализация в JSON-совместимый dict (единый контракт для API/валидатора)."""
        return {
            "analysis_id": self.analysis_id,
            "text": self.original_text,
            "confusions": [
                {
                    "type": c.confusion_type.value,
                    "description": c.description,
                    "confidence": c.confidence,
                    "matched_text": c.detected_pattern,
                    "socratic_prompt": c.socratic_prompt,
                    "reframing_suggestion": c.reframing_suggestion,
                    "power_analysis": c.power_analysis,
                    "vulnerability_type": c.vulnerability_type,
                    "rule_id": c.rule_id,
                }
                for c in self.confusions
            ],
            "confidence": self.confidence,
            "levels_involved": self.levels_involved,
            "dialogue_prompts": self.dialogue_prompts,
            "disclaimer": self.disclaimer,
            "overall_assessment": self.overall_assessment,
            "llm": self.llm,
            "suppressed": self.suppressed,
        }


class OntologyLoader:
    """
    Загрузчик онтологических правил из YAML.
    
    Философский принцип: онтология — не догма, а рабочий инструмент.
    Каждое правило содержит встроенный механизм оспаривания.
    """
    
    def __init__(self, ontology_path: str = "ontology"):
        self.ontology_path = Path(ontology_path)
        self.rules = augment_rules(self._load_all_rules())
        logger.info(f"Загружено онтологических правил: {len(self.rules)}")
    
    def _load_all_rules(self) -> Dict[str, Any]:
        """Загрузка всех YAML-файлов + встроенные правила как база"""
        # Встроенные правила — гарантированно совместимы с детекторами
        rules = self._get_builtin_rules()
        
        if not self.ontology_path.exists():
            return rules
        
        yaml_files = list(self.ontology_path.glob("*.yaml"))
        for file_path in yaml_files:
            try:
                with open(file_path, 'r', encoding='utf-8') as f:
                    content = yaml.safe_load(f)
                    if not isinstance(content, dict):
                        continue
                    # Внешние файлы дополняют/переопределяют встроенные
                    rules[file_path.stem] = content
                    logger.debug(f"Загружено: {file_path.stem}")
            except Exception as e:
                logger.error(f"Ошибка загрузки {file_path}: {e}")
        
        return rules
    
    def _get_builtin_rules(self) -> Dict[str, Any]:
        """Встроенные правила на случай отсутствия YAML-файлов (для быстрого старта)"""
        return {
            "anthropomorphism": {
                "detection_patterns": [
                    {"pattern": r"(?:(?<![а-яёa-z])(?:ии|ий)(?![а-яёa-z])|(?<![а-яёa-z])(?:модель|алгоритм|система|бот|ассистент|нейросет)\w*|(?<![а-яёa-z])(?:claude|chatgpt|gpt-?\d*|gemini|deepseek|llama|copilot|mistral|grok)(?![а-яёa-z]))[^.!?]{0,80}?(?<!необходимо )(?<!нужно )(?<!важно )(?<!следует )(?<!должны )(?<!должен )(?<!приходится )(?<!придётся )(?:понима\w*|дума\w*|чувству\w*|пережива\w*|осозна[ею]т\w*|созна[ею]т\w*|сознающ\w*|сочувств\w*|сопережива\w*)", "id": "anth.builtin.state", "confidence": 0.85},
                    {"pattern": r"(?:мне нравится|я люблю)[^.!?]*?(?:ии|ий|модель)\w*[^.!?]*?(?:понима\w*|ценит\w*)", "confidence": 0.90, "flags": ["vanity"]},
                    {"pattern": r"(?:(?:душ[ауе]\w*|сознани\w*|разум\w*)[^.!?]{0,30}?(?:у|в)\s+(?<![а-яёa-z])(?:ии|ий)(?![а-яёa-z])|(?:душ[ауе]\w*|сознани\w*|разум\w*)[^.!?]{0,30}?(?:модел|алгоритм|систем|бот)\w*|(?<![а-яёa-z])(?:ии|ий)(?![а-яёa-z])[^.!?]{0,30}?(?:имеет|обладает|наделён|наделен)\w*[^.!?]{0,20}?(?:душ|сознани|разум))", "id": "anth.builtin.mind", "confidence": 0.88}
                ],
                "socratic_prompts": [
                    "Почему вам важно одобрение машины? Что происходит с вашей позицией, когда вы ищете признания у алгоритма? (гл.9)",
                    "Алгоритм становится «зеркалом» для вашего тщеславия. Кто держит это зеркало?"
                ],
                "reframing_templates": [
                    "Модель генерирует текст, статистически коррелирующий с примерами {concept}, но не испытывает {concept} как квалиа."
                ],
                "power_analysis": "Вера в «понимающий ИИ» легитимирует передачу решений системе. Кому выгодно? Платформам — для монетизации внимания через мистификацию."
            },
            "category_errors": {
                "forbidden_jumps": [
                    {"from": "culture", "to": "matter", "description": "Этика → биты напрямую"},
                    {"from": "mind", "to": "matter", "description": "Сознание → алгоритмы напрямую"}
                ],
                "detection_patterns": [
                    {"pattern": r"(?:встроен|встроил|встроить|зашит|зашил|закодирован|закодировал)[^.!?]*?(?:этик\w*|мораль\w*|ценност\w*|справедлив\w*|добр\w*)", "confidence": 0.87},
                    {"pattern": r"(?:этичн\w*|моральн\w*)[^.!?]*?(?:ии|ий|алгоритм\w*|модел\w*)", "confidence": 0.82}
                ],
                "socratic_prompts": [
                    "Кто интерпретировал ценность «{value}» и почему именно так? Какие голоса отсутствовали при выборе интерпретации? (гл.13)",
                    "Ваша профессия влияет на восприятие ценностей. Как инженер/дизайнер/менеджер — что ваша роль закрывает от вас?"
                ],
                "reframing_templates": [
                    "Человек интерпретировал ценность «{value}» как метрику {metric}. Это не «встроенная этика», а человеческая интерпретация."
                ],
                "power_analysis": "Вера в «встраиваемость ценностей» легитимирует передачу этической ответственности системе. Кому выгодно? Корпорациям — для избежания реальной ответственности людей."
            },
            "intentionality": {
                "detection_patterns": [
                    {"pattern": r"(?<![а-яёa-z])(?:цель|цели|стремится|стремиться|хочет(?!ся)|хочу|хотят|желает|желают|намерен\w*)[^.!?]{0,70}?(?:(?<![а-яёa-z])(?:ии|ий)(?![а-яёa-z])|(?<![а-яёa-z])(?:модель|алгоритм|система)\w*)", "id": "int.builtin.desire", "confidence": 0.89},
                    # Правило «понимает контекст/смысл» убрано 27.11.2026:
                    # это антропоморфизм, а не путаница намерения.
                ],
                "socratic_prompts": [
                    "Где в алгоритме феноменальный опыт «зачем»? Без квалиа «зачем» — нет намерения, только оптимизация функции потерь. (гл.2)",
                    "Что происходит с вашей свободой, если «намерение» выводится из вычислений?"
                ],
                "reframing_templates": [
                    "Модель оптимизирует функцию потерь, заданную человеком. Это не «цель» в феноменальном смысле, а параметр вычисления."
                ],
                "power_analysis": "Путаница оптимизации и намерения создаёт иллюзию автономии системы. Кому выгодно? Владельцам — для снятия ответственности за действия системы."
            },
            "emergence_confusion": {
                "detection_patterns": [
                    {"pattern": r"(?:достаточн\w*[^.!?]*?сложн\w*|магическ\w*[^.!?]*?порог\w*|внезапно[^.!?]*?появ\w*|скачок)[^.!?]*?(?:сознани\w*|разум\w*|душ\w*)", "confidence": 0.91},
                    {"pattern": r"(?:эмерджентн\w*|возникает из)[^.!?]*?(?:сложност\w*|взаимодейств\w*)", "confidence": 0.86}
                ],
                "socratic_prompts": [
                    "Вера в «магический порог сознания» — форма бегства от диалога с непостижимым Другим. Что вы избегаете, веря в этот порог? (гл.15)",
                    "Кому выгодна вера в «скачок»? Кто получает контроль над тем, что считается «сознанием»?"
                ],
                "reframing_templates": [
                    "Сложность не порождает сознание — между ними онтологическая щель. Система может демонстрировать сложное поведение без квалиа."
                ],
                "power_analysis": "Вера в «магический порог» легитимирует эксперименты без этического надзора. Кому выгодно? Исследователям и инвесторам — для обхода регуляторных ограничений."
            }
        }


class AnthropomorphismDetector:
    """Детектор антропоморфизма как онтологической уязвимости через тщеславие (гл.9)"""
    
    def __init__(self, rules: Dict[str, Any]):
        self.rules = rules.get("anthropomorphism", {})
        self.patterns = self.rules.get("detection_patterns", [])
        self.socratic_prompts = self.rules.get("socratic_prompts", [])
        self.reframing_templates = self.rules.get("reframing_templates", [])
        self.power_analysis = self.rules.get("power_analysis", "")
    
    def detect(self, text: str) -> List[Confusion]:
        confusions = []
        
        for pattern_def in self.patterns:
            pattern = pattern_def["pattern"]
            confidence = pattern_def["confidence"]
            flags = pattern_def.get("flags", [])
            
            matches = re.finditer(pattern, text, re.IGNORECASE | re.UNICODE)
            for match in matches:
                detected_phrase = match.group(0)
                
                # Анализ тщеславия как особой уязвимости
                vulnerability = "тщеславие (поиск одобрения у машины)" if "vanity" in flags else "антропоморфная проекция"
                
                # Выбор сократического вопроса с учётом контекста
                prompt = self.socratic_prompts[0] if "vanity" in flags else self.socratic_prompts[-1]
                
                # Переформулировка: concept в именительном для первого слота и родительном для второго
                if "понима" in detected_phrase.lower():
                    concept_nom = "понимание"
                    concept_gen = "понимания"
                elif any(k in detected_phrase.lower() for k in ("эмоци", "чувств")):
                    concept_nom = "эмоции"
                    concept_gen = "эмоций"
                else:
                    concept_nom = "квалиа"
                    concept_gen = "квалиа"
                
                reframing = (
                    f"Модель генерирует текст, статистически коррелирующий "
                    f"с примерами {concept_gen}, но не испытывает {concept_nom} как квалиа. "
                    f"Между корреляцией и феноменальным опытом — онтологическая щель."
                )
                
                confusions.append(Confusion(
                    confusion_type=ConfusionType.ANTHROPOMORPHISM,
                    description=(
                        f"Приписывание квалиа (феноменального опыта) системе без них: "
                        f"'{detected_phrase}'. Статистическая корреляция ≠ феноменальный опыт — "
                        f"между ними онтологическая щель."
                    ),
                    confidence=confidence,
                    detected_pattern=detected_phrase,
                    socratic_prompt=prompt,
                    reframing_suggestion=reframing,
                    power_analysis=self.power_analysis,
                    vulnerability_type=vulnerability,
                    rule_id=pattern_def.get("id") or "builtin"
                ))
        
        return confusions


class CategoryErrorDetector:
    """Детектор категориальных ошибок как профессиональной деформации (гл.13)"""
    
    def __init__(self, rules: Dict[str, Any]):
        self.rules = rules.get("category_errors", {})
        self.patterns = self.rules.get("detection_patterns", [])
        self.socratic_prompts = self.rules.get("socratic_prompts", [])
        self.reframing_templates = self.rules.get("reframing_templates", [])
        self.power_analysis = self.rules.get("power_analysis", "")
    
    def detect(self, text: str) -> List[Confusion]:
        confusions = []
        
        for pattern_def in self.patterns:
            pattern = pattern_def["pattern"]
            confidence = pattern_def["confidence"]
            
            match = re.search(pattern, text, re.IGNORECASE | re.UNICODE)
            if match:
                # Извлечение ценности из текста для персонализации вопроса
                value_match = re.search(r"(этик|мораль|справедлив|ценность)", text, re.IGNORECASE)
                value = value_match.group(0) if value_match else "ценность"
                
                # Выбор сократического вопроса с анализом профессиональной роли
                prompt = self.socratic_prompts[0].format(value=value)
                
                # Переформулировка
                metric = "паритета ошибок" if "справедлив" in value.lower() else "соответствия примерам"
                reframing = self.reframing_templates[0].format(value=value, metric=metric)
                
                confusions.append(Confusion(
                    confusion_type=ConfusionType.CATEGORY_ERROR,
                    description=(
                        f"Запрещённый прыжок: Культура (ценности) → Материя (биты) без моста "
                        f"через Разум (интерпретацию человека): «{match.group(0)}»"
                    ),
                    confidence=confidence,
                    detected_pattern=match.group(0),
                    socratic_prompt=prompt,
                    reframing_suggestion=reframing,
                    power_analysis=self.power_analysis,
                    vulnerability_type="профессиональная деформация (вера в формализуемость ценностей)",
                    rule_id=pattern_def.get("id") or "builtin"
                ))
        
        return confusions


class IntentionalityDetector:
    """Детектор путаницы оптимизации и намерения (гл.2)"""
    
    def __init__(self, rules: Dict[str, Any]):
        self.rules = rules.get("intentionality", {})
        self.patterns = self.rules.get("detection_patterns", [])
        self.socratic_prompts = self.rules.get("socratic_prompts", [])
        self.reframing_templates = self.rules.get("reframing_templates", [])
        self.power_analysis = self.rules.get("power_analysis", "")
    
    def detect(self, text: str) -> List[Confusion]:
        confusions = []
        
        for pattern_def in self.patterns:
            pattern = pattern_def["pattern"]
            confidence = pattern_def["confidence"]
            
            match = re.search(pattern, text, re.IGNORECASE | re.UNICODE)
            if match:
                # Переформулировка с акцентом на отсутствие квалиа "зачем"
                reframing = self.reframing_templates[0]
                
                confusions.append(Confusion(
                    confusion_type=ConfusionType.INTENTIONALITY_CONFUSION,
                    description="Путаница математической оптимизации (максимизация функции потерь) и феноменального опыта 'зачем' (квалиа намерения)",
                    confidence=confidence,
                    detected_pattern=match.group(0),
                    socratic_prompt=self.socratic_prompts[0],
                    reframing_suggestion=reframing,
                    power_analysis=self.power_analysis,
                    vulnerability_type="редукционизм (сведение свободы к вычислениям)",
                    rule_id=pattern_def.get("id") or "builtin"
                ))
        
        return confusions


class EmergenceConfusionDetector:
    """Детектор веры в «магический порог» как идеологического нарратива (гл.17)"""
    
    def __init__(self, rules: Dict[str, Any]):
        self.rules = rules.get("emergence_confusion", {})
        self.patterns = self.rules.get("detection_patterns", [])
        self.socratic_prompts = self.rules.get("socratic_prompts", [])
        self.reframing_templates = self.rules.get("reframing_templates", [])
        self.power_analysis = self.rules.get("power_analysis", "")
    
    def detect(self, text: str) -> List[Confusion]:
        confusions = []
        
        for pattern_def in self.patterns:
            pattern = pattern_def["pattern"]
            confidence = pattern_def["confidence"]
            
            match = re.search(pattern, text, re.IGNORECASE | re.UNICODE)
            if match:
                reframing = self.reframing_templates[0]
                
                confusions.append(Confusion(
                    confusion_type=ConfusionType.EMERGENCE_CONFUSION,
                    description="Вера в 'магический порог сознания' при достижении определённой сложности — форма бегства от диалога с непостижимым",
                    confidence=confidence,
                    detected_pattern=match.group(0),
                    socratic_prompt=self.socratic_prompts[0],
                    reframing_suggestion=reframing,
                    power_analysis=self.power_analysis,
                    vulnerability_type="идеологическая путаница (вера в спасение через сложность)",
                    rule_id=pattern_def.get("id") or "builtin"
                ))
        
        return confusions


class OntologyAnalyzer:
    """
    Основной класс анализатора.
    
    Философский принцип: система не спасает — создаёт пространство для осознания
    собственной уязвимости. Каждый анализ завершается вопросом, возвращающим
    ответственность человеку.
    """
    
    def __init__(self, ontology_path: str = "ontology", llm_reviewer=None, enable_llm=None):
        self.loader = OntologyLoader(ontology_path)
        if llm_reviewer is not None:
            self.llm_reviewer = llm_reviewer
        elif enable_llm is False:
            self.llm_reviewer = None
        else:
            # Включается только если заданы ONTOLOGY_LLM_URL и ключ
            self.llm_reviewer = reviewer_from_env()
        self.rules = self.loader.rules
        
        # Инициализация детекторов
        self.detectors = {
            ConfusionType.ANTHROPOMORPHISM: AnthropomorphismDetector(self.rules),
            ConfusionType.CATEGORY_ERROR: CategoryErrorDetector(self.rules),
            ConfusionType.INTENTIONALITY_CONFUSION: IntentionalityDetector(self.rules),
            ConfusionType.EMERGENCE_CONFUSION: EmergenceConfusionDetector(self.rules)
        }
        
        # Английские правила: тот же набор типов, свои паттерны.
        self.en_rules = build_en_rules(self.rules)
        self.en_detectors = {
            ConfusionType.ANTHROPOMORPHISM: AnthropomorphismDetector(self.en_rules),
            ConfusionType.CATEGORY_ERROR: CategoryErrorDetector(self.en_rules),
            ConfusionType.INTENTIONALITY_CONFUSION: IntentionalityDetector(self.en_rules),
            ConfusionType.EMERGENCE_CONFUSION: EmergenceConfusionDetector(self.en_rules),
        }

        logger.info("OntologyAnalyzer инициализирован")
    
    def analyze_text(self, text: str) -> AnalysisResult:
        """
        Анализ текста на онтологические путаницы.
        
        Возвращает не «ошибки», а карту онтологических уязвимостей —
        точек, где путаница создаёт условия для цифрового феодализма.
        """
        if not text or not text.strip():
            return AnalysisResult(original_text=text, overall_assessment="Пустой текст")
        
        # Сбор всех путаниц от всех детекторов
        all_confusions = []
        for detector in list(self.detectors.values()) + list(self.en_detectors.values()):
            confusions = detector.detect(text)
            all_confusions.extend(confusions)

        # Одно и то же место могло поймать несколько правил (базовое + синоним).
        # Оставляем по одному срабатыванию на тип и перекрывающийся фрагмент.
        all_confusions = self._dedupe_confusions(all_confusions)
        
        # Лингвистический страж: «ИИ не понимает» — не путаница, а отрицание
        # самой путаницы. Оговорка («якобы», «как будто») путаницу оставляет,
        # но снижает уверенность. Снятое не исчезает: оно попадает в suppressed.
        guarded: List[Confusion] = []
        suppressed: List[Dict[str, Any]] = []
        for confusion in all_confusions:
            verdict = guard_check(text, confusion.detected_pattern)
            if verdict.human_subject:
                suppressed.append({
                    "type": confusion.confusion_type.value,
                    "matched_text": confusion.detected_pattern,
                    "rule_id": confusion.rule_id,
                    "reason": f"субъект — человек: «{verdict.marker}»",
                })
                continue
            if verdict.metalinguistic:
                suppressed.append({
                    "type": confusion.confusion_type.value,
                    "matched_text": confusion.detected_pattern,
                    "rule_id": confusion.rule_id,
                    "reason": f"упоминание формулировки: «{verdict.marker}»",
                })
                continue
            if verdict.negated:
                suppressed.append({
                    "type": confusion.confusion_type.value,
                    "matched_text": confusion.detected_pattern,
                    "rule_id": confusion.rule_id,
                    "reason": f"отрицание: «{verdict.marker}»",
                })
                continue
            if verdict.hedged:
                confusion.confidence = round(confusion.confidence * 0.8, 3)
                confusion.rule_id = confusion.rule_id + ".hedged"
                confusion.description = (
                    f"Осторожная формулировка («{verdict.marker}»): " + confusion.description
                )
            elif verdict.attributed:
                # Путаница в чужой речи: она остаётся в дискурсе, но это
                # формулировка источника, а не автора текста.
                confusion.confidence = round(confusion.confidence * 0.9, 3)
                confusion.rule_id = confusion.rule_id + ".attributed"
                confusion.description = (
                    f"Чужая формулировка (атрибуция: «{verdict.marker}»): "
                    + confusion.description
                )
            elif verdict.quoted:
                confusion.confidence = round(confusion.confidence * 0.95, 3)
                confusion.rule_id = confusion.rule_id + ".quoted"
                confusion.description = "В кавычках: " + confusion.description
            guarded.append(confusion)
        all_confusions = guarded

        # Спорный случай: правила ничего не нашли или нашли неуверенно.
        # Только тогда спрашиваем LLM — и всегда помечаем её вклад.
        llm_meta: Dict[str, Any] = {}
        if self.llm_reviewer is not None and self._needs_llm_review(all_confusions, text):
            candidates = self.llm_reviewer.review(text)
            if candidates is not None:
                added = self._confusions_from_llm(candidates)
                all_confusions.extend(added)
                all_confusions = self._dedupe_confusions(all_confusions)
                llm_meta = {
                    "used": True,
                    "model": getattr(self.llm_reviewer, "model", ""),
                    "candidates": len(candidates),
                    "accepted": len(added),
                }

        # Формирование диалоговых вопросов
        dialogue_prompts = self._generate_dialogue_prompts(all_confusions, text)
        
        # Общая оценка
        overall = self._generate_overall_assessment(all_confusions)
        
        return AnalysisResult(
            original_text=text,
            confusions=all_confusions,
            overall_assessment=overall,
            dialogue_prompts=dialogue_prompts,
            llm=llm_meta,
            suppressed=suppressed,
        )
    
    @staticmethod
    def _dedupe_confusions(confusions: List[Confusion]) -> List[Confusion]:
        """Убирает дубли: один тип + перекрывающийся фрагмент.

        Два срабатывания одного типа считаются дублем, если фрагменты вложены
        друг в друга или делят не меньше половины значимых слов (сравнение
        по основам, без окончаний). Остаётся более уверенное срабатывание.
        """
        import re as _re

        def stems(fragment: str) -> set:
            words = _re.findall(r"[а-яёa-z]{4,}", fragment.lower())
            return {w[:5] for w in words}

        kept: List[Confusion] = []
        for candidate in sorted(confusions, key=lambda c: -len(c.detected_pattern)):
            fragment = candidate.detected_pattern.lower()
            candidate_stems = stems(fragment)
            duplicate = False
            for existing in kept:
                if existing.confusion_type != candidate.confusion_type:
                    continue
                other = existing.detected_pattern.lower()
                overlap = False
                if fragment in other or other in fragment:
                    overlap = True
                elif candidate_stems:
                    existing_stems = stems(other)
                    common = candidate_stems & existing_stems
                    if existing_stems and common:
                        if len(common) / min(len(candidate_stems), len(existing_stems)) >= 0.5:
                            overlap = True
                if overlap:
                    duplicate = True
                    if candidate.confidence > existing.confidence:
                        existing.confidence = candidate.confidence
                        existing.rule_id = candidate.rule_id
                    break
            if not duplicate:
                kept.append(candidate)
        return kept

    @staticmethod
    def _needs_llm_review(confusions: List[Confusion], text: str) -> bool:
        """LLM зовём только для спорного: пусто или всё неуверенно."""
        if len(text.strip()) < 15:
            return False
        if not confusions:
            # Без маркеров психики/ценностей спорного случая нет: это либо
            # техническое описание, либо слой власти — LLM не нужна.
            return bool(_LLM_MARKERS.search(text))
        return max(c.confidence for c in confusions) < 0.7

    def _confusions_from_llm(self, candidates: List[Dict[str, Any]]) -> List[Confusion]:
        """Превращает ответ LLM в путаницы с явной пометкой источника."""
        by_value = {item.value: item for item in ConfusionType}
        model = getattr(self.llm_reviewer, "model", "llm")
        result: List[Confusion] = []

        for item in candidates:
            confusion_type = by_value.get(item.get("type"))
            if confusion_type is None:
                continue
            rules = self.rules.get(item["type"], {})
            prompts = rules.get("socratic_prompts") or [""]
            reframings = rules.get("reframing_templates") or [""]
            reason = item.get("reason") or "модель сочла формулировку двусмысленной"
            result.append(
                Confusion(
                    confusion_type=confusion_type,
                    description=(
                        "Кандидат от LLM (проверьте сами): " + reason
                    ),
                    confidence=min(0.75, float(item.get("confidence", 0.6))),
                    detected_pattern=item.get("quote", ""),
                    socratic_prompt=prompts[0],
                    reframing_suggestion=reframings[0],
                    power_analysis=rules.get("power_analysis", ""),
                    vulnerability_type="гипотеза LLM (не правило)",
                    rule_id=f"llm.{model}",
                )
            )
        return result

    def _generate_dialogue_prompts(self, confusions: List[Confusion], text: str) -> List[str]:
        """Генерация вопросов для возврата к диалогу с Другим (гл.15)"""
        prompts = []
        
        # Базовые вопросы независимо от путаниц
        prompts.append(
            "Под 'пониманием' вы имеете в виду: "
            "(а) статистическую корреляцию в данных, "
            "(б) функциональную эквивалентность поведения, "
            "(в) феноменальный опыт 'ага!'?"
        )
        
        # Вопросы из обнаруженных путаниц
        for confusion in confusions[:3]:  # Не более 3 вопросов для избежания перегрузки
            prompts.append(confusion.socratic_prompt)
        
        # Фильтр «кожи в игре» (гл. из книги)
        prompts.append(
            "Какую личную цену вы заплатили за эту позицию? "
            "Что вы рискуете потерять, если окажетесь неправы?"
        )
        
        return prompts
    
    def _generate_overall_assessment(self, confusions: List[Confusion]) -> str:
        """Формирование общей оценки с онтологической скромностью"""
        if not confusions:
            return (
                "Не обнаружено явных онтологических путаниц. "
                "Это не означает их отсутствия — возможно, они скрыты в предпосылках. "
                "Непостижимость между уровнями остаётся условием свободы."
            )
        
        count = len(confusions)
        types = set(c.confusion_type.value for c in confusions)
        
        assessment = (
            f"Обнаружено {count} онтологических уязвимости(ей): {', '.join(types)}. "
            "Это не 'ошибки' — это точки, где путаница создаёт условия для передачи "
            "суверенитета системе. Анализ предлагает вопросы для осознания уязвимости, "
            "а не 'исправление' текста."
        )
        
        return assessment
    
    def get_ontology_status(self) -> Dict[str, Any]:
        """Статус загруженной онтологии для диагностики"""
        return {
            "rules_loaded": len(self.rules),
            "detectors_active": len(self.detectors),
            "ontology_path": str(self.loader.ontology_path),
            "has_builtin_fallback": bool(self.loader._get_builtin_rules())
        }


# ============================================================================
# Демонстрационный режим (для быстрого тестирования без внешних зависимостей)
# ============================================================================

def demo():
    """Демонстрация работы анализатора в консоли"""
    print("=" * 70)
    print("ОНТОЛОГИЧЕСКИЙ АНАЛИЗАТОР ДИСКУССИЙ ОБ ИИ")
    print("Воплощение философии «Непостижимость как дар» в код")
    print("=" * 70)
    print()
    
    analyzer = OntologyAnalyzer()
    
    # Тестовые примеры
    test_cases = [
        "ИИ понимает мои эмоции и хочет мне помочь",
        "Мы встроили этику в алгоритм через функцию потерь",
        "При достаточной сложности у ИИ внезапно появится сознание",
        "Алгоритм принял этичное решение, проанализировав все варианты"
    ]
    
    for i, text in enumerate(test_cases, 1):
        print(f"\nПример {i}: «{text}»")
        print("-" * 70)
        
        result = analyzer.analyze_text(text)
        
        if result.confusions:
            print(f"\n⚠️  Обнаружено уязвимостей: {len(result.confusions)}\n")
            
            for j, confusion in enumerate(result.confusions, 1):
                print(f"{j}. [{confusion.confusion_type.value.upper()}] (уверенность: {confusion.confidence:.0%})")
                print(f"   Путаница: {confusion.description}")
                print(f"   Фраза: «{confusion.detected_pattern}»")
                print(f"   Вопрос для рефлексии: {confusion.socratic_prompt}")
                print(f"   Переформулировка: {confusion.reframing_suggestion}")
                print(f"   Анализ власти: {confusion.power_analysis}")
                print(f"   Уязвимость: {confusion.vulnerability_type}")
                print()
        else:
            print("   ✓ Онтологических уязвимостей не обнаружено\n")
        
        print("Вопросы для диалога:")
        for prompt in result.dialogue_prompts[:3]:  # Первые 3 вопроса
            print(f"   • {prompt}")
        
        print()
        print(f"Оценка: {result.overall_assessment}")
        print()
        print(f"Дисклеймер: {result.disclaimer}")
        print()
    
    print("=" * 70)
    print("Анализ завершён. Система не претендует на истину —")
    print("она создаёт пространство для осознания собственной уязвимости.")
    print("=" * 70)


if __name__ == "__main__":
    demo()