import json

### create outline
def get_prompts():
    # TO DO: have it start from a simple user query bv. Give a general overview of the pharma industry for a potential investor
    outline_path = 'prompts_sample.json'
    with open(outline_path, 'r') as file:
        outline_draft = json.load(file)
    
    return outline_draft

