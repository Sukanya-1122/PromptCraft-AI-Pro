import streamlit as st

from utils.gemini_client import (
    improve_prompt,
    generate_content,
    evaluate_prompt_response,
)
from database.db import (
    initialize_database,
    save_prompt,
    get_all_prompts,
    search_prompts,
    delete_prompt,
    update_prompt,
    get_prompt_versions,
    restore_prompt_version,
)

st.set_page_config(
    page_title="PromptCraft AI Pro",
    page_icon="P",
    layout="wide",
)

initialize_database()

st.markdown("""
<style>
[data-testid="stSidebar"] {background: #111827;}
[data-testid="stSidebar"] * {color: #f9fafb;}
[data-testid="stMetric"] {background: #f8fafc; border: 1px solid #e2e8f0; border-radius: 12px; padding: 14px;}
.block-container {padding-top: 2rem; max-width: 1250px;}
h1, h2, h3 {letter-spacing: -0.02em;}
.hero {padding: 1.25rem 1.5rem; border-radius: 16px; background: linear-gradient(135deg,#eef2ff,#ecfeff); border: 1px solid #c7d2fe;}
.feature-card {height: 100%; padding: 1rem; border: 1px solid #e2e8f0; border-radius: 12px; background: white;}
</style>
""", unsafe_allow_html=True)

defaults = {
    "playground_response": "",
    "comparison_a": "",
    "comparison_b": "",
    "evaluation": "",
    "improved_prompt": "",
}
for key, value in defaults.items():
    st.session_state.setdefault(key, value)

st.sidebar.title("PromptCraft AI Pro")
st.sidebar.caption("Prompt engineering workspace")
page = st.sidebar.radio(
    "Workspace",
    [
        "Dashboard",
        "Prompt Builder",
        "AI Prompt Improver",
        "Prompt Playground",
        "Response Comparison",
        "Prompt Evaluator",
        "Prompt Library",
        "Version History",
    ],
)

st.sidebar.divider()
st.sidebar.caption("Gemini API + SQLite")


def prompt_preview(title, text):
    st.subheader(title)
    st.code(text or "No prompt generated yet.", language="text")


def api_error(error):
    message = str(error)
    if "API key" in message:
        st.error("Gemini API key is missing. Copy `.env.example` to `.env` and add your key.")
    else:
        st.error(f"Gemini request failed: {message}")


if page == "Dashboard":
    st.markdown(
        '<div class="hero"><h1>PromptCraft AI Pro</h1>'
        '<p>Create, test, compare, evaluate, and improve prompts with Gemini.</p></div>',
        unsafe_allow_html=True,
    )
    st.write("")

    prompts = get_all_prompts()
    col1, col2, col3 = st.columns(3)
    col1.metric("Saved Prompts", len(prompts))
    col2.metric("Prompt Modules", 7)
    col3.metric("Storage", "SQLite")

    st.subheader("Workspace")
    c1, c2, c3 = st.columns(3)
    with c1:
        st.markdown('<div class="feature-card"><h3>Prompt Builder</h3>'
                    '<p>Create prompts manually, with a guided form, templates, or Gemini.</p></div>',
                    unsafe_allow_html=True)
    with c2:
        st.markdown('<div class="feature-card"><h3>Model Playground</h3>'
                    '<p>Test temperature, top-p, token limits, roles, and output formats.</p></div>',
                    unsafe_allow_html=True)
    with c3:
        st.markdown('<div class="feature-card"><h3>Quality Evaluation</h3>'
                    '<p>Compare prompts and evaluate relevance, clarity, and instruction following.</p></div>',
                    unsafe_allow_html=True)


