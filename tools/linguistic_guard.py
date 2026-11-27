"""Лингвистический страж: отрицания, оговорки, сравнения.

Зачем: правила ищут путаницу в утверждении, но не различают
«ИИ понимает» и «ИИ не понимает», «модель якобы понимает».
Без этого слоя отрицание даёт ложное срабатывание.

Идея взята из квалификаторов root-cause-analyzer/nlp/qualifiers.py
(слой модификаторов перед классификацией), но правила свои:
их набор заточен под ИТ-инциденты (время, сервис, критичность).

Поведение:
- отрицание -> путаница снимается (но попадает в `suppressed`, чтобы не
  было тихого удаления: видно, что именно и почему снято);
- оговорка/сравнение («якобы», «как будто») -> уверенность понижается,
  в описании появляется пометка;
- «не просто», «не только» — не отрицание: утверждение сохраняется.

Слой ничего не решает окончательно: он либо снимает явное отрицание,
либо помечает неуверенную формулировку.
"""
from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Optional

# Отрицание. Границы слов обязательны: «неё», «нетто», «никакой» не должны
# срабатывать там, где их нет.
NEGATION_PATTERNS = [
    r"(?<![а-яёa-z])(?:не|ни)(?![а-яёa-z])",
    r"(?<![а-яёa-z])нет(?![а-яёa-z])",
    r"(?<![а-яёa-z])нельзя(?![а-яёa-z])",
    r"вряд\s+ли",
    r"отнюдь\s+не",
    r"вовсе\s+не",
    r"никак\s+не",
    r"не\s+то\s+чтобы",
    r"нет\s+оснований",
    r"не\s+факт",
    r"не\s+значит",
    r"не\s+следует",
    r"(?<![a-z])(?:not|never|cannot|can't|isn't|aren't|doesn't|don't|didn't|won't|hardly)(?![a-z])",
    r"no\s+longer",
]

# Эти конструкции содержат «не», но утверждение не отменяют.
SOFTENERS = [
    r"не\s+просто",
    r"не\s+только",
    r"не\s+столько",
    r"не\s+менее",
    r"не\s+более",
    r"not\s+only",
    r"not\s+just",
]

# Оговорка, сравнение, чужая речь: путаница остаётся, но уверенность ниже.
HEDGES = [
    r"якобы",
    r"как\s+будто",
    r"словно",
    r"будто",
    r"похоже,?\s+что",
    r"если\s+бы",
    r"предположим",
    r"можно\s+подумать",
    r"говорят,?\s+что",
    r"якобы",
    r"allegedly",
    r"supposedly",
    r"as\s+if",
    r"seems?",
    r"apparently",
    r"maybe",
    r"perhaps",
]

ATTRIBUTION_PATTERNS = [
    r"по\s+словам",
    r"как\s+(?:сообщает|пишет|заявил|отмечает|утверждает|передаёт|передает)",
    r"по\s+мнению",
    r"согласно\s+\w+",
    r"в\s+статье\s+(?:утверждается|говорится|пишут|отмечается)",
    r"в\s+отчёте\s+(?:говорится|утверждается)",
    r"автор\s+(?:пишет|утверждает|считает|отмечает)",
    r"исследовател\w*\s+(?:утверждают|пишут|отмечают)",
    r"сообщается,?\s+что",
    r"цитиру\w*",
    r"\bпишет\b",
    r"\bзаявил\w*\b",
    r"\bутвержда\w*",
    r"according\s+to",
    r"\bsays?\b",
    r"\bsaid\b",
    r"\bargues?\b",
    r"\bwrites?\b",
    r"\btold\b",
    r"\bclaims?\b",
]

_ATTRIBUTION_RE = re.compile("|".join(ATTRIBUTION_PATTERNS), re.IGNORECASE)
_METALINGUISTIC_RE = re.compile(
    r"(?:фраз[аыу]|слов[оа]|словосочетани\w*|выражени\w*|термин\w*|формулировк\w*|"
    r"что\s+значит|что\s+означает|означает\s+ли|phrase|word|term|means)",
    re.IGNORECASE,
)
_OUTPUT_RE = re.compile(
    r"(?:написать|написал|напечатать|сгенерировать|выдать|ответить|ответил|write|writes|wrote|say|says|output|generate)\w*",
    re.IGNORECASE,
)
_QUOTE_CHARS = {"«", "\u201c", '"'}
_HUMAN_SUBJECT_RE = re.compile(
    r"(?<![a-z])(?:they|we|users?|people|companies|developers|researchers|humans?|"
    r"you|i)\s+(?:to\s+)?(?:want|wants|need|needs|decide|decides|choose|chooses|"
    r"understand|understands|feel|feels|believe|believes|plan|plans|planned)(?![a-z])",
    re.IGNORECASE,
)
_METALINGUISTIC_RE = re.compile(
    r"(?:фраз[аыу]|слов[оа]|словосочетани\w*|выражени\w*|термин\w*|формулировк\w*)",
    re.IGNORECASE,
)
_NEGATION_RE = re.compile("|".join(NEGATION_PATTERNS), re.IGNORECASE)
_SOFTENER_RE = re.compile("|".join(SOFTENERS), re.IGNORECASE)
_HEDGE_RE = re.compile("|".join(HEDGES), re.IGNORECASE)
_TOKEN_RE = re.compile(r"[а-яёa-z]+", re.IGNORECASE)
_QUOTE_RE = re.compile(r"[«»\"“”]")

