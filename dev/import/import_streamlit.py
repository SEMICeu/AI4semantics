import streamlit as st

import os
import sys  
sys.path.append('./')
import semantic_kernel as sk
from io import BytesIO
import asyncio
from semantic_kernel.contents.chat_history import ChatHistory

from ast import literal_eval
from scripts.sk_setup import initialize_kernel


# Setting up environment variables
os.environ["OPENAI_API_VERSION"] = "2023-12-01-preview"
os.environ["AZURE_OPENAI_ENDPOINT"] = st.secrets["ENDPOINT"]
os.environ["AZURE_OPENAI_API_KEY"] = st.secrets["KEY"]

input_received = False

label = "Upload an XML document"
uploaded_file = st.file_uploader(label, type="xml", accept_multiple_files=False, help="Upload your XML export from EA")#, on_change=None, args=None, kwargs=None, *, disabled=False, label_visibility="visible")
st.session_state["uploaded_file"] = uploaded_file

# intitialize kernel
kernel = initialize_kernel()

st.title("Model Bot")

if "history" not in st.session_state:
    st.session_state["history"] = ChatHistory()
    message = "Hello there! Upload a document!"
    st.session_state["history"].add_assistant_message(message)
    
    
# Display existing messages in the Streamlit interface
for msg in st.session_state.history:
    if str(msg.role) == "ChatRole.USER":
        st.chat_message("human").write(msg.content)
    elif str(msg.role) == "ChatRole.ASSISTANT":
        st.chat_message("ai").write(msg.content)

def get_xml_data(tree):
    root = tree.getroot()
    
    elements = []
    for elem in root[2][0].iter('element'):
        element_dict = {}
        element_dict["name"] = elem.get('name')
        element_dict["type"] = elem.get('{http://schema.omg.org/spec/XMI/2.1}type')

        tags = []
        for tag in elem.find('tags').findall('tag'):
            tag_dict = {}
            tag_dict["name"] = tag.get('name')
            tag_dict["value"] = tag.get('value')
            tags.append(tag_dict)
        element_dict['tags']= tags

        elements.append(element_dict)
    
    return elements


async def main():
    st.chat_message("human").write(user_input)
    st.session_state["history"].add_user_message(user_input)
    
    import xml.etree.ElementTree as ET
    # Parse the XML file
    xml_data = BytesIO(st.session_state["uploaded_file"].read())  
    tree = ET.parse(xml_data)
    xml_data = str(get_xml_data(tree))
    
    
    # load in all functions
    plugins_directory = "./plugins"

    function_list = kernel.import_plugin_from_prompt_directory(plugins_directory, "ChatPlugin")
    chat_function = function_list["ChatWithXML"]
    
    response = str(await kernel.invoke(chat_function, sk.KernelArguments(input=user_input, model=xml_data)))
    st.chat_message("ai").write(response)
    st.session_state["history"].add_assistant_message(response)
    
    
    


# Handle new user input
if user_input := st.chat_input():
    asyncio.run(main())
    