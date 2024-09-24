import os
from openai import AzureOpenAI


def _initialize_client(model, rag_extension=False):
    KEY = "381001efce9a4f468afacd97aba385c4"
    ENDPOINT = "https://lucasaiservices.openai.azure.com/"
    DEPLOYMENT = model
    
    if rag_extension:
        base_url = f"{ENDPOINT}/openai/deployments/{DEPLOYMENT}/extensions"
    else:
        base_url = f"{ENDPOINT}/openai/deployments/{DEPLOYMENT}"
    
    client = AzureOpenAI(
            api_key=KEY,
            api_version="2023-12-01-preview",
            base_url=base_url,
        )
    
    return client


def _make_prompt(system_message, user_message, assistant_message):
    prompt = [
        {
            "role": "system",
            "content": system_message
        },
        {
            "role": "user",
            "content": user_message
        }
    ]
    if assistant_message:
        prompt.append(
            {
                "role": "assistant",
                "content": assistant_message
            }
        )
    
    return prompt


def _call_regular_api(client, model, prompt):
    completion = client.chat.completions.create(
        model=model,
        messages=prompt,
        temperature=0,
        top_p=1,
        max_tokens=800,
        stop=None,
        stream=False
        )
    
    return completion.choices[0].message.content


def _call_rag_api(client, model, prompt):
    search_endpoint = os.environ.get("AZURE_SEARCH_SERVICE_ENDPOINT")
    search_key = os.environ.get("AZURE_SEARCH_ADMIN_KEY")
    search_index_name = os.environ.get("AZURE_SEARCH_INDEX_NAME")
    
    completion = client.chat.completions.create(
        model=model,
        messages=prompt,
        extra_body={
            "dataSources": [ 
                {
                    "type": "AzureCognitiveSearch",
                    "parameters": {
                        "endpoint": search_endpoint,
                        "key": search_key,
                        "indexName": search_index_name,
                        "fieldsMapping": {
                            "contentFields": ["content"],
                            "titleField": "file_name",
                            "urlField": None,
                            "filepathField": None,
                            "vectorFields": ["content_vector"]
                        },
                    "inScope": True,
                    "topNDocuments": 5,
                    "queryType": "semantic",
                    "semanticConfiguration": "my-semantic-config",
                    "roleInformation": prompt[0]["content"],
                    "strictness": 3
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
    
    #from pprint import pprint
    #pprint(completion)
    return completion.choices[0].message.content


def fetch_response(system_message, user_message, assistant_message=None, rag=True, model="gpt-4-2"):
    if rag:
        rag_client = _initialize_client(model, rag_extension=True)
        prompt = _make_prompt(system_message, user_message, assistant_message)
        response = _call_rag_api(rag_client, model, prompt)
    else:
        client = _initialize_client(model, rag_extension=False)
        prompt = _make_prompt(system_message, user_message, assistant_message)
        response = _call_regular_api(client, model, prompt)
    return response
