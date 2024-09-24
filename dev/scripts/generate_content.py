import json
import semantic_kernel as sk

from utils.tavily_search import get_search_results
from utils.openai_gpt_api import make_messages, make_function_descriptions, gpt_text_call, gpt_function_input_call, gpt_function_output_call


async def _get_text(kernel, prompt, outline):
    # TO DO: add system message with outline to give the necessary context# load in all functions
    plugins_directory = "./plugins"
    
    create_query_function = kernel.import_plugin_from_prompt_directory(plugins_directory, "WebSearchPlugin")["CreateQuery"]
    query = str(await kernel.invoke(create_query_function, sk.KernelArguments(input=prompt, outline=outline)))
    
    public_search_function = kernel.import_native_plugin_from_directory(plugins_directory+"/WebSearchPlugin", "PublicSearch")["QueryToResults"]
    search_results = str(await kernel.invoke(public_search_function, sk.KernelArguments(input=query)))
    
    write_section_function = kernel.import_plugin_from_prompt_directory(plugins_directory, "WriterPlugin")["WriteSection"]
    
    if len(str(search_results)) > 16000:
        search_results = str(search_results[:16000])
    text = str(await kernel.invoke(write_section_function, sk.KernelArguments(input=prompt, searchResults=search_results)))
    
    return text


### Process each chapter
async def fill_in_outline(kernel, section, outline): # recursieve functie die doorheen prompts gaat en telkens de prompts naar tekst omzet
    title = section["title"]
    
    content=[]
    for prompt in section["prompts"]:
        content.append(await _get_text(kernel, prompt, outline))
    
    sections=[]
    for subsection in section["sections"]:
        sections.append(await fill_in_outline(kernel, subsection, outline))
    
    return {"title":title, "content":content, "sections":sections}