elif page == "Prompt Builder":
    st.header("Prompt Builder")
    mode = st.selectbox("Creation mode", ["Manual", "Guided", "Template", "AI Improver"])

    if mode == "Manual":
        prompt = st.text_area("Write a prompt", height=220, placeholder="Write clear instructions for the model...")
        if st.button("Prepare prompt", type="primary"):
            if prompt.strip():
                st.session_state["builder_manual"] = prompt.strip()
                st.success("Prompt prepared.")
            else:
                st.warning("Enter a prompt.")
        if st.session_state.get("builder_manual"):
            prompt_preview("Prompt preview", st.session_state["builder_manual"])
            st.download_button("Download prompt", st.session_state["builder_manual"], "prompt.txt")

    elif mode == "Guided":
        role = st.text_input("Role", placeholder="Python teacher")
        task = st.text_area("Task", placeholder="Explain Python loops")
        context = st.text_area("Context", placeholder="Audience: beginner students")
        c1, c2 = st.columns(2)
        with c1:
            tone = st.selectbox("Tone", ["Simple", "Professional", "Friendly", "Technical"])
            technique = st.selectbox("Technique", ["Zero-shot", "Few-shot", "Role-based", "Structured"])
        with c2:
            output_format = st.selectbox("Output format", ["Paragraph", "Bullet points", "Step-by-step", "Table", "JSON"])
            language = st.text_input("Language", "English")

        if st.button("Build prompt", type="primary"):
            if not role.strip() or not task.strip():
                st.warning("Enter both a role and a task.")
            else:
                few_shot = ""
                if technique == "Few-shot":
                    few_shot = "\nExamples:\nUse 2-3 representative examples to establish the desired pattern.\n"
                elif technique == "Structured":
                    few_shot = "\nReturn a complete, consistently structured response.\n"
                generated = (
                    f"Act as a {role}.\n\n"
                    f"Task:\n{task}\n\n"
                    f"Context:\n{context or 'No additional context provided.'}\n\n"
                    f"Tone: {tone}\nLanguage: {language}\n"
                    f"Output format: {output_format}\n"
                    f"Prompting technique: {technique}\n"
                    f"{few_shot}"
                    "Do not invent facts. Ask for missing essential information when necessary."
                )
                st.session_state["builder_guided"] = generated
                st.success("Guided prompt created.")

        if st.session_state.get("builder_guided"):
            prompt_preview("Generated prompt", st.session_state["builder_guided"])
            st.download_button("Download prompt", st.session_state["builder_guided"], "guided_prompt.txt")

    elif mode == "Template":
        templates = {
            "Explain a technical topic": "Act as a patient technical teacher. Explain {topic} to a beginner. Include a definition, one practical example, common mistakes, and a short practice exercise.",
            "Review code": "Act as a senior software engineer. Review this code for correctness, security, readability, and performance:\n\n{topic}\n\nProvide prioritized findings and improved code.",
            "Analyze data": "Act as a data analyst. Analyze the following data or requirements:\n\n{topic}\n\nState assumptions, findings, and actionable recommendations.",
            "Generate JSON": "Act as a structured-output assistant. Return only valid JSON for this request:\n\n{topic}\n\nUse clear field names and do not include Markdown fences.",
        }
        selected = st.selectbox("Template", list(templates.keys()))
        topic = st.text_area("Details", placeholder="Enter the topic, code, or requirement")
        if st.button("Apply template", type="primary"):
            if topic.strip():
                st.session_state["builder_template"] = templates[selected].replace("{topic}", topic.strip())
                st.success("Template applied.")
            else:
                st.warning("Enter details.")
        if st.session_state.get("builder_template"):
            prompt_preview("Template prompt", st.session_state["builder_template"])

    else:
        idea = st.text_area("Describe the desired prompt", height=180)
        if st.button("Improve with AI", type="primary"):
            if not idea.strip():
                st.warning("Enter an idea.")
            else:
                with st.spinner("Improving prompt..."):
                    improved = improve_prompt(idea)
                    if improved.startswith("Error improving prompt:"):
                        st.error(improved)
                    else:
                        st.session_state["improved_prompt"] = improved
        if st.session_state["improved_prompt"]:
            st.text_area("Original prompt", idea, height=100, disabled=True)
            edited = st.text_area("Improved prompt", st.session_state["improved_prompt"], height=220)
            st.session_state["improved_prompt"] = edited
            st.download_button("Download improved prompt", edited, "improved_prompt.txt")


