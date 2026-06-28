import azure.functions as func
import logging
import os
import uuid
import json
import datetime
from common.prompts import system_prompt, user_prompt
#from model.contract import Contract
from model.model_loader import initialize_model
from openai import AzureOpenAI
import asyncio
from azure.cosmos import CosmosClient, exceptions

from azure.core.credentials import AzureKeyCredential
from azure.ai.formrecognizer import DocumentAnalysisClient
logging.basicConfig(level=logging.INFO)
app = func.FunctionApp(http_auth_level=func.AuthLevel.FUNCTION)
document_intelligence_endpoint = os.getenv("document_intelligence_endpoint")
document_intelligence_key = os.getenv("document_intelligence_key")
document_intelligence_model = os.getenv("document_intelligence_model")

azureopenai_endpoint = os.getenv("azureopenai_endpoint")
azureopenai_api_version = os.getenv("azureopenai_api_version")
azureopenai_api_key = os.getenv("azureopenai_api_key")
azureopenai_azure_deployment = os.getenv("azureopenai_azure_deployment")
azureopenai_model = os.getenv("azureopenai_model")
default_extraction_model = os.getenv("default_extraction_model")

document_analysis_client  = DocumentAnalysisClient(
    endpoint=document_intelligence_endpoint, credential=AzureKeyCredential(document_intelligence_key)
)    

openai_client = AzureOpenAI(
    api_version=azureopenai_api_version,
    azure_endpoint=azureopenai_endpoint,
    api_key = azureopenai_api_key,
    azure_deployment = azureopenai_azure_deployment
)

cosmosdb_connection_string = os.getenv("cosmosdb_connection_string")
cosmosdb_database = os.getenv("cosmosdb_database")
cosmosdb_container = os.getenv("cosmosdb_container")
cosmosdb_model_container = os.getenv("cosmosdb_model_container")

cosmosdb_client = CosmosClient.from_connection_string(cosmosdb_connection_string)

print(cosmosdb_container)
        
@app.route(route="v2/document", auth_level=func.AuthLevel.FUNCTION)
async def document_v2(req: func.HttpRequest) -> func.HttpResponse:
    logging.info('Python HTTP trigger function processed a request.')
    database = cosmosdb_client.get_database_client(cosmosdb_database)
    container = database.get_container_client(cosmosdb_container)
    model_container = database.get_container_client(cosmosdb_model_container)
    print(model_container)
    guid = uuid.uuid4()
    try: 
        model = req.form.get("extraction_model", default_extraction_model) 
        model_struct = model_container.read_item(item=str(model), partition_key=str(model))
        model_def = initialize_model(model_struct)

        for input_file in req.files.values():
            filename = input_file.filename
            content = input_file.stream.read()
            logging.debug('Filename : %s' %filename)

        item = {
            "id":str(guid),
            "guid":str(guid),
            "messageId":str(guid),
            "success":True,
            "model":model,
            "status_code":200,
            "error_message":"",
            "fileName":filename,
            "status":"PROCESSING",
            "payload": {
                "status":"PROCESSING",
                "document_id":str(guid),
                "collection_id":str(guid),
                "file_name":filename
            },
            "result":{}
            # "created": datetime.datetime.utcnow().strptime('%Y-%M-%dT%H:%M:%SZ'),
            # "updated": datetime.datetime.utcnow().strptime('%Y-%M-%dT%H:%M:%SZ')
        }
        container.create_item(body=item)  
     
        asyncio.create_task(background_extract_v2(guid, filename, content, container, model_def, model_struct))
        
        return func.HttpResponse(
            json.dumps(item),
            mimetype="application/json",
            status_code=200
        )    
    except exceptions.CosmosResourceNotFoundError as e:
        print(f"Item with ID '{model}' not found in the container.")
        return func.HttpResponse(
            json.dumps({
                    "message":f"'{model}' definition not found",
                    "status_code":500,
            }),
            mimetype="application/json",
            status_code=500
        )
        
    except Exception as e:
        logging.error(e)
        print("**************************************************************")
        print(str(e))
        item = {
            "id":str(guid),
            "guid":str(guid),
            "messageId":str(guid),
            "success":False,
            "model":model,
            "status_code":500,
            "error_message":"",
            "fileName":filename,
            "status":"PROCESSED",
            "payload": {
                "status":"FAILED" + str(e),
                "document_id":str(guid),
                "collection_id":str(guid),
                "file_name":filename
            },
            "result":{}
            # "created": datetime.datetime.utcnow().strptime('%Y-%M-%dT%H:%M:%SZ'),
            # "updated": datetime.datetime.utcnow().strptime('%Y-%M-%dT%H:%M:%SZ')
        }
        container.create_item(body=item)  
        return func.HttpResponse(
            json.dumps(item),
            mimetype="application/json",
            status_code=500
        )

async def background_extract_v2(guid, filename, content, container, model_def, model_struct):
    try: 
        item = container.read_item(item=str(guid), partition_key=str(guid))
        item["result"] = {}
        item["status"] = "PROCESSING"
        item["success"] = bool(False),
        item["payload"]["status"] ="PROCESSING"
        # item["updated"] = datetime.datetime.utcnow().strptime('%Y-%M-%dT%H:%M:%SZ')
        
        container.upsert_item(item)
        
        poller = document_analysis_client.begin_analyze_document(
            document_intelligence_model, document=content
        )
        result = poller.result()
        result_content = result.content
        item["payload"]["content"] =result_content

        logging.info(result_content)
        
        completion = openai_client.beta.chat.completions.parse(
            model=azureopenai_model,
            messages=[
                model_struct['system_context'],
                model_struct['user_context'],
                {
                    "role": "user",
                    "content": result_content,
                }
            ],
            response_format=model_def,
            max_tokens=4096,
            temperature=0.1,
            top_p=0.1
        )
        contract = completion.choices[0].message.parsed        
        # result = json.dumps(contract, indent=4)

        result =  contract.toJSON()
        
        item["result"] = result
        item["status"] = "PROCESSED"
        item["success"] = bool(True),
        item["payload"]["status"] ="PROCESSED"
        # item["updated"] = datetime.datetime.utcnow().strptime('%Y-%M-%dT%H:%M:%SZ')
        
        response = container.upsert_item(body=item)
        
        return True
            
    except Exception as e:
        logging.error(e)
        print("**************************************************************")
        print(str(e))

        item["result"] = {}
        item["status"] = "PROCESSED"  
        item["success"] = bool(True),
        item["payload"]["status"] ="FAILED" + str(e)
        # item["updated"] = datetime.datetime.utcnow().strptime('%Y-%M-%dT%H:%M:%SZ')      
        response = container.upsert_item(body=item)
        return False
        

@app.route(route="v2/extract/{guid}", auth_level=func.AuthLevel.FUNCTION)
def extract_v2(req: func.HttpRequest) -> func.HttpResponse:
    logging.info('Python HTTP trigger function processed a request.')
    try:      
        guid = req.route_params.get('guid')  
        database = cosmosdb_client.get_database_client(cosmosdb_database)
        container = database.get_container_client(cosmosdb_container)
        item = container.read_item(item=str(guid), partition_key=str(guid))
        
        result = {
            "id":item["id"],
            "guid":item["guid"],
            "messageId":item["messageId"],
            "success":True,
            "model":item["model"],
            "status_code":200,
            "error_message":"",
            "fileName":item["fileName"],
            "status":item["status"],
            "payload": {
                "status":item["payload"]["status"],
                "document_id":item["guid"],
                "collection_id":item["guid"],
                "file_name":item["fileName"],
            },
            "result":item["result"]
        }
        
        return func.HttpResponse(
            json.dumps(result),
            mimetype="application/json",
            status_code=200
        )
            
    except Exception as e:
        logging.error(e)
        return func.HttpResponse(
            json.dumps(
                {
                    "id":"",
                    "guid":"",
                    "messageId":"",
                    "success":False,
                    "status_code":500,
                    "error_message":str(e),
                    "fileName":"",
                    "status":"PROCESSED",
                    "payload": {
                        "status":"FAILED",
                        "document_id":str(guid),
                        "collection_id":str(guid),
                        "file_name":""
                    },
                    "result":{}
                    # "created": datetime.datetime.utcnow().strptime('%Y-%M-%dT%H:%M:%SZ'),
                    # "updated": datetime.datetime.utcnow().strptime('%Y-%M-%dT%H:%M:%SZ')
                }
            ),
            mimetype="application/json",
            status_code=500
        )