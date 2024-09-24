import semantic_kernel as sk


def initialize_kernel(model="gpt-35-turbo"):
    from semantic_kernel.connectors.ai.open_ai import AzureChatCompletion
    
    kernel = sk.Kernel()
    
    #deployment, api_key, endpoint = sk.azure_openai_settings_from_dot_env()
    if model == "gpt-4-32k":
        deployment = "gpt-4-32k"
        endpoint = "https://lucasaiservices.openai.azure.com/openai/deployments/gpt-4-32k/chat/completions?api-version=2023-03-15-preview"
    else:
        deployment = "gpt-35-turbo"
        endpoint = "https://lucasaiservices.openai.azure.com/openai/deployments/gpt-35-turbo/chat/completions?api-version=2024-02-15-preview"
    
    api_key = "381001efce9a4f468afacd97aba385c4"
    service_id = "default"
    kernel.add_service(
        AzureChatCompletion(service_id=service_id, deployment_name=deployment, endpoint=endpoint, api_key=api_key),
    )
    return kernel


def add_chat_plugin(kernel):
    plugins_directory = "./plugins"

    chat_functions = kernel.import_plugin_from_prompt_directory(plugins_directory, "ChatPlugin")

    chat = chat_functions["Chat"]
    
    return chat
    

def add_brainstorm_plugin(kernel):
    plugins_directory = "./plugins"

    function_list = kernel.import_plugin_from_prompt_directory(plugins_directory, "OutlinePlugin")

    f = function_list["BrainstormOutline"]
    
    return f


def add_search_plugin(kernel):
    plugins_directory = "./plugins/ResearchPlugin"

    function_list = kernel.import_native_plugin_from_directory(plugins_directory, "Websearch")

    f = function_list["QueryToResults"]
    
    return f


def add_outline_plugin(kernel):
    plugins_directory = "./plugins"
    
    function_list = kernel.import_plugin_from_prompt_directory(plugins_directory, "OutlinePlugin")
    
    f = function_list["OutlineJson"]
    
    return f

