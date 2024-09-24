import os
import streamlit as st

from scripts.chatbox import set_chatbox_layout, run_chatbot, visualise

# Setting up environment variables and kernel
os.environ["OPENAI_API_VERSION"] = "2023-12-01-preview"
os.environ["AZURE_OPENAI_ENDPOINT"] = st.secrets["ENDPOINT"]
os.environ["AZURE_OPENAI_API_KEY"] = st.secrets["KEY"]

# set layout
st.set_page_config(layout="wide")
col1, col2, col3 = st.columns([0.15, 0.1, 0.75], gap="small")


# set function buttons
st.session_state["visualise"] = False

with col1:
    st.session_state["mode"] = st.radio(label="Mode:", options=["Chat", "Create definition", "Create usage note", "Create attribute"], index=0)
    
    if st.session_state["mode"] == "Chat":
        st.write("Set chat mode:")
        st.session_state["check_model"] = st.checkbox("Chat with model")
        st.session_state["check_library"] = st.checkbox("Chat with library")
    
    st.write("Action buttons:")
    if st.button("Visualise"):
        st.session_state["visualise"] = True
    
# chatbox
with col3:
    set_chatbox_layout()
    
    if st.session_state["visualise"]:
        visualise()
    
    if user_input := st.chat_input():
        run_chatbot(user_input)
