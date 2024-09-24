import requests
from semantic_kernel.functions.kernel_function_decorator import kernel_function
import json
from typing_extensions import Annotated

class WebSearchPlugin:
    def __init__(self):
        self.api_endpoint = "https://api.tavily.com/search"
        self.api_key = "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"

    @kernel_function(
        description="Takes a search query and returns a string of public web search results",
        name="QueryToResults",
    )
    def query_to_results(
        self, 
        input: Annotated[str, "Search query indicating what the user is looking for. This must be shorter than 400 characters"],
        ) -> Annotated[str, "The output is a json string of the search results"]:
        # The API endpoint URL
        try:
            url = self.api_endpoint

            print("Tavily input: " + input)
            
            input = input[:399]

            # The body of the POST request
            payload = {
                "api_key": self.api_key,
                "query": input,
                "search_depth": "basic",
                "include_answer": True,
                "include_images": False,
                "include_raw_content": False,
                "max_results": 3,
                "include_domains": [],
                "exclude_domains": []
            }
            # Headers to specify that the payload is in JSON format
            headers = {'Content-Type': 'application/json'}

            response = requests.post(url, data=json.dumps(payload), headers=headers)

            search_results = [
                {
                    "title":response.json()["results"][0]["title"],
                    "url":response.json()["results"][0]["url"],
                    "content":response.json()["results"][0]["content"]
                },
                {
                    "title":response.json()["results"][1]["title"],
                    "url":response.json()["results"][1]["url"],
                    "content":response.json()["results"][1]["content"]
                },
                {
                    "title":response.json()["results"][2]["title"],
                    "url":response.json()["results"][2]["url"],
                    "content":response.json()["results"][2]["content"]
                },
            ]

            def format(doc: dict):
                return f"""Search result:\n\n\nTitle: {doc['Title']} \nContent: {doc['Content']}\nSource: {doc['Source']}"""

            context = []
            for result in search_results:
                context.append({
                    "Title": result["title"],
                    "Source": result["url"],
                    "Content": result["content"],
                })
            context_str = "\n\n".join([format(c) for c in context])
            return context_str
        except Exception as e:
            print(f"Tavily Search Error: {e}")
            return ""
    