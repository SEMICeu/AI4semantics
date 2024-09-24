import semantic_kernel as sk


def initialize_kernel():
    from semantic_kernel.connectors.ai.open_ai import AzureChatCompletion
    
    kernel = sk.Kernel()
    
    deployment, api_key, endpoint = sk.azure_openai_settings_from_dot_env()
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

