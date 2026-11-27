"""Английские правила для четырёх типов путаниц.

Зачем: корпус цитат наполовину англоязычный (MIT Technology Review,
The Guardian, IEEE Spectrum). Без этих правил анализатор молчит на английском,
и «полнота» измеряется только по русским текстам.

Правила намеренно зеркалят русские: тот же принцип — найти субъекта (AI/model),
глагол психики/намерения и оценить конструкцию. Уверенность ниже, чем у
русских правил: английские формулировки проверены на меньшем корпусе.
"""

from typing import Any, Dict

EN_AI = (
    r"(?<![a-z0-9.])(?:ai|a\.i\.|artificial intelligence|model|models|chatbot|chatbots|"
    r"bot|bots|assistant|assistants|algorithm|algorithms|system|systems|llm|llms|"
    r"gpt-?\d*|chatgpt|claude|gemini|deepseek|copilot|agent|agents|machine|machines|computer|computers)(?![a-z])"
)

EN_MENTAL = (
    r"(?<![a-z])(?:understand\w*|feels?(?!\s+(?:like|as\s+if))|felt|feeling|fears?\s+(?:that|being|to)|"
    r"(?:is|are)\s+(?:afraid|scared)|wants?|desires?|wishes?|suffers?|intends?|thinks?)(?![a-z])"
)

EN_DESIRE = (
    r"(?<![a-z])(?:wants?|desires?|wishes?|intends?|plans?|decides?|"
    r"chooses?|prefers?)(?![a-z])"
)

EN_EMBED = (
    r"(?<![a-z])(?:embed|embeds|embedded|embedding|build|builds|built|bake|baked|"
    r"wire|wired|encode|encoded|implement|implemented|put|puts)(?![a-z])"
)

EN_VALUE = r"(?<![a-z])(?:ethics?|morals?|values?|fairness|justice|rights?|dignity)(?![a-z])"

EN_CONSCIOUS = r"(?<![a-z])(?:conscious\w*|sentient|self-aware|a mind|minds|qualia|souls?)(?![a-z])"


def _patterns(rule_type: str, body: str, confidence: float) -> Dict[str, Any]:
    return {"id": f"en.{rule_type}", "pattern": body, "confidence": confidence}


def build_en_rules(base_rules: Dict[str, Any]) -> Dict[str, Any]:
    """Собирает английские правила, переиспользуя сократические вопросы из русских."""
    sections: Dict[str, Any] = {}
    mapping = {
        "anthropomorphism": "anthropomorphism",
        "category_errors": "category_errors",
        "intentionality": "intentionality",
        "emergence_confusion": "emergence_confusion",
    }

    for section_name, base_name in mapping.items():
        base = base_rules.get(base_name, {})
        section = {
            "socratic_prompts": base.get("socratic_prompts", []),
            "reframing_templates": base.get("reframing_templates", []),
            "power_analysis": base.get("power_analysis", ""),
            "detection_patterns": [],
        }
        sections[section_name] = section

    sections["anthropomorphism"]["detection_patterns"] = [
        _patterns("anth.mind", EN_AI + r"[^.!?]{0,35}?" + EN_MENTAL, 0.82),
    ]

    sections["intentionality"]["detection_patterns"] = [
        _patterns("int.desire", EN_AI + r"[^.!?]{0,25}?" + EN_DESIRE, 0.82),
        _patterns(
            "int.deception",
            EN_AI
            + r"[^.!?]{0,50}?(?<![a-z])(?:lies?|lied|deceives?|deceived|manipulates?|"
            r"hides?|hidden|pretends?)(?![a-z])",
            0.84,
        ),
    ]

    sections["category_errors"]["detection_patterns"] = [
        _patterns("cat.embed", EN_EMBED + r"[^.!?]{0,50}?" + EN_VALUE, 0.84),
        _patterns("cat.code", EN_VALUE + r"[^.!?]{0,45}?(?:in|into|to)\s+(?:the\s+)?(?:code|weights?|model|prompt|loss)", 0.85),
    ]

    sections["emergence_confusion"]["detection_patterns"] = [
        _patterns(
            "emg.scale",
            r"(?<![a-z])(?:complexity|scale|parameters|billions|trillions|more data|"
            r"enough data)(?![a-z])[^.!?]{0,60}?" + EN_CONSCIOUS,
            0.82,
        ),
        _patterns(
            "emg.sentient",
            r"(?<![a-z])(?:sentient|self-aware)(?![a-z])[^.!?]{0,20}?" + EN_AI,
            0.8,
        ),
        _patterns(
            "emg.could_be",
            EN_AI + r"[^.!?]{0,40}?(?:could|might|may|will)\s+(?:be\s+)?"
            + EN_CONSCIOUS,
            0.8,
        ),
        _patterns(
            "emg.emerge",
            r"(?<![a-z])(?:will|would|could|might)\s+(?:inevitably\s+)?"
            r"(?:emerge|arise|develop|wake up)(?![a-z])[^.!?]{0,40}?" + EN_CONSCIOUS,
            0.8,
        ),
    ]

    return sections
