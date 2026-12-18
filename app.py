import streamlit as st

from live_llm import  groq
from my_agent import build_agent, ask
import os


# ==========================================
# 1. STREAMLIT PAGE CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="Environmental Intelligence Agent",
    page_icon="🌍",
    layout="wide"
)


# ==========================================
# 2. APPLICATION HEADER
# ==========================================

st.title("🌍 Environmental Intelligence Agent")

st.markdown(
    """
    Ask questions about environmental conditions.

    Available capabilities:
    - 🌫️ Air quality and smog
    - 🚴 Outdoor activity recommendations
    - 🌎 Earthquake monitoring
    - 🌊 River flood risk estimation
    - 🌅 Golden-hour photography planning
    """
)

st.divider()


# ==========================================
# 3. CONFIGURATION
# ==========================================

GROQ_API_KEY = st.secrets.get(
    "GROQ_API_KEY",
    os.getenv("GROQ_API_KEY")
)

GROQ_MODEL = st.secrets.get(
    "GROQ_MODEL",
    "openai/gpt-oss-20b"
)

if GROQ_API_KEY:
    os.environ["GROQ_API_KEY"] = GROQ_API_KEY

# ==========================================
# 4. INITIALIZE AGENT
# ==========================================

@st.cache_resource
def initialize_agent(model_name):

    
    model = groq(model=model_name)

    agent = build_agent(model)

    return agent


# ==========================================
# 5. CHAT HISTORY
# ==========================================

if "messages" not in st.session_state:
    st.session_state.messages = []


# Display previous messages

for message in st.session_state.messages:

    with st.chat_message(message["role"]):

        st.markdown(message["content"])

        if message["role"] == "assistant":
            if message.get("tools"):
                st.caption(
                    "Tools used: " +
                    ", ".join(message["tools"])
                )


# ==========================================
# 6. USER INPUT
# ==========================================

question = st.chat_input(
    "Ask an environmental question..."
)


# ==========================================
# 7. PROCESS USER QUESTION
# ==========================================

if question:

    # Display user message

    st.session_state.messages.append({
        "role": "user",
        "content": question
    })

    with st.chat_message("user"):
        st.markdown(question)

    # Generate response

    with st.chat_message("assistant"):

        try:

            if not GROQ_API_KEY:
                st.error(
                    "GROQ_API_KEY is missing. "
                    "Configure it in Streamlit secrets."
                )
                st.stop()

            with st.spinner(
                "Environmental agent is analyzing..."
            ):

                agent = initialize_agent(GROQ_MODEL)

                answer, tools_used = ask(
                    agent,
                    question
                )

            st.markdown(answer)

            if tools_used:
                with st.expander("Tools executed"):
                    for tool in tools_used:
                        st.write(f"🔧 {tool}")

            st.session_state.messages.append({
                "role": "assistant",
                "content": answer,
                "tools": tools_used
            })

        except Exception as e:

            st.error(f"Error: {e}")
