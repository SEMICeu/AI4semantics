import requests
from semantic_kernel.functions.kernel_function_decorator import kernel_function
import json
from typing_extensions import Annotated
import uuid

class AddAttributePlugin:
    def __init__(self):
        self.generated_package_id = "EAID_F32B34C3_243F_4839_832A_DC0511073115"
        #self.data_model = data_model

    @kernel_function(
        description="Adds an attribute to a UML class",
        name="AddAttribute",
    )
    def create_attribute(
        self, 
        #data_model: Annotated[dict, "The data model that needs to be extended with an additional class"],
        title: Annotated[str, "Title of the attribute to be added"],
        definition: Annotated[str, "Defintion of the attribute to be added"],
        usage_note: Annotated[str, "How this added attribute should be used"],
        )-> Annotated[dict, "The data model with a class added onto it"]:
        # The API endpoint URL
        def _generate_id():
            random_uuid = str(uuid.uuid4()).upper().replace('-', '_')  
            return f"EAID_{random_uuid}"   
        
        return {
            "name": title,
            "ID": _generate_id(),
            "type": "uml:Class",
            "package": self.generated_package_id, # maybe best to create "generated" package
            "tags": [
                {
                    "name": "definition",
                    "value": definition
                },
                {
                    "name": "label",
                    "value": title
                },
                {
                    "name": "usage_note",
                    "value": usage_note
                }
            ]
        }
