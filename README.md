# Document Intelligence Service

An Azure native service that takes in a document: a contract, an order confirmation, an email, an insurance quote, almost anything in PDF or image form, and turns it into clean, structured JSON. No manual data entry, no brittle regex, no template matching rules that break the moment a vendor changes their invoice layout.

The short version of how it works: **Azure AI Document Intelligence** reads the document and pulls out its raw text and layout, then **Azure OpenAI** reads that text and maps it onto whatever schema you define, and **Azure Cosmos DB** keeps track of the job and stores the result. Everything runs as a serverless **Azure Function App**, so there's no server to manage and it scales on its own.


---


## Architecture at a glance

```
                ┌──────────────┐
   1. Upload    │              │
  ────────────► │ Azure        │
   PDF/Image    │ Function App │  (HTTP trigger, Python)
                │ (v2/document)│
                └──────┬───────┘
                       │  generates a GUID, saves a
                       │  "PROCESSING" record, kicks off
                       │  extraction in the background,
                       │  and immediately responds
                       ▼
                ┌──────────────┐
                │ Azure Cosmos │◄──────────────┐
                │      DB      │               │
                └──────────────┘               │
                       ▲                       │
   2. Background       │                       │
      extraction        │                       │
                       │                       │
        ┌──────────────┴──────┐      ┌─────────┴────────┐
        │ Azure AI Document    │      │   Azure OpenAI    │
        │ Intelligence         │─────►│  (GPT-4.1 mini)   │
        │ (OCR + layout read)  │      │ structured-output │
        └──────────────────────┘      │   extraction      │
                                       └────────────────────┘
                       │
                       ▼
              Result written back to
              Cosmos DB as "PROCESSED"

                ┌──────────────┐
   3. Poll      │ Azure        │
  ────────────► │ Function App │  returns the stored
   GET /extract │ (v2/extract) │  status + extracted JSON
                └──────────────┘
```

It's a fire-and-poll pattern: you upload a document and get a job ID back right away, the heavy lifting (OCR + LLM extraction) happens asynchronously, and you poll a second endpoint with that ID to get the result once it's ready.

## Tech stack

| Layer | Technology |
|---|---|
| Compute | Azure Functions (Python, HTTP-triggered, Flex Consumption plan) |
| Document OCR / layout extraction | Azure AI Document Intelligence (Form Recognizer SDK) |
| Structured data extraction | Azure OpenAI Service (GPT-4.1 mini) |
| Database | Azure Cosmos DB (NoSQL API) |
| Schema/validation layer | Pydantic (dynamic model generation) |
| CI/CD | Azure DevOps Pipelines |
| Language | Python 3.11 (also tested against 3.13/3.14) |
| Local dev tooling | Azure Functions Core Tools, VS Code Azure Functions extension |

Key Python packages: `azure-functions`, `azure-ai-formrecognizer`, `azure-ai-documentintelligence`, `azure-cosmos`, `openai`, `pydantic`.

## Azure services used

**Azure Functions** 
**Azure AI Document Intelligence** 
**Azure OpenAI Service** 
**Azure Cosmos DB**
**Azure DevOps Pipelines** 

## Models used

- **Azure AI Document Intelligence — `prebuilt-layout`**
- **Azure OpenAI — GPT-4.1 mini**:

## How a request flows through the system

**Step 1 — Upload (`POST /v2/document`)**

1. A client sends a `multipart/form-data` request with a `file` field (the document) and a `model` field (which extraction schema to use, e.g. `contract`).
2. The function generates a unique ID (GUID) for the job.
3. It looks up the requested model definition from the Cosmos DB `models` container and dynamically builds a matching Pydantic schema from it.
4. It writes a record to Cosmos DB with status `PROCESSING`.
5. It kicks off the actual extraction work as a background task and **immediately returns** the job ID and status to the caller — the caller doesn't wait around for the OCR + LLM step to finish.

**Step 2 — Background extraction (not exposed as an endpoint, runs internally)**

1. The document bytes are sent to Azure AI Document Intelligence, which OCRs the file and returns its text/layout content.
2. That content, along with the system prompt and the dynamically-built schema, is sent to the Azure OpenAI deployment.
3. The model's structured response is parsed into the schema object and serialized to JSON.
4. The Cosmos DB record is updated to status `PROCESSED` with the result attached (or marked as failed, with the error captured, if anything goes wrong along the way).

**Step 3 — Poll for the result (`GET /v2/extract/{guid}`)**

1. The client calls this endpoint with the job ID it got back in Step 1.
2. The function reads the corresponding record from Cosmos DB and returns its current status and, once processing has finished, the extracted data.

## API endpoints

Both endpoints are HTTP-triggered Azure Functions, secured at the **function key** auth level (i.e. each call needs a `?code=<function-key>` query parameter or an `x-functions-key` header — there's no anonymous access).



```

## Project structure

```
Document_Intelligence/
├── function_app.py            # The two HTTP-triggered Azure Functions (entry point)
├── host.json                  # Azure Functions host configuration
├── local.settings.json        # Local app settings / connection strings (not deployed)
├── requirements.txt           # Python dependencies
├── azure-pipelines.yml        # Azure DevOps CI/CD pipeline definition
├── common/
│   └── prompts.py             # System & user prompts for the insurance-contract use case
├── model/
│   ├── contract.py            # Hand-written Pydantic schema: commercial insurance contract
│   ├── coverages.py           # Nested schema: individual coverage line items
│   └── model_loader.py        # Builds Pydantic models dynamically from a JSON definition
├── order_confirmation_ORD98231.pdf   # Sample test document (e-commerce order, not insurance)
└── Sequence Diagram.docx      # Sequence diagrams + step-by-step Azure deployment walkthrough
```