elif page == "AI Prompt Improver":
    st.header("AI Prompt Improver")
    st.write("Enter a simple prompt. Gemini will return a clearer, more specific, and more structured version.")

    original = st.text_area(
        "Original prompt",
        height=180,
        placeholder="Example: Explain Python loops with examples",
    )

    if st.button("Improve prompt", type="primary", use_container_width=True):
        if not original.strip():
            st.warning("Enter a prompt to improve.")
        else:
            with st.spinner("Improving your prompt..."):
                improved = improve_prompt(original.strip())

            if improved.startswith("Error improving prompt:"):
                api_error(improved.replace("Error improving prompt: ", "", 1))
            else:
                st.session_state["improved_prompt"] = improved
                st.success("Prompt improved successfully.")

    if st.session_state["improved_prompt"]:
        st.subheader("Improved prompt")
        edited = st.text_area(
            "Review or edit the improved prompt",
            value=st.session_state["improved_prompt"],
            height=240,
            key="edited_improved_prompt",
        )
        st.session_state["improved_prompt"] = edited

        c1, c2 = st.columns(2)
        with c1:
            st.download_button(
                "Download improved prompt",
                edited,
                "improved_prompt.txt",
                use_container_width=True,
            )
        with c2:
            if st.button("Save improved prompt", use_container_width=True):
                title = st.text_input(
                    "Saved prompt title",
                    value="Improved Prompt",
                    key="improved_prompt_save_title",
                )
                if title.strip():
                    save_prompt(title.strip(), edited.strip(), "AI/ML")
                    st.success("Improved prompt saved to the Prompt Library.")
                else:
                    st.warning("Enter a title before saving.")


elif page == "Prompt Playground":
    st.header("Prompt Playground")
    left, right = st.columns([2, 1])
    with left:
        prompt = st.text_area("Prompt", height=280, placeholder="Enter the final prompt you want to test...")
    with right:
        model = st.selectbox("Model", ["gemini-3.5-flash-lite", "gemini-2.5-pro", "gemini-2.5-flash-lite"])
        temperature = st.slider("Temperature", 0.0, 2.0, 0.7, 0.1)
        top_p = st.slider("Top-p", 0.0, 1.0, 0.95, 0.05)
        max_tokens = st.slider("Max output tokens", 128, 4096, 1024, 128)

    if st.button("Generate response", type="primary", use_container_width=True):
        if not prompt.strip():
            st.warning("Enter a prompt.")
        else:
            with st.spinner("Generating response..."):
                try:
                    response = generate_content(
                        prompt,
                        model=model,
                        temperature=temperature,
                        top_p=top_p,
                        max_output_tokens=max_tokens,
                    )
                    st.session_state["playground_response"] = response
                except Exception as error:
                    api_error(error)
                    st.session_state["playground_response"] = ""

    if st.session_state["playground_response"]:
        st.subheader("Generated response")
        st.markdown(st.session_state["playground_response"])
        st.download_button(
            "Download response",
            st.session_state["playground_response"],
            "response.txt",
        )


elif page == "Response Comparison":
    st.header("Response Comparison")
    c1, c2 = st.columns(2)
    with c1:
        prompt_a = st.text_area("Prompt A", height=220, key="prompt_a")
        temperature_a = st.slider("Temperature A", 0.0, 2.0, 0.2, 0.1)
    with c2:
        prompt_b = st.text_area("Prompt B", height=220, key="prompt_b")
        temperature_b = st.slider("Temperature B", 0.0, 2.0, 0.9, 0.1)

    if st.button("Generate both responses", type="primary"):
        if not prompt_a.strip() or not prompt_b.strip():
            st.warning("Enter both prompts.")
        else:
            with st.spinner("Comparing prompt responses..."):
                try:
                    st.session_state["comparison_a"] = generate_content(prompt_a, temperature=temperature_a)
                    st.session_state["comparison_b"] = generate_content(prompt_b, temperature=temperature_b)
                except Exception as error:
                    api_error(error)

    c1, c2 = st.columns(2)
    with c1:
        st.subheader("Response A")
        st.markdown(st.session_state["comparison_a"] or "Generate Prompt A to see its response.")
    with c2:
        st.subheader("Response B")
        st.markdown(st.session_state["comparison_b"] or "Generate Prompt B to see its response.")


elif page == "Prompt Evaluator":
    st.header("Prompt Evaluator")
    prompt = st.text_area("Prompt", height=180)
    response = st.text_area("Response to evaluate", height=220)
    if st.button("Evaluate response", type="primary"):
        if not prompt.strip() or not response.strip():
            st.warning("Enter both the prompt and response.")
        else:
            with st.spinner("Evaluating..."):
                try:
                    st.session_state["evaluation"] = evaluate_prompt_response(prompt, response)
                except Exception as error:
                    api_error(error)
    if st.session_state["evaluation"]:
        st.subheader("Evaluation")
        st.markdown(st.session_state["evaluation"])
        st.info("Scores are AI-generated estimates and should be reviewed by a human.")


