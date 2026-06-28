from datetime import datetime
import json
from typing import Optional
from pydantic import BaseModel, Field

class Coverages(BaseModel):
    """
    A class representing a Coverage of an Commercial Insurance Policy/Contrcat.

    Attributes:
        name: Name of the coverage (e.g. ).
        coverage_amount: Amount of the coverage.
        coverage_currency: Currency of the coverage (e.g. "USD", "GBP").
    """
    name: Optional[str] = Field(
        description='Name of the Coverage (e.g. Fire, Stock, Buildings etc.)'
    )
    coverage_amount: Optional[float] = Field(
        description='Total Insured Value of the coverage term referring to the sum of the full replacement cost value of the insured''s covered'
    )
    coverage_currency: Optional[str] = Field(
        description='Currency of coverage (e.g. "USD", "GBP")' 
    )
    
    def toJSON(self):
        return json.dumps(
            self,
            default=lambda o: o.__dict__, 
            sort_keys=True,
            indent=4)
    