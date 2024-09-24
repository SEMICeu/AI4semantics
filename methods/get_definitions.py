from api_calls.search_api_call import search_index
from api_calls.rag_api_call import fetch_response


def _extract_definitions(results):
    return [{
        "link": results["value"][0]["Title"],
        "definition": results["value"][0]["Content"]
    },{
        "link": results["value"][1]["Title"],
        "definition": results["value"][1]["Content"]
    },{
        "link": results["value"][2]["Title"],
        "definition": results["value"][2]["Content"]
    },{
        "link": results["value"][3]["Title"],
        "definition": results["value"][3]["Content"]
    },{
        "link": results["value"][4]["Title"],
        "definition": results["value"][4]["Content"]
    }]
    

def _get_definition_query(user_input):
    system_message = """You are a robot that tries to find out what the right query is to use in a search engine. Use spaces to denote different words in a name.
    Following rules should be observed:
    British English is the lingua franca in the model.
    DO NOT MESH DIFFERENT WORDS TOGETHER
    USE SPACES TO DENOTE DIFFERENT WORDS IN A NAME
    DO NOT USE ANY CASING
    Avoid acronyms and abbreviations in concept names
    Classes are names with nouns and singular
    Relations and Properties use verbs at a present tense
    Use spaces to denote different words in a name
    DO NOT RESPOND WITH ANYTHING OTHER THAN A CLASS NAME."""
    assistant_message = """EXAMPLES:
    input:
    geef me een definitie voor GeregistreerdeOrganisatie
    output:
    geregistreerde organisatie
    
    input:
    ik wil een definitie voor PublicatieExpressie
    output:
    publicatie expressie
    
    input:
    medicalHistory
    output:
    medical history
    
    END EXAMPLE
    """
    user_message = user_input
    query = fetch_response(system_message=system_message, user_message=user_message, assistant_message=assistant_message, rag=False)
    return query

def _generate_definition(user_input):
    system_message = """You are a robot that generates definitions for UML classes. Try to create a definition for a UML class based on the query you received. Follow the following rules when you do this:
        In practice, different styles of defining concepts can be noticed across a range of semantic data specifications.
        The SEMIC Principles for creating good definitions [semic-defs] are a basis for writing definitions. They are based on advice found in the literature and are the following:
        Be concise but complete,
        Avoid over-generalisations. Adapt and contextualise the definition to the surrounding/connected concepts.
        Make sure that every concept that occurs in the model is directly (or indirectly) defined
        Describe only one term
        Structure the definition in a standardised way:
        Use the singular form to phrase the definition
        State what the term is, and don’t enumerate what it is NOT (no negative definition)
        Use only commonly understood abbreviations
        Use similar terminology for related definitions
        Don’t use circular definitions, i.e. the term defined should not be part of the definition,
        Don’t add secondary information such as additional explanation, scoping, examples, etc. these are to be documented in usage notes.
        Form the definition in one or more sentences that start with a capital letter and end with a period.
        Do not start a definition with a repetition of the name of the concept.
        Use plain ASCII
        Do not speak of how it is used or by who.
        DO NOT RESPOND WITH ANTHING OTHER THAN A DEFINITION."""
    generated_definition = fetch_response(system_message=system_message, user_message=user_input, rag=False)
    return generated_definition

def get_definitions(user_input):
    # generate definition
    generated_definition = _generate_definition(user_input)
    
    # search for definitions
    query = _get_definition_query(user_input)
    results = search_index(query)
    found_definitions = _extract_definitions(results)
    return generated_definition, found_definitions
