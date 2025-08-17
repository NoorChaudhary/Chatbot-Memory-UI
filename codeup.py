from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from langchain_community.llms import Ollama
import streamlit as st
from dotenv import load_dotenv
from datetime import datetime
import time

# Load environment variables
load_dotenv()

# Streamlit config
st.set_page_config(page_title="🦙 Llama3 Chatbot", layout="centered")
st.markdown("""
    <style>
        .stApp {
            background-color: #000;
            color: white;
        }
        .user-msg {
            background-color: #1a1a1a;
            padding: 12px;
            border-radius: 10px;
            text-align: right;
            margin: 5px 0;
        }
        .bot-msg {
            background-color: #262626;
            padding: 12px;
            border-radius: 10px;
            text-align: left;
            margin: 5px 0;
        }
        .timestamp {
            font-size: 0.7em;
            color: gray;
        }
        .chat-container {
            max-height: 60vh;
            overflow-y: auto;
        }
    </style>
""", unsafe_allow_html=True)

st.title("Chatbot with Memory & Enhanced UI")

# Temperature slider
temperature = st.sidebar.slider("🔧 Model Temperature", 0.0, 1.0, 0.7)
llm = Ollama(model="llama3.2:1b", temperature=temperature)
output_parser = StrOutputParser()

# Session state
if "chat_history" not in st.session_state:
    st.session_state.chat_history = [("system", "You are a helpful AI assistant.")]

# Chat Container
st.markdown('<div class="chat-container">', unsafe_allow_html=True)
for role, message, ts in st.session_state.get("formatted_history", []):
    msg_html = f"""
        <div class="{ 'user-msg' if role == 'user' else 'bot-msg' }">
            <div>{message}</div>
            <div class="timestamp">{ts}</div>
        </div>
    """
    st.markdown(msg_html, unsafe_allow_html=True)
st.markdown('</div>', unsafe_allow_html=True)

# Handle confirmation prompt state
if "confirm_clear" not in st.session_state:
    st.session_state.confirm_clear = False

# Show confirm bar if user clicks "Clear Chat"
if st.button("🗑️ Clear Chat"):
    st.session_state.confirm_clear = True

# If confirmation bar is active
if st.session_state.confirm_clear:
    st.warning("⚠️ Are you sure you want to clear the chat?")
    col1, col2 = st.columns(2)
    with col1:
        if st.button("✅ Yes, delete"):
            st.session_state.chat_history = [("system", "You are a helpful AI assistant.")]
            st.session_state.formatted_history = []
            st.session_state.confirm_clear = False
            st.rerun()
    with col2:
        if st.button("❌ No, cancel"):
            st.session_state.confirm_clear = False



# Export chat
if st.download_button("⬇️ Download Chat", "\n\n".join(f"{r.upper()} [{t}]: {m}" for r, m, t in st.session_state.get("formatted_history", [])), file_name="chat_history.txt"):
    st.success("Chat downloaded!")

# Chat form
with st.form("chat_form", clear_on_submit=True):
    user_input = st.text_input("💬 Ask Anything", key="user_input")
    submitted = st.form_submit_button("Send")

# Process user input
if submitted and user_input:
    timestamp = datetime.now().strftime("%H:%M:%S")
    st.session_state.chat_history.append(("user", user_input))
    st.session_state.formatted_history = st.session_state.get("formatted_history", [])
    st.session_state.formatted_history.append(("user", user_input, timestamp))

    prompt = ChatPromptTemplate.from_messages(st.session_state.chat_history)
    chain = prompt | llm | output_parser

    with st.spinner("Thinking..."):
        try:
            # Simulated delay for typing effect
            time.sleep(1)
            response = chain.invoke({})
            timestamp = datetime.now().strftime("%H:%M:%S")
            st.session_state.chat_history.append(("assistant", response))
            st.session_state.formatted_history.append(("assistant", response, timestamp))
            st.rerun()
        except Exception as e:
            st.session_state.chat_history.append(("assistant", f"Error: {e}"))
            st.session_state.formatted_history.append(("assistant", f"Error: {e}", timestamp))
            st.rerun()