SENTENCE_BOUNDS = ".!?;\n"


@dataclass
class GuardVerdict:
    """Что страж увидел вокруг найденного фрагмента."""

    negated: bool = False
    hedged: bool = False
    attributed: bool = False
    quoted: bool = False
    metalinguistic: bool = False
    human_subject: bool = False
    marker: str = ""

    def to_dict(self) -> dict:
        return {
            "negated": self.negated,
            "hedged": self.hedged,
            "attributed": self.attributed,
            "quoted": self.quoted,
            "metalinguistic": self.metalinguistic,
            "human_subject": self.human_subject,
            "marker": self.marker,
        }


def _sentence_bounds(text: str, position: int) -> tuple[int, int]:
    start = position
    while start > 0 and text[start - 1] not in SENTENCE_BOUNDS:
        start -= 1
    end = position
    while end < len(text) and text[end] not in SENTENCE_BOUNDS:
        end += 1
    return start, end


def _fragment_offset(text: str, fragment: str) -> int:
    """Ищет фрагмент в тексте; при неудаче — его первое слово."""
    position = text.lower().find(fragment.lower())
    if position != -1:
        return position
    first_word = _TOKEN_RE.search(fragment)
    if first_word:
        return text.lower().find(first_word.group(0).lower())
    return -1


def check(text: str, fragment: str, window_tokens: int = 6) -> GuardVerdict:
    """Проверяет, не снят ли фрагмент отрицанием и не оговорён ли он."""
    if not text or not fragment:
        return GuardVerdict()

    position = _fragment_offset(text, fragment)
    if position < 0:
        return GuardVerdict()

    start, end = _sentence_bounds(text, position)
    sentence = text[start:end]
    local = position - start

    # Окно: несколько слов до начала фрагмента и пара слов внутри него
    # («ИИ не понимает» — отрицание внутри совпадения).
    tokens = list(_TOKEN_RE.finditer(sentence))
    fragment_end = local + len(fragment)
    first_index = 0
    for index, token in enumerate(tokens):
        if token.start() >= local:
            first_index = index
            break
    # Окно: несколько слов до фрагмента и все слова внутри него —
    # «ИИ не понимает» отрицание находится внутри совпадения.
    last_index = first_index
    for index, token in enumerate(tokens):
        if token.start() < fragment_end:
            last_index = index
    window_start = max(0, first_index - window_tokens)
    window_end = min(len(tokens), last_index + 1)
    window = " ".join(t.group(0) for t in tokens[window_start:window_end])

    prefix = sentence[:local]
    context = window + " " + prefix[-40:]

    # Уступительные конструкции отменяют отрицание: «не просто понимает, а осознаёт».
    if _SOFTENER_RE.search(context):
        return GuardVerdict(hedged=bool(_HEDGE_RE.search(context)),
                            marker=(_HEDGE_RE.search(context).group(0) if _HEDGE_RE.search(context) else ""))

    negation = _NEGATION_RE.search(context)
    if negation:
        return GuardVerdict(negated=True, marker=negation.group(0))

    hedge = _HEDGE_RE.search(prefix[-60:] or context)
    if hedge:
        return GuardVerdict(hedged=True, marker=hedge.group(0))

    # Цитата: фрагмент внутри «…» или "…"
    quoted = bool(_QUOTE_RE.search(sentence[max(0, local - 2): local])) or (
        sentence[max(0, local - 1): local] in {"«", "\u201c", '"'}
    )

    # Атрибуция: до фрагмента («по словам X, ИИ понимает») или после
    # («…, пишет автор»).
    suffix = sentence[local + len(fragment): local + len(fragment) + 40]
    attribution = _ATTRIBUTION_RE.search(prefix[-80:]) or _ATTRIBUTION_RE.search(suffix)

    # Метаязык: «фраза „нейросеть понимает“» — текст говорит о формулировке,
    # а не приписывает психику.
    # Субъект — человек, а не ИИ: «models they want», «humans to understand».
    if _HUMAN_SUBJECT_RE.search(fragment):
        match = _HUMAN_SUBJECT_RE.search(fragment)
        return GuardVerdict(human_subject=True, marker=match.group(0).strip())

    # Метаязык: текст говорит о формулировке, а не приписывает психику.
    # «Фраза „нейросеть понимает“», «что значит „понимают“», «может написать
    # „понимаю“» — это упоминание, а не утверждение.
    mention_window = prefix[-80:] + " " + fragment[:50]
    quote_inside = any(char in fragment for char in _QUOTE_CHARS)
    meta_match = _METALINGUISTIC_RE.search(mention_window)
    output_match = _OUTPUT_RE.search(prefix[-50:] + " " + fragment[:60])
    if (meta_match and (quoted or quote_inside)) or (output_match and quote_inside):
        marker = meta_match.group(0).strip() if meta_match else output_match.group(0).strip()
        return GuardVerdict(metalinguistic=True, quoted=True, marker=marker)

    if attribution:
        return GuardVerdict(
            attributed=True,
            quoted=quoted,
            marker=attribution.group(0).strip(),
        )
    if quoted:
        return GuardVerdict(quoted=True, marker="кавычки")

    return GuardVerdict()
