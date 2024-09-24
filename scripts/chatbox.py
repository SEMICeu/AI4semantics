import streamlit as st

from utils.chat_history import ChatHistory
from import_scripts.import_xml import import_xml
from import_scripts.import_json_ld import import_json_ld
from api_calls.visualisation import get_image_bytes
from scripts.chat_functions import chat_with_model_or_library, create_definition


def set_chatbox_layout():
    if "upload_bool" not in st.session_state:
        st.session_state["upload_bool"] = False

    # Create upload element
    label = "Upload an XML document"
    uploaded_file = st.file_uploader(label, type="xml", accept_multiple_files=False, help="Upload your XML export from EA")#, on_change=None, args=None, kwargs=None, *, disabled=False, label_visibility="visible")
    st.session_state["uploaded_file"] = uploaded_file
    
    # Handle upload
    if st.session_state["uploaded_file"] and not st.session_state["upload_bool"]:
        st.session_state["upload_bool"] = True
        print("importing")
        xml_data = import_xml()
        st.session_state["xml_data"] = xml_data
    
    
    if "upload_bool_json" not in st.session_state:
        st.session_state["upload_bool_json"] = False
    
    # Create upload element
    label = "Upload a JSON-LD context scheme"
    uploaded_file_json = st.file_uploader(label, type="jsonld", accept_multiple_files=False, help="Upload your JSON-LD context scheme")#, on_change=None, args=None, kwargs=None, *, disabled=False, label_visibility="visible")
    st.session_state["uploaded_file_json"] = uploaded_file_json
    
    # Handle upload
    if st.session_state["uploaded_file_json"] and not st.session_state["upload_bool_json"]:
        st.session_state["upload_bool_json"] = True
        print("importing")
        json_ld_data = import_json_ld()
        st.session_state["json_ld_data"] = json_ld_data
        
    # Create title and initiate chat
    st.title("Model Bot")
    if "history" not in st.session_state:
        st.session_state["history"] = ChatHistory()
        message = "Hello there! Upload an XMI document to start this session."
        st.session_state["history"].add_assistant_message(message)

    # Display existing messages in the Streamlit interface
    for msg in st.session_state.history:
        if str(msg["role"]) == "user":
            st.chat_message("human").write(msg["content"])
        elif str(msg["role"]) == "assistant":
            st.chat_message("ai").write(msg["content"])
    
    # Set up markdown to fix chat_input and layer UI issues
    st.markdown("""
    <style>
        .stChatInput { 
            position: fixed;
            bottom: 50px; 
            width: 65%;
            z-index: 3;
        }
        .fixed-square {
            position: fixed;
            bottom: 0;
            left: 28%;
            width: 67%;
            height: 100px;
            background-color: white;
            z-index: 2;
        }
        main {
            z-index 1;
        }
    </style>
    <div class="fixed-square"></div>
    """, unsafe_allow_html=True)


def run_chatbot(user_input):
    st.chat_message("human").write(user_input)
    st.session_state["history"].add_user_message(user_input)
    try:
        if st.session_state["mode"] == "Chat":
            if st.session_state["check_model"]:
                model = st.session_state["xml_data"]
            else:
                model = None

            if st.session_state["check_library"]:
                library = True
            else:
                library = False
        
            response = chat_with_model_or_library(user_input, model, library)
        elif st.session_state["mode"] == "Create definition":
            response = create_definition(user_input)
        
        #elif chosen_function == "Chat with json-ld context scheme":
        #    response = await chat_with_jsonld(kernel, st.session_state["json_ld_data"], user_input)
    except KeyError:
        response = "Please upload a model to use this function."

    st.chat_message("ai").write(response)
    st.session_state["history"].add_assistant_message(response)


def visualise():
    try:
        image_bytes = get_image_bytes(st.session_state["xml_data"])
        response = "Here is your model: "
        message = st.chat_message("ai")
        message.write(response)
        message.image(image_bytes)
        st.session_state["history"].add_assistant_message(response)
    except KeyError:
        response = "Please upload a model to use the visualisation function."
        st.chat_message("ai").write(response)
        st.session_state["history"].add_assistant_message(response)

