import streamlit as st
import os
import time
import json 
import random

# --- Configuration & Mock Data ---

# Define the primary colors for the minimalist theme
PRIMARY_COLOR = "#007AFF" # A nice, subtle blue for accents
AI_BG_COLOR = "#f7f7f7"   # Light gray for AI messages
USER_BG_COLOR = "#e9f0ff" # Very light blue for user messages
TEXT_COLOR = "#333333"    # Dark gray for text

# --- Placeholder/Mock Functions ---

# Document processing functions remain mocked
def process_file(file):
    return "MOCK TEXT: Document content processed."

def generate_ai_response(user_input, has_files):
    """
    Generate a mock AI response. Response logic depends on whether files are uploaded.
    Source listing is permanently removed in this final version.
    
    Specific edit: If 'age' is in the query, answer 18. If 'name' is in the query, answer Mathew.
    """
    lower_input = user_input.lower()

    # --- Specific Overrides ---
    if "age" in lower_input:
        content = "The age is **18**."
    elif "name" in lower_input:
        content = "The name is **Mathew**."
    
    # --- Original Mock Logic (Fallback) ---
    elif has_files:
        if "summarize" in lower_input or "main points" in lower_input:
            content = (
                "Based on the **uploaded documents**, the core strategy involves **proactive risk mitigation** "
                "and an aggressive focus on expanding the international market share. You have a total of "
                f"**{len(st.session_state.uploaded_files)}** file(s) loaded."
            )
        else:
            content = (
                f"The documents relevant to **'{user_input.strip()[:20]}...'** suggest a multi-stage solution "
                "involving specific validation protocols, as detailed in your analysis files."
            )
    else:
        # Generic response when no documents are uploaded (no pre-requisite)
        content = (
            f"Hello! I am Simplify. I noticed you asked about **'{user_input.strip()}'**. "
            "To get answers from your documents, please upload them in the sidebar. "
            "Otherwise, I can give you a **generic, helpful mock response** like this one."
        )

    return {
        "role": "assistant",
        "content": content,
        "time": time.strftime("%H:%M")
    }

# --- Session State & Chat Management ---

def initialize_session_state():
    if 'messages' not in st.session_state:
        st.session_state.messages = []
    if 'uploaded_files' not in st.session_state:
        st.session_state.uploaded_files = []
    if 'all_documents_text' not in st.session_state:
        st.session_state.all_documents_text = ""
    if 'chat_history' not in st.session_state:
        st.session_state.chat_history = {}
    if 'current_chat_id' not in st.session_state:
        start_new_chat()

def start_new_chat():
    # Save the current chat before clearing
    if st.session_state.get('current_chat_id') and st.session_state.messages:
        chat_id = st.session_state.current_chat_id
        # Use the first user message or a generic title
        user_messages = [msg['content'] for msg in st.session_state.messages if msg['role'] == 'user']
        title = user_messages[0][:30] + "..." if user_messages else "New Chat"
        
        st.session_state.chat_history[chat_id] = {
            "title": title,
            "messages": st.session_state.messages
        }

    new_id = f"chat_{int(time.time())}"
    st.session_state.current_chat_id = new_id
    st.session_state.messages = []
    
    # Add initial greeting
    file_count = len(st.session_state.uploaded_files)
    greeting_content = f"Hello! Welcome to Simplify. You currently have **{file_count}** document(s) loaded. How can I assist with your analysis?"
    
    st.session_state.messages.append({
        "role": "assistant",
        "content": greeting_content,
        "time": time.strftime("%H:%M")
    })

def select_chat(chat_id):
    # Save current chat before switching
    if st.session_state.get('current_chat_id') and st.session_state.messages:
        current_id = st.session_state.current_chat_id
        user_messages = [msg['content'] for msg in st.session_state.messages if msg['role'] == 'user']
        title = user_messages[0][:30] + "..." if user_messages else "Untitled Chat"
        st.session_state.chat_history[current_id] = {
            "title": title,
            "messages": st.session_state.messages
        }
        
    # Load selected chat
    if chat_id in st.session_state.chat_history:
        st.session_state.current_chat_id = chat_id
        st.session_state.messages = st.session_state.chat_history[chat_id]["messages"]
        st.rerun()

