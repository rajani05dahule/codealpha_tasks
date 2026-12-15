import streamlit as st
from chatbot import FAQChatbot
from datetime import datetime


# ---------------- PAGE CONFIGURATION ----------------

st.set_page_config(
    page_title="FAQ Chatbot",
    page_icon="🤖",
    layout="centered"
)


# ---------------- CUSTOM CSS ----------------

st.markdown("""
<style>

.main {
    background-color: #f8f9fc;
}

.stChatMessage {
    border-radius: 12px;
}

</style>
""", unsafe_allow_html=True)


# ---------------- SIDEBAR ----------------

with st.sidebar:

    st.title("🤖 FAQ Chatbot")

    st.write(
        "An intelligent chatbot that answers frequently asked questions."
    )

    st.divider()

    st.subheader("About Project")

    st.write("""
    This chatbot uses Natural Language Processing
    and Machine Learning techniques to understand
    questions and retrieve relevant answers.
    """)

    st.subheader("Technologies")

    st.write("""
    - Python
    - NLTK
    - Scikit-learn
    - TF-IDF
    - Cosine Similarity
    - Streamlit
    """)

    st.divider()

    st.caption(
        "Developed as part of CodeAlpha AI Internship."
    )


# ---------------- MAIN INTERFACE ----------------

st.title("🤖 FAQ Chatbot")

st.write(
    "Ask me questions about Python, AI, Machine Learning, NLP and Computer Science."
)

st.info(
    "💡 Select a suggested question or type your own question below."
)


# ---------------- LOAD CHATBOT ----------------

@st.cache_resource
def load_chatbot():
    return FAQChatbot()


bot = load_chatbot()


# ---------------- INITIALIZE CHAT HISTORY ----------------

if "messages" not in st.session_state:
    st.session_state.messages = []


# ---------------- SUGGESTED QUESTIONS ----------------

st.subheader("Suggested Questions")

suggested_questions = [
    "What is Python?",
    "What is Artificial Intelligence?",
    "What is Machine Learning?",
    "What is NLP?"
]

cols = st.columns(2)

for index, question in enumerate(suggested_questions):

    with cols[index % 2]:

        if st.button(question, use_container_width=True):

            st.session_state.selected_question = question


# ---------------- DISPLAY CHAT HISTORY ----------------

for message in st.session_state.messages:

    with st.chat_message(message["role"]):

        st.write(message["content"])

        st.caption(message.get("time", ""))


# ---------------- USER INPUT ----------------

user_question = st.chat_input(
    "Type your question here..."
)


# ---------------- HANDLE SUGGESTED QUESTIONS ----------------

if "selected_question" in st.session_state:

    user_question = st.session_state.selected_question

    del st.session_state.selected_question


# ---------------- GENERATE CHATBOT RESPONSE ----------------

if user_question:

    current_time = datetime.now().strftime("%I:%M %p")

    # Store user message

    st.session_state.messages.append({
        "role": "user",
        "content": user_question,
        "time": current_time
    })

    # Generate chatbot response

    response = bot.get_response(user_question)

    # Store chatbot response

    st.session_state.messages.append({
        "role": "assistant",
        "content": response,
        "time": datetime.now().strftime("%I:%M %p")
    })

    # Refresh the application

    st.rerun()


# ---------------- CLEAR CHAT ----------------

if st.button("🗑️ Clear Chat"):

    st.session_state.messages = []

    st.rerun()