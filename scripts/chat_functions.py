from utils.chat_data_structure import shorten_json
from api_calls.rag_api_call import fetch_response
from methods.get_definitions import get_definitions


def chat_with_model_or_library(user_input, json_data, library=False):
    if json_data and library:
        chat_json = shorten_json(json_data)
        system_message = "You are an AI assistant that exists to support the user's UML questions, using his model and knowledge from the library."
        assistant_message = f"The user's UML model in JSON format:\n{chat_json}"
        user_message = f"The user's latest input:\n{user_input}"
        response = fetch_response(system_message=system_message, user_message=user_message, assistant_message=assistant_message, rag=True)
        
    elif library:
        system_message = "You are an AI assistant that exists to support the user's UML questions. Use knowledge from the library to respond."
        user_message = f"The user's latest input:\n{user_input}"
        response = fetch_response(system_message=system_message, user_message=user_message, assistant_message=assistant_message, rag=True)
        
    elif json_data:
        chat_json = shorten_json(json_data)
        system_message = "You are an AI assistant that exists to support the user's UML questions, using his model."
        assistant_message = f"The user's UML model in JSON format:\n{chat_json}"
        user_message = f"The user's latest input:\n{user_input}"
        response = fetch_response(system_message=system_message, user_message=user_message, assistant_message=assistant_message, rag=False)
    
    
    return response


#def chat_with_jsonld(json_ld_data, user_input):
#    return response

def create_definition(user_input):
    generated_definition, found_definitions = get_definitions(user_input)
    found_definitions_string = "".join([f"Result {i+1}:\nLink: {found_definitions[i]['link']}\nContent: {found_definitions[i]['definition']}\n\n" for i in range(min(5, len(found_definitions)))])
    result_string = f"\n\nI have found the following definitions for you:\n\n{found_definitions_string} \n\nAnd I have generated the following definition for you:\n\n{generated_definition}"
    
    return result_string