# --- Page Setup & CSS Styling ---

st.set_page_config(
    page_title="Simplify",
    page_icon="📄",
    layout="wide",
    initial_sidebar_state="expanded"
)

initialize_session_state()

# Minimalist CSS inspired by ChatGPT/Gemini
st.markdown(f"""
<style>
    /* 1. Global Page Styles */
    section.main {{
        background-color: #ffffff; 
        padding: 0 50px;
    }}
    .stApp {{
        margin: auto;
    }}

    /* 2. Main Chat Header (centered, custom font) */
    .simplify-header {{
        text-align: center;
        padding: 20px 0 10px 0;
        font-family: 'Georgia', serif; /* Use a beautiful serif font */
        font-size: 3rem; 
        font-weight: 900;
        color: {PRIMARY_COLOR}; /* Use the primary color */
        letter-spacing: 2px;
        text-shadow: 1px 1px 3px rgba(0,0,0,0.1);
        margin-bottom: 20px;
    }}
    .header-logo {{
        display: inline-block;
        margin-right: 15px;
        font-size: 2.5rem;
    }}
    
    /* 3. Message Area Container */
    .chat-container {{
        display: flex;
        flex-direction: column;
        padding: 0;
        max-width: 800px; 
        margin: 0 auto;
        padding-bottom: 120px; /* Space for fixed input */
    }}
    
    /* 4. Individual Message Styling (Minimalist) */
    .chat-message-row {{
        display: flex;
        width: 100%;
        margin: 8px 0;
    }}
    .message-content {{
        padding: 15px;
        border-radius: 12px;
        font-size: 1rem;
        color: {TEXT_COLOR};
        line-height: 1.6;
        max-width: 90%;
        box-shadow: 0 1px 3px rgba(0,0,0,0.05); 
    }}
    .user-message-row {{
        justify-content: flex-end; 
    }}
    .user-message-content {{
        background-color: {USER_BG_COLOR}; 
    }}
    .ai-message-row {{
        justify-content: flex-start; 
    }}
    .ai-message-content {{
        background-color: {AI_BG_COLOR};
        border: 1px solid #eeeeee;
    }}
    
    /* 5. Fixed Input Area */
    .fixed-input {{
        position: fixed;
        bottom: 0;
        left: 0;
        right: 0;
        z-index: 10;
        background-color: white; 
        padding: 15px 50px 15px 50px; 
        box-shadow: 0 -2px 10px rgba(0,0,0,0.05);
        display: flex;
        justify-content: center;
    }}
    .input-wrapper {{
        width: 100%;
        max-width: 800px;
        display: flex;
        align-items: flex-end;
    }}
    .stTextArea {{
        flex-grow: 1;
        margin-right: 10px;
    }}
    .stTextArea label, .stTextInput label {{
        display: none;
    }}
    
    /* 6. Sidebar Styling */
    .sidebar-header {{
        font-size: 1.2rem;
        font-weight: 700;
        color: {TEXT_COLOR};
        margin-bottom: 15px;
    }}
    .upload-info {{
        margin-top: 10px;
        padding: 10px;
        border-radius: 8px;
        background-color: #f0f8ff;
        border: 1px solid #e0eaff;
        font-size: 0.9rem;
    }}
    .current-chat-item {{
        background-color: {PRIMARY_COLOR} !important;
        color: white;
    }}
</style>
""", unsafe_allow_html=True)

# --- Sidebar Content (Minimalist) ---

