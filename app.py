import streamlit as st

from live_llm import  groq
from my_agent import build_agent, ask
import os

import base64
import streamlit as st

import base64
import streamlit as st


def set_background(image_path):
    with open(image_path, "rb") as image_file:
        encoded_image = base64.b64encode(
            image_file.read()
        ).decode()

    background_css = f"""
    <style>

    /* Main application background */
    .stApp {{
        background:
            linear-gradient(
                rgba(0, 0, 0, 0.40),
                rgba(0, 0, 0, 0.55)
            ),
            url("data:image/jpeg;base64,{encoded_image}");

        background-size: cover;
        background-position: center;
        background-repeat: no-repeat;
        background-attachment: fixed;
    }}

    /* Sidebar background */
    [data-testid="stSidebar"] {{
        background:
            linear-gradient(
                rgba(0, 0, 0, 0.30),
                rgba(0, 0, 0, 0.35)
            ),
            url("data:image/jpeg;base64,{encoded_image}");

        background-size: cover;
        background-position: center;
        background-repeat: no-repeat;
        background-attachment: fixed;
    }}

    /* Make sidebar content readable */
    [data-testid="stSidebar"] * {{
        color: white;
    }}

    </style>
    """

    st.markdown(
        background_css,
        unsafe_allow_html=True
    )


# Apply background
set_background(
    "assets/Smart Forest Monitoring_ Connecting Nature, Data, and Technology.jpg"
)


# ==========================================
# 1. STREAMLIT PAGE CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="Environmental Intelligence Agent",
    page_icon="🌍",
    layout="wide"
)
st.markdown(
    """
    **Developed by Abdul Samad Afridi**

    An AI-powered environmental assistant for air quality,
    earthquake monitoring, flood risk, and golden-hour planning.
    """
)

with st.sidebar:
    st.header("🌍 Environmental Agent")

    st.write("Developed by")
    st.markdown("**Abdul Samad Afridi**")

    st.divider()

    st.metric(
        "Questions used",
        f"{st.session_state.get('question_count', 0)}/3"
    )

    st.caption("Learning & Testing Edition")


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

if "question_count" not in st.session_state:
    st.session_state.question_count = 0

MAX_QUESTIONS = 3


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

remaining = MAX_QUESTIONS - st.session_state.question_count

if remaining > 0:
    question = st.chat_input(
        f"Ask your question... ({remaining} remaining)"
    )
else:
    question = None
    st.warning(
        "You have reached the limit of 3 questions. "
        "This application is currently in learning and testing mode."
    )


# ==========================================
# 7. PROCESS USER QUESTION
# ==========================================

if question:

    # Display user message
    if st.session_state.question_count >= MAX_QUESTIONS:
        st.warning("Question limit reached.")
        st.stop()

    st.session_state.question_count += 1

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
