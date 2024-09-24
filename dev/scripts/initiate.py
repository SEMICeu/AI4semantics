from utils.openai_gpt_api import initiate_client
from utils.document_handling import get_input_file

def initiate(endpoint, input_file):
    client = initiate_client(endpoint)
    doc = get_input_file(input_file)
    return client, doc