elif page == "Prompt Library":
    st.header("Prompt Library")
    tab_save, tab_view = st.tabs(["Save prompt", "Saved prompts"])

    with tab_save:
        with st.form("save_prompt"):
            title = st.text_input("Title")
            category = st.selectbox("Category", ["General", "Education", "Programming", "Business", "Data Science", "AI/ML", "Other"])
            content = st.text_area("Prompt content", height=220)
            submitted = st.form_submit_button("Save to library", type="primary")
        if submitted:
            if title.strip() and content.strip():
                save_prompt(title.strip(), content.strip(), category)
                st.success("Prompt saved.")
                st.rerun()
            else:
                st.warning("Title and prompt content are required.")

    with tab_view:
        keyword = st.text_input("Search library")
        try:
            prompts = search_prompts(keyword.strip()) if keyword.strip() else get_all_prompts()
        except Exception as error:
            prompts = []
            st.error(f"Database error: {error}")

        st.caption(f"{len(prompts)} prompt(s)")
        categories = ["General", "Education", "Programming", "Business", "Data Science", "AI/ML", "Other"]
        for prompt in prompts:
            prompt_id, prompt_title, prompt_text, prompt_category, created_at, updated_at = prompt
            with st.expander(f"{prompt_title} - {prompt_category}", expanded=False):
                st.caption(f"Created: {created_at} | Updated: {updated_at}")
                with st.form(f"edit_{prompt_id}", clear_on_submit=False):
                    edit_title = st.text_input("Title", prompt_title)
                    edit_category = st.selectbox(
                        "Category",
                        categories,
                        index=categories.index(prompt_category) if prompt_category in categories else 0,
                    )
                    edit_text = st.text_area("Prompt", prompt_text, height=180)
                    update = st.form_submit_button("Update prompt")
                if update:
                    if edit_title.strip() and edit_text.strip():
                        result = update_prompt(prompt_id, edit_title.strip(), edit_text.strip(), edit_category)
                        st.success("Updated; previous version saved.") if result else st.info("No changes detected.")
                        if result:
                            st.rerun()
                    else:
                        st.warning("Title and prompt content are required.")
                c1, c2 = st.columns(2)
                with c1:
                    st.download_button("Download", prompt_text, f"prompt_{prompt_id}.txt")
                with c2:
                    if st.button("Delete", key=f"delete_{prompt_id}"):
                        delete_prompt(prompt_id)
                        st.success("Prompt deleted.")
                        st.rerun()


elif page == "Version History":
    st.header("Version History")
    prompts = get_all_prompts()
    if not prompts:
        st.info("Save a prompt in the library to begin version tracking.")
    else:
        prompt_options = {f"{item[1]} (ID {item[0]})": item[0] for item in prompts}
        selected_name = st.selectbox("Saved prompt", list(prompt_options))
        prompt_id = prompt_options[selected_name]
        current = next(item for item in prompts if item[0] == prompt_id)

        st.subheader("Current version")
        c1, c2 = st.columns(2)
        c1.write(f"**Title:** {current[1]}")
        c2.write(f"**Category:** {current[3]}")
        st.text_area("Current prompt", current[2], height=180, disabled=True)

        versions = get_prompt_versions(prompt_id)
        st.divider()
        if not versions:
            st.info("No previous versions yet. Update this prompt in the library to create one.")
        else:
            version_options = {f"Version {item[2]} - {item[6]}": item for item in versions}
            selected_label = st.selectbox("Previous version", list(version_options))
            previous = version_options[selected_label]

            c1, c2 = st.columns(2)
            with c1:
                st.subheader("Previous")
                st.write(f"**Title:** {previous[3]}")
                st.write(f"**Category:** {previous[5]}")
                st.text_area("Previous content", previous[4], height=220, disabled=True)
            with c2:
                st.subheader("Current")
                st.write(f"**Title:** {current[1]}")
                st.write(f"**Category:** {current[3]}")
                st.text_area("Current content", current[2], height=220, disabled=True)

            confirm = st.checkbox("I understand the current version will be replaced")
            if st.button("Restore selected version", type="primary"):
                if not confirm:
                    st.warning("Confirm restoration first.")
                elif restore_prompt_version(prompt_id, previous[0]):
                    st.success("Previous version restored.")
                    st.rerun()
                else:
                    st.info("This version is already current.")
