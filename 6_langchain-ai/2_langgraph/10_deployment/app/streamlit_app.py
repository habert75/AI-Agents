"""
Streamlit Frontend for LangGraph Agent
A web interface to interact with the AI agent running on FastAPI backend.
"""

import streamlit as st
import requests
import json
from datetime import datetime
from typing import Optional
import os
import uuid

# Configuration
API_BASE_URL = os.getenv("API_BASE_URL", "http://localhost:8005")
HEALTH_CHECK_URL = f"{API_BASE_URL}/health"
AGENT_URL = f"{API_BASE_URL}/agent"

# Page configuration
st.set_page_config(
    page_title="AI Agent Chat",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Initialize session state
if "session_id" not in st.session_state:
    st.session_state.session_id = str(uuid.uuid4())

if "messages" not in st.session_state:
    st.session_state.messages = []

if "api_available" not in st.session_state:
    st.session_state.api_available = False


def check_api_health() -> bool:
    """Check if the API is available."""
    try:
        response = requests.get(HEALTH_CHECK_URL, timeout=2)
        return response.status_code == 200
    except requests.exceptions.RequestException:
        return False


def send_message_to_agent(user_message: str) -> Optional[str]:
    """Send a message to the agent API and get a response."""
    try:
        payload = {
            "message": user_message,
            "session_id": st.session_state.session_id,
        }
        response = requests.post(AGENT_URL, json=payload, timeout=30)
        response.raise_for_status()
        data = response.json()
        return data.get("response", "No response received")
    except requests.exceptions.Timeout:
        return "⚠️ Request timed out. The agent might be processing a complex query."
    except requests.exceptions.RequestException as e:
        return f"❌ Error communicating with agent: {str(e)}"
    except json.JSONDecodeError:
        return "❌ Invalid response format from agent"


# Header
st.title("🤖 Your AI Assistant")
st.markdown("---")

# Sidebar
with st.sidebar:
    st.header("Settings")

    # API Status
    st.session_state.api_available = check_api_health()
    
    if st.session_state.api_available:
        st.success("✅ API Connected")
    else:
        st.error(f"❌ API Unavailable\nMake sure the agent server is running at {API_BASE_URL}")

    # Display API Configuration
    st.markdown("### API Configuration")
    st.info(f"🔗 **Base URL:** {API_BASE_URL}")
    st.info(f"📋 **Session ID:** `{st.session_state.session_id}`")

    # Display conversation info
    st.markdown("### Conversation Stats")
    total_messages = len(st.session_state.messages)
    user_messages = sum(1 for m in st.session_state.messages if m["role"] == "user")
    assistant_messages = total_messages - user_messages

    col1, col2 = st.columns(2)
    with col1:
        st.metric("Messages", total_messages)
    with col2:
        st.metric("Exchanges", user_messages)

    # Clear conversation button
    if st.button("🗑️ Clear Conversation", use_container_width=True):
        st.session_state.messages = []
        st.rerun()

    # New session button
    if st.button("🔄 New Session", use_container_width=True):
        st.session_state.session_id = str(uuid.uuid4())
        st.session_state.messages = []
        st.rerun()

# Main content area
st.markdown("### Chat")

# Render existing messages
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])
        if "timestamp" in message:
            st.caption(message["timestamp"])

# Input area
if st.session_state.api_available:
    user_input = st.chat_input(
        "Type your message here...",
        disabled=not st.session_state.api_available,
    )

    if user_input:
        # Add user message to session state
        timestamp = datetime.now().strftime("%H:%M:%S")
        st.session_state.messages.append(
            {
                "role": "user",
                "content": user_input,
                "timestamp": timestamp,
            }
        )

        # Display user message immediately
        with st.chat_message("user"):
            st.markdown(user_input)
            st.caption(timestamp)

        # Get response from agent
        with st.spinner("🤔 Agent is thinking..."):
            response = send_message_to_agent(user_input)

        # Add assistant message to session state
        if response:
            timestamp = datetime.now().strftime("%H:%M:%S")
            st.session_state.messages.append(
                {
                    "role": "assistant",
                    "content": response,
                    "timestamp": timestamp,
                }
            )

            # Display assistant message
            with st.chat_message("assistant"):
                st.markdown(response)
                st.caption(timestamp)

        # Rerun to update the UI
        st.rerun()
else:
    st.warning(
        f"⚠️ **API Server Not Available**\n\n"
        f"The agent API at `{API_BASE_URL}` is not responding. "
        f"Please ensure the FastAPI server is running."
    )
    st.code(
        "uvicorn main:app --host 0.0.0.0 --port 8005 --reload",
        language="bash",
    )
