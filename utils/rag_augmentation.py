from openai import AzureOpenAI
import openai
import os
import requests

from dotenv import load_dotenv


def _initialize_client():
    KEY = "381001efce9a4f468afacd97aba385c4"
    ENDPOINT = "https://lucasaiservices.openai.azure.com/"
    DEPLOYMENT = "gpt-35-turbo"

    client = AzureOpenAI(
        api_key=KEY,
        api_version="2023-12-01-preview",
        base_url=f"{ENDPOINT}/openai/deployments/{DEPLOYMENT}/extensions",
    )
    
    return client


# Add the text embedding RAG middleware to the OpenAI session used to retrieve LLM responses
def _setup_byod(deployment_id: str) -> None:
    class BringYourOwnDataAdapter(requests.adapters.HTTPAdapter):

        def send(self, request, **kwargs):
            request.url = f"{openai.api_base}/openai/deployments/{deployment_id}/extensions/chat/completions?api-version={openai.api_version}"
            return super().send(request, **kwargs)

    session = requests.Session()

    # Mount a custom adapter which will use the extensions endpoint for any call using the given `deployment_id`
    session.mount(
        prefix=f"{openai.api_base}/openai/deployments/{deployment_id}",
        adapter=BringYourOwnDataAdapter()
    )

    openai.requestssession = session



def fetch_response(prompt_text):
    client = _initialize_client()
    load_dotenv()

    # On Your Data Settings
    DATASOURCE_TYPE = os.environ.get("DATASOURCE_TYPE", "AzureCognitiveSearch")
    SEARCH_TOP_K = os.environ.get("SEARCH_TOP_K", 5)
    SEARCH_STRICTNESS = os.environ.get("SEARCH_STRICTNESS", 3)
    SEARCH_ENABLE_IN_DOMAIN = os.environ.get("SEARCH_ENABLE_IN_DOMAIN", "true")

    # ACS Integration Settings
    AZURE_SEARCH_SERVICE = os.environ.get("AZURE_SEARCH_SERVICE")
    AZURE_SEARCH_INDEX = os.environ.get("AZURE_SEARCH_INDEX")
    AZURE_SEARCH_KEY = os.environ.get("AZURE_SEARCH_KEY", None)
    AZURE_SEARCH_USE_SEMANTIC_SEARCH = os.environ.get("AZURE_SEARCH_USE_SEMANTIC_SEARCH", "false")
    AZURE_SEARCH_SEMANTIC_SEARCH_CONFIG = os.environ.get("AZURE_SEARCH_SEMANTIC_SEARCH_CONFIG", "default")
    AZURE_SEARCH_TOP_K = os.environ.get("AZURE_SEARCH_TOP_K", SEARCH_TOP_K)
    AZURE_SEARCH_ENABLE_IN_DOMAIN = os.environ.get("AZURE_SEARCH_ENABLE_IN_DOMAIN", SEARCH_ENABLE_IN_DOMAIN)
    AZURE_SEARCH_QUERY_TYPE = os.environ.get("AZURE_SEARCH_QUERY_TYPE")
    AZURE_SEARCH_STRICTNESS = os.environ.get("AZURE_SEARCH_STRICTNESS", SEARCH_STRICTNESS)

    if AZURE_SEARCH_QUERY_TYPE:
        query_type = AZURE_SEARCH_QUERY_TYPE
    elif AZURE_SEARCH_USE_SEMANTIC_SEARCH.lower() == "true" and AZURE_SEARCH_SEMANTIC_SEARCH_CONFIG:
        query_type = "semantic"

    AZURE_OPENAI_SYSTEM_MESSAGE = os.environ.get("AZURE_OPENAI_SYSTEM_MESSAGE", "You are an AI assistant that helps people find information.")

    openai.api_type = "azure"
    openai.api_version = os.environ.get("OPENAI_API_VERSION")

    # Azure OpenAI setup
    openai.api_base = os.environ.get("AZURE_OPENAI_ENDPOINT")
    openai.api_key = os.environ.get("AZURE_OPENAI_API_KEY") 
    deployment_id = "gpt-35-turbo"

    # Azure AI Search setup
    search_endpoint = os.environ.get("AZURE_SEARCH_SERVICE_ENDPOINT")
    search_key = os.environ.get("AZURE_SEARCH_ADMIN_KEY")
    search_index_name = os.environ.get("AZURE_SEARCH_INDEX_NAME") 
    document_library = "https://<storage account name>.blob.core.windows.net/<storage account container>"
    
    _setup_byod(deployment_id)
    
    completion = client.chat.completions.create(
        model='gpt-35-turbo',
        messages=prompt_text,
        extra_body={
            "dataSources": [ 
                {
                    "type": "AzureCognitiveSearch",
                    "parameters": {
                        "endpoint": search_endpoint,
                        "key": search_key,
                        "indexName": search_index_name,
                        "fieldsMapping": {
                            "contentFields": ["Content", "Keyword", "Properties"],
                            "titleField": "Title",
                            "urlField": "uri",
                            "filepathField": None,
                            "vectorFields": []
                        },
                    "inScope": True if AZURE_SEARCH_ENABLE_IN_DOMAIN.lower() == "true" else False,
                    "topNDocuments": int(AZURE_SEARCH_TOP_K) if AZURE_SEARCH_TOP_K else int(SEARCH_TOP_K),
                    "queryType": query_type,
                    "semanticConfiguration": AZURE_SEARCH_SEMANTIC_SEARCH_CONFIG if AZURE_SEARCH_SEMANTIC_SEARCH_CONFIG else "",
                    "roleInformation": AZURE_OPENAI_SYSTEM_MESSAGE,
                    "strictness": int(AZURE_SEARCH_STRICTNESS) if AZURE_SEARCH_STRICTNESS else int(SEARCH_STRICTNESS)
                    }
                }
            ]
        },
        temperature=0,
        top_p=1,
        max_tokens=800,
        stop=None,
        stream=False
        )
    from pprint import pprint
    import json
    for c in json.loads(completion.choices[0].message.context["messages"][0]["content"])["citations"]:
        pprint(c)
    return completion.choices[0].message.content