"""Streamlit-интерфейс «Прагматичного зануды».

Запуск из корня проекта:
    streamlit run streamlit_app.py
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
for _path in (str(ROOT), str(ROOT / "tools")):
    if _path not in sys.path:
        sys.path.insert(0, _path)

import streamlit as st  # noqa: E402

from analyzer import OntologyAnalyzer  # noqa: E402
from power_relations_analyzer import PowerRelationsAnalyzer  # noqa: E402

LEVEL_LABELS = {"matter": "Материя", "life": "Жизнь", "mind": "Разум", "culture": "Культура"}
EXAMPLE = "ИИ понимает мои эмоции и хочет мне помочь"


@st.cache_resource
def load_analyzers():
    analyzer = OntologyAnalyzer(str(ROOT / "ontology"))
    try:
        power = PowerRelationsAnalyzer()
    except Exception:
        power = None
    return analyzer, power


def render_confusion(confusion: dict) -> None:
    title = f"{confusion.get('type', 'путаница')} — уверенность {confusion.get('confidence', 0):.2f}"
    with st.expander(title, expanded=True):
        if confusion.get("matched_text"):
            st.markdown(f"**Фрагмент:** «{confusion['matched_text']}»")
        if confusion.get("description"):
            st.markdown(confusion["description"])
        if confusion.get("vulnerability_type"):
            st.markdown(f"**Уязвимость:** {confusion['vulnerability_type']}")
        if confusion.get("power_analysis"):
            st.info(confusion["power_analysis"])
        if confusion.get("socratic_prompt"):
            st.markdown(f"**Вопрос:** {confusion['socratic_prompt']}")
        if confusion.get("reframing_suggestion"):
            st.success(f"**Переформулировка:** {confusion['reframing_suggestion']}")


def main() -> None:
    st.set_page_config(page_title="Прагматичный зануда", page_icon="🧠", layout="centered")

    st.title("🧠 Прагматичный зануда")
    st.caption(
        "Онтологический анализатор дискуссий об ИИ. Это одна интерпретация, а не истина: "
        "уверенность всегда ниже 0,95, и вы можете не согласиться."
    )

    analyzer, power_analyzer = load_analyzers()

    text = st.text_area(
        "Текст для разбора",
        value=EXAMPLE,
        height=180,
        help="Вставьте фрагмент дискуссии об ИИ: утверждение, пост, абзац из статьи.",
    )

    col1, col2 = st.columns([1, 3])
    with col1:
        run = st.button("Разобрать", type="primary", use_container_width=True)
    with col2:
        st.caption("Примеры: «ИИ понимает мои эмоции», «мы встроили этику в алгоритм».")

    if not run:
        return

    if not text.strip():
        st.warning("Нужен текст: пустую строку анализировать нечего.")
        return

    with st.spinner("Разбираю формулировки…"):
        analysis = analyzer.analyze_text(text)
        data = analysis.to_dict()
        power = None
        if power_analyzer is not None:
            try:
                power = power_analyzer.analyze_power_relations(text)
            except Exception:
                power = None

    confusions = data.get("confusions") or []

    st.metric("Уверенность анализа", f"{data.get('confidence', 0):.2f}")
    levels = [LEVEL_LABELS.get(level, level) for level in data.get("levels_involved") or []]
    if levels:
        st.markdown("**Задействованные уровни:** " + " → ".join(levels))

    if confusions:
        st.subheader(f"Найдено путаниц: {len(confusions)}")
        for confusion in confusions:
            render_confusion(confusion)
    else:
        st.success("Онтологических путаниц в явном виде не найдено. Это тоже не приговор тексту.")

    prompts = data.get("dialogue_prompts") or []
    if prompts:
        st.subheader("Вопросы для диалога")
        for prompt in prompts[:5]:
            st.markdown(f"- {prompt}")

    if power is not None:
        st.subheader("Властные отношения")
        st.markdown(f"**Основное отношение:** `{power.primary_relation.value}`")
        if getattr(power, "feudalism_indicators", None):
            st.markdown("**Признаки цифрового феодализма:** " + ", ".join(power.feudalism_indicators))
        if getattr(power, "socratic_questions", None):
            for question in power.socratic_questions[:3]:
                st.markdown(f"- {question}")

    try:
        import sys as _sys
        _sys.path.insert(0, str(Path(__file__).parent / "tools"))
        from markdown_export import render_markdown

        export_data = {
            "original_text": text,
            "ontology_analysis": data,
            "disclaimer": data.get("disclaimer", ""),
        }
        if power is not None:
            export_data["power_analysis"] = {
                "primary_relation": power.primary_relation.value,
                "mechanisms": getattr(power, "mechanisms", []),
                "explanation": getattr(power, "explanation", ""),
            }
        markdown = render_markdown(export_data, title="Онтологический разбор")
        st.download_button(
            "Скачать разбор в Markdown",
            markdown,
            file_name="ontology-analysis.md",
            mime="text/markdown",
            use_container_width=True,
        )
    except Exception:
        pass

    st.divider()
    st.caption(data.get("disclaimer", ""))
    st.caption(
        "Не согласны? Это нормально: анализ — повод для разговора, а не приговор формулировке."
    )


if __name__ == "__main__":
    main()
