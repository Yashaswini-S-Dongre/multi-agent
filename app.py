import streamlit as st
from multi_agent_system import build_graph, StudyState

# Page configuration
st.set_page_config(
    page_title="AI Study Planner",
    page_icon="📚",
    layout="wide"
)

# Main Title
st.title("📚 Multi-Agent Study Planner")
st.markdown("A four-agent system built with **LangChain**, **LangGraph**, and **Groq**.")

# ---------------------------------------------------------------------------
# Sidebar Inputs
# ---------------------------------------------------------------------------
with st.sidebar:
    st.header("⚙️ Study Parameters")
    topic = st.text_input("What do you want to study?", placeholder="e.g., Quantum Computing")
    skill_level = st.selectbox("Your skill level", ["beginner", "intermediate", "advanced"])
    
    col1, col2 = st.columns(2)
    with col1:
        days_available = st.number_input("Days available", min_value=1, max_value=365, value=7)
    with col2:
        hours_per_day = st.number_input("Hours per day", min_value=0.5, max_value=24.0, value=2.0, step=0.5)
        
    generate_btn = st.button("Generate Study Plan", type="primary", use_container_width=True)

# ---------------------------------------------------------------------------
# Execution & State Management
# ---------------------------------------------------------------------------
if generate_btn:
    if not topic.strip():
        st.warning("Please enter a topic to study.")
    else:
        # Initialize the state exactly as your backend expects
        initial_state: StudyState = {
            "topic": topic,
            "days_available": int(days_available),
            "hours_per_day": float(hours_per_day),
            "skill_level": skill_level,
            "subtopics": [],
            "resources": [],
            "schedule": [],
            "quiz": [],
        }

        # Run the workflow with a spinner
        with st.spinner("🤖 Agents are collaborating to build your plan..."):
            app = build_graph()
            try:
                final_state = app.invoke(initial_state)
                st.session_state['final_state'] = final_state
                st.success("Study plan successfully generated!")
            except Exception as e:
                st.error(f"An error occurred: {e}")

# ---------------------------------------------------------------------------
# Output Rendering
# ---------------------------------------------------------------------------
# Check if we have results stored in session state
if 'final_state' in st.session_state:
    state = st.session_state['final_state']
    
    # Create Tabs for organizing the UI
    tab1, tab2, tab3, tab4 = st.tabs(["🗂️ Subtopics", "🔗 Resources", "📅 Schedule", "📝 Practice Quiz"])
    
    # --- Tab 1: Subtopics (Agent 1 Output) ---
    with tab1:
        st.subheader("Curriculum Breakdown")
        for i, s in enumerate(state.get("subtopics", [])):
            with st.expander(f"**{i+1}. {s.get('name')}** (Difficulty: {s.get('difficulty').title()} | ~{s.get('est_hours')}h)"):
                st.write(s.get("summary"))

    # --- Tab 2: Resources (Agent 2 Output) ---
    with tab2:
        st.subheader("Curated Learning Materials")
        # Group resources by format for better UI
        for r in state.get("resources", []):
            format_icon = {
                "video": "🎥", "article": "📄", "book": "📖", 
                "course": "🎓", "interactive": "💻"
            }.get(r.get("format", "article").lower(), "🔗")
            
            st.markdown(f"**{format_icon} [{r.get('format').title()}] {r.get('title')}**")
            st.markdown(f"*Subtopic: {r.get('subtopic')}*")
            st.info(r.get("why"))
            st.divider()

    # --- Tab 3: Schedule (Agent 3 Output) ---
    with tab3:
        st.subheader(f"Your {state['days_available']}-Day Plan")
        for day in state.get("schedule", []):
            st.markdown(f"### Day {day.get('day')}: {day.get('focus')}")
            
            # Display blocks as a table or list
            for block in day.get("blocks", []):
                st.markdown(f"- ⏱️ **{block.get('minutes')} min** | **{block.get('subtopic')}**: {block.get('activity')}")
                
            if day.get("reflection"):
                st.success(f"**Reflection:** {day.get('reflection')}")
            st.divider()

    # --- Tab 4: Quiz (Agent 4 Output) ---
    with tab4:
        st.subheader("Knowledge Check")
        st.write("Test yourself after completing your study plan!")
        
        with st.form("quiz_form"):
            user_answers = {}
            for i, q in enumerate(state.get("quiz", [])):
                st.markdown(f"**Q{i+1} ({q.get('subtopic')}):** {q.get('question')}")
                
                if q.get("type") == "multiple_choice":
                    options = q.get("options", [])
                    user_answers[i] = st.radio(f"Select answer for Q{i+1}:", options, key=f"q_{i}", label_visibility="collapsed")
                else:
                    user_answers[i] = st.text_input(f"Your answer for Q{i+1}:", key=f"q_{i}", label_visibility="collapsed")
                
                # Store the correct answer in an expander so they don't see it immediately
                with st.expander("Reveal Answer"):
                    st.write(f"**Correct Answer:** {q.get('answer')}")
                st.write("")
            
            st.form_submit_button("Submit Quiz")