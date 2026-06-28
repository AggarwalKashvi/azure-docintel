
import json
from typing import Optional, List, Dict, Any
from pydantic import BaseModel, create_model, Field

def map_type(type_str: str):
    """Map string type to Python type hint."""
    mapping = {
        "str": Optional[str],
        "int": Optional[int],
        "float": Optional[float],
        "bool": Optional[bool],
        "date": Optional[str],
        "list": Optional[List[Any]],
        "dict": Optional[Dict[str, Any]],
        "any": Optional[Any]
    }
    return mapping.get(type_str.lower(), Optional[Any])


def build_model_from_dict(structure: Dict[str, Any], model_name: str) -> BaseModel:
    """Recursively build a Pydantic model from dictionary structure."""
    fields = {}
    for field_name, field_info in structure.items():
        field_type = field_info.get("type", "any")
        description = field_info.get("description", "")
        nested = field_info.get("object", None)
        items = field_info.get("items", None)

        if nested:
            nested_model = build_model_from_dict(nested, field_name.capitalize())
            fields[field_name] = (Optional[nested_model], Field(description=description))
        elif field_type == "list" and items:
            item_type = map_type(items.get("type", "any"))
            fields[field_name] = (Optional[List[item_type]], Field(description=description))
        elif field_type == "dict" and items:
            if isinstance(items, dict):
                value_type = map_type(items.get("type", "any"))
                fields[field_name] = (Optional[Dict[str, value_type]], Field(description=description))
            elif items is False and nested:
                nested_model = build_model_from_dict(nested, field_name.capitalize())
                fields[field_name] = (Optional[nested_model], Field(description=description))
            else:
                # Default behavior when items is missing or True
                fields[field_name] = (Optional[Dict[str, Any]], Field(description=description))
        else:
            fields[field_name] = (map_type(field_type), Field(description=description))


    model = create_model(model_name, **fields)

    # Add toJSON method for Pydantic v2
    def toJSON(self):
        from json import dumps
        return dumps(self.model_dump(), indent=4)


    setattr(model, "toJSON", toJSON)

    return model



def initialize_model(model_structure: Dict[str, Any]) -> BaseModel:
    """Initialize model using req['extraction_model'] or fallback to default."""
    model_name = model_structure.get("model_name")
    data_structure = model_structure.get("data", {})
    return build_model_from_dict(data_structure, model_name)

def toJSON(model_instance: BaseModel) -> str:
    """Convert Pydantic model instance to JSON string."""
    return model_instance.json(indent=4)

