

system_prompt = {
    "role": "system",
    "content": "You are an AI assistant that extracts data from documents and returns them as structured JSON objects. Do not return as a code block.",
}

user_prompt = {
    "role": "user",
    "content": f"""Extract key details from an email sent by insurance brokers, which will be used to create an commercial insurance quote.

        Identify and extract the following details from the email content:

        - **Insured Company Details**:
        - Insured Name (this is the company that is being insured or re-insured)
        - Insured Address
        - Re-Insured Name (this is the company that is being insured or re-insured)
        - Re-Insured Address

        - **Insurance Policy Details**:
        - Type of Insurance (e.g., Marine, Aviation, Property, Cyber, Terrorism)
        - New or Renewal (e.g. 'New' policy or 'Renewal' policy)
        - Inception Date (start date of the contract/policy, format to YYYY-MM-DD format)
        - Expiry Date (end date of the contract/policy, format to YYYY-MM-DD format)
        - Premium Amount (premium abount to be paid by the insured)
        - Limit Amount (limit of the insurenace policy)

        - **Broker Details**:
        - Broker Name
        - Reference Number (Unique Market Reference also referred as UMR)
        - Contact Person Name
        - Contact Email
        - Phone Number


        # Steps

        1. Carefully read through the email provided.
        2. Identify each section listed above and extract relevant information. Use null if certain information is missing or unclear.
        3. Ensure extracted data is accurate and corresponds properly to specified sections.

        # Output Format

        The extracted information should be formatted as JSON:
        
        # Notes



        - If any required field is not explicitly mentioned in the email, use null as a placeholder.
        - Verify all extracted information is complete and where possible, validated against any obvious errors.""",
}