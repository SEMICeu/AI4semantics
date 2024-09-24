import json
from io import BytesIO
import streamlit as st
from pyld import jsonld

# Import JSON-LD data
def import_json_ld():
    bytes_data = BytesIO(st.session_state["uploaded_file_json"].read())
    json_ld_data = bytes_data.getvalue().decode('utf-8')
    with open('json_context.json', 'w') as f:
        f.write(json.dumps(json_ld_data))
    return json_ld_data