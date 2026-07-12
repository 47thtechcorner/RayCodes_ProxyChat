import streamlit as st
from openai import OpenAI
import time

# Configure Streamlit Page
st.set_page_config(
    page_title="ProxyChat Vision ⚡",
    page_icon="🤖",
    layout="centered"
)

# Sidebar Configuration
with st.sidebar:
    st.markdown("### ⚙️ Proxy Configuration")
    st.markdown("Connects to CLI Proxy API.")
    
    proxy_url = st.text_input("Base URL", value="http://localhost:8080/v1")
    model_name = st.text_input("Model Name", value="gpt-4o")
    
    st.markdown("---")
    st.markdown("### 💡 Switch Models Instantly")
    st.markdown("- **OpenAI**: `gpt-4o`")
    st.markdown("- **Claude**: `claude-3-5-sonnet-20241022`")
    st.markdown("- **Gemini**: `gemini-1.5-pro`")
    st.markdown("- **Local**: `qwen2.5-coder:1.5b`")
    
    if st.button("Clear Chat"):
        st.session_state.messages = []
        st.rerun()

# Title
st.title("⚡ ProxyChat Vision")
st.markdown("*A unified interface powered by CLI Proxy API.*")

# Initialize Chat History
if "messages" not in st.session_state:
    st.session_state.messages = []

# Display Chat History
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# User Input
if prompt := st.chat_input("Ask anything..."):
    # Append user message
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    # Initialize OpenAI Client (using Proxy)
    # API key is a dummy value because the proxy handles actual authentication
    try:
        client = OpenAI(
            base_url=proxy_url,
            api_key="sk-cli-proxy-dummy-key"
        )
        
        with st.chat_message("assistant"):
            message_placeholder = st.empty()
            full_response = ""
            
            # Call Proxy API with streaming
            responses = client.chat.completions.create(
                model=model_name,
                messages=[
                    {"role": m["role"], "content": m["content"]}
                    for m in st.session_state.messages
                ],
                stream=True,
            )
            
            for chunk in responses:
                if chunk.choices[0].delta.content is not None:
                    full_response += chunk.choices[0].delta.content
                    message_placeholder.markdown(full_response + "▌")
            
            message_placeholder.markdown(full_response)
        
        st.session_state.messages.append({"role": "assistant", "content": full_response})
        
    except Exception as e:
        st.error(f"Error connecting to proxy: {str(e)}")
        st.info("Make sure CLI Proxy API is running on " + proxy_url)