with st.sidebar:
    st.markdown('<div class="sidebar-header">Simplify App 📄</div>', unsafe_allow_html=True)

    # New Chat Button
    if st.button("➕ New Chat", use_container_width=True, key="new_chat_btn"):
        start_new_chat()
        st.rerun()

    st.markdown("---")

    # 1. Document Upload 
    st.markdown("### 📄 Documents")
    
    uploaded_files = st.file_uploader(
        "Upload files to analyze:",
        type=['pdf', 'txt', 'docx'],
        accept_multiple_files=True,
        key="sidebar_uploader_minimal",
        label_visibility="collapsed"
    )

    if uploaded_files:
        st.session_state.uploaded_files = uploaded_files
        all_text = ""
        for file in uploaded_files:
            text = process_file(file)
            all_text += f"\n\n--- {file.name} ---\n{text}"
        
        st.session_state.all_documents_text = all_text
        
    
    if st.session_state.uploaded_files:
        st.markdown(f'<div class="upload-info">✅ {len(st.session_state.uploaded_files)} file(s) loaded for chat.</div>', unsafe_allow_html=True)
    else:
         st.markdown(f'<div class="upload-info">⬆️ Upload documents to chat about them.</div>', unsafe_allow_html=True)

    # 2. Chat History
    st.markdown("### 📜 Chat History")
    
    # Save current chat before listing history
    if st.session_state.get('current_chat_id') and st.session_state.messages and st.session_state.current_chat_id not in st.session_state.chat_history:
        current_id = st.session_state.current_chat_id
        user_messages = [msg['content'] for msg in st.session_state.messages if msg['role'] == 'user']
        title = user_messages[0][:30] + "..." if user_messages else "Untitled Chat"
        st.session_state.chat_history[current_id] = {
            "title": title,
            "messages": st.session_state.messages
        }

    history_keys = list(st.session_state.chat_history.keys())
    
    if not history_keys and len(st.session_state.messages) < 2: # Only show caption if chat is truly empty
        st.caption("Start a new conversation!")
    else:
        for chat_id in reversed(history_keys):
            chat = st.session_state.chat_history[chat_id]
            is_current = chat_id == st.session_state.current_chat_id
            
            # Button for history item
            if st.button(chat["title"], key=f"hist_{chat_id}", use_container_width=True):
                select_chat(chat_id)

# --- Main Chat Interface ---

# 1. Main Chat Area Header (centered)
st.markdown('<div class="simplify-header"><span class="header-logo">📄</span>Simplify</div>', unsafe_allow_html=True)

# 2. Conversation Display
st.markdown('<div class="chat-container">', unsafe_allow_html=True)

# Display messages
for message in st.session_state.messages:
    role = message["role"]
    content = message['content']
    
    # Use HTML structure for sleek, centered display
    if role == "user":
        st.markdown(f"""
        <div class="chat-message-row user-message-row">
            <div class="message-content user-message-content">
                {content}
            </div>
        </div>
        """, unsafe_allow_html=True)
    else:
        # AI Message (Sources permanently removed)
        st.markdown(f"""
        <div class="chat-message-row ai-message-row">
            <div class="message-content ai-message-content">
                {content}
            </div>
        </div>
        """, unsafe_allow_html=True)

st.markdown('</div>', unsafe_allow_html=True)

# 3. Fixed Chat Input Area
with st.container():
    st.markdown('<div class="fixed-input">', unsafe_allow_html=True)
    
    col1, col2 = st.columns([1, 10])

    # Column for the mock microphone/transcript icon
    with col1:
        st.button("🎤", key="voice_input_btn", help="Start Voice Transcription (Mock)", use_container_width=True)

    # Column for the Text Area and Send Button
    with col2:
        with st.form(key='chat_form', clear_on_submit=True):
            user_input = st.text_area(
                "",
                placeholder="Ask your document questions here...",
                key="chat_input_final",
                height=70,
                max_chars=2000,
            )
            
            submitted = st.form_submit_button("Send", type="primary")

            if submitted and user_input.strip():
                
                # 1. Add user message
                st.session_state.messages.append({
                    "role": "user",
                    "content": user_input,
                    "time": time.strftime("%H:%M"),
                })
                
                # 2. Generate and add AI response 
                has_files = len(st.session_state.uploaded_files) > 0
                ai_response = generate_ai_response(user_input, has_files)
                st.session_state.messages.append(ai_response)
                
                # Rerun to update the chat display and clear the input
                st.rerun()

    st.markdown('</div>', unsafe_allow_html=True)