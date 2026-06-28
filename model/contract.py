from datetime import datetime
import json
from typing import Optional
from pydantic import BaseModel, Field
from model.coverages import Coverages

class Contract(BaseModel):    
    """
    A class representing a commercial insurance quote.

    Attributes:
        - **Insured Company Details**:
        - Insured Name (this is the company that is being insured or re-insured)
        - Insured Address
        - Re-Insured Name (this is the company that is being insured or re-insured)
        - Re-Insured Address

        - **Insurance Policy Details**:
        - Type of Insurance (e.g., Marine, Aviation, Property, Cyber, Terrorism)
        - New or Renewal (e.g. 'New' contract/policy or 'Renewal' contract/policy)
        - Inception Date (start date of the contract/policy, format to YYYY-MM-DD format)
        - Expiry Date (end date of the contract/policy, format to YYYY-MM-DD format)
        - Premium Amount (premium abount to be for the contract/policy)
        - Premium Currency (e.g. "USD", "GBP")
        - Limit Amount (limit of the insurenace contract/policy)
        - Limit Currency (limit of the insurenace contract/policy)

        - **Broker Details**:
        - Broker Name
        - Reference Number (Unique Market Reference also referred as UMR)
        - Contact Person Name
        - Contact Email
        - Phone Number
    """
    risk_description: Optional[str] = Field(
        description='Description of the commercial insurance risk'
    )
    insured_name: Optional[str] = Field(
        description='Insured Name (this is the name company/organisation that is being insured)'
    )
    insured_address: Optional[str] = Field(
        description='Insured Address'
    )
    insured_domicile: Optional[str] = Field(
        description='Domicile of Insured (e.g. United Kingdom, United States)'
    )
    reinsured_name: Optional[str] = Field(
        description='ReInsured Name (this is the name company/organisation that is being reinsured)'
    )
    reinsured_address: Optional[str] = Field(
        description='Reinsured Address'
    )
    reinsured_domicile: Optional[str] = Field(
        description='Domicile of Reinsured (e.g. United Kingdom, United States)'
    )
    class_of_business: Optional[str] = Field(
        description='Type of Insurance (e.g., Marine, Aviation, Property, Cyber, Terrorism)'
    )
    new_renewal: Optional[str] = Field(
        description='New or Renewal (e.g. "New" policy or "Renewal" policy)'
    )
    inception_date: Optional[str] = Field(
        description='Inception Date (start date of the insurance or reinsurance contract, format to YYYY-MM-DD format, if there is no date it is current date)'
    )
    expiry_date: Optional[str] = Field(
        description='Expiry Date (end date of the insurance or reinsurance contract, format to YYYY-MM-DD format, if there is no date it is 365 days from Inception Date)'
    )
    premium_amount: Optional[float] = Field(
        description='Premium Amount (premium abount to be paid by the insured)'
    )
    premium_currency: Optional[str] = Field(
        description='Premium currency (e.g. "USD", "GBP")'
    )
    limit_amount: Optional[float] = Field(
        description='Limit Amount (limit of the insurance or reinsurance contract)'
    )
    limit_currency: Optional[str] = Field(
        description='Limit currency (e.g. "USD", "GBP")'
    )
    broker_name: Optional[str] = Field(
        description='Name of the Broker Company'
    )
    broker_contact: Optional[str] = Field(
        description='Name of the Broker Contact'
    )
    broker_contact_email: Optional[str] = Field(
        description='Email address of the  Broker Contact'
    )
    broker_location: Optional[str] = Field(
        description='Country of the Broker'
    )
    insurance_type: Optional[str] = Field(
        description='Insurance Type ("Direct" or "Indirect", if no data given default to "Direct")'
    )
    underwriter_name: Optional[str] = Field(
        description='Name of the Underwriter (i.e. the person who forwarded the latest email, it is diffrent from the broker contact)'
    )
    underwriter_email: Optional[str] = Field(
        description='Email of the Underwriter (i.e. the person who forwarded the latest email, it is diffrent from the broker contact)'
    )
    prev_policy_refernce: Optional[str] = Field(
        description='Reference number of the policy (usually added for a Renewal)'
    )
    percentage_or_whole: Optional[str] = Field(
        description='"Percentage" or "Whole" of the order (if 100 percant it is "Whole" otherwise it is "Percentage")'
    )
    percentage_of_order: Optional[float] = Field(
        description='In case the percentage_or_whole is Percentage, then what percentage of the order '
    )
    broker_ref: Optional[str] = Field(
        description='Reference Number (Unique Market Reference also referred as UMR)'
    )
    umr: Optional[str] = Field(
        description='UMR: Unique Market Reference. The primary reference created by Brokers and used by the Market to identify a contract (mostly it is broker reference and usually starts with U or B) '
    )
    excess_amount: Optional[float] = Field(
        description='the portion of a claim you agree to pay yourself before your insurance provider covers the rest. It''s often a pre-agreed amount specified in your policy and can be thought of as a deductible'
    )
    excess_currency: Optional[str] = Field(
        description='Currency of excess amount (e.g. "USD", "GBP")'
    )
    tiv: Optional[float] = Field(
        description='Total Insured Value of the insurance term referring to the sum of the full replacement cost value of the insured''s covered'
    )
    tiv_currency: Optional[str] = Field(
        description='Currency of Total Insured Value (e.g. "USD", "GBP")' 
    )
    brokerage_pct: Optional[float] = Field(
        description='The commission % that is payable to a broker for placing an insurance or reinsurance contract with an insurer or a reinsurer. (e.g. 10)' 
    )
    coverages: Optional[list[Coverages]] = Field(
        description='List of Coverages in the Contract/Policy'
    )
    year_of_account: Optional[int] = Field(
        description='The year in which an insurance or reinsurance contract that is underwritten by a syndicate is allocated for accounting purposes'
    )
    
    
    def toJSON(self):   
        return json.dumps(
            self,
            default=lambda o: o.__dict__, 
            sort_keys=True)
        
