# (Required) NeMo Microservices URLs
# All NeMo microservices are deployed and running in arhkp-rhoai namespace
NDS_URL = "http://nemodatastore-sample.arhkp-rhoai.svc.cluster.local:8000" # Data Store
ENTITY_STORE_URL = "http://nemoentitystore-sample.arhkp-rhoai.svc.cluster.local:8000" # Entity Store
CUSTOMIZER_URL = "http://nemocustomizer-sample.arhkp-rhoai.svc.cluster.local:8000" # Customizer
EVALUATOR_URL = "http://nemoevaluator-sample.arhkp-rhoai.svc.cluster.local:8000" # Evaluator
GUARDRAILS_URL = "http://nemoguardrails-sample.arhkp-rhoai.svc.cluster.local:8000" # Guardrails

# NVIDIA NIM deployed via RHOAI InferenceService in arhkp-rhoai namespace
# Using internal cluster URL for access from RHOAI workbench (rhkp-wb)
NIM_URL = "https://arhkp-rhoai.arhkp-rhoai.svc.cluster.local" # NIM (llama-2-7b-chat)

# (Required) Hugging Face Token
HF_TOKEN = "<your hf token>"

# (Optional) To observe training with WandB
WANDB_API_KEY = ""

# (Optional) Modify if you've configured a NeMo Data Store token
NDS_TOKEN = "token"

# (Optional) Use a dedicated namespace and dataset name for tutorial assets
NMS_NAMESPACE = "arhkp-rhoai"  # Using the RHOAI namespace
DATASET_NAME = "xlam-ft-dataset"

# (Optional) Configure the base model. Must be one supported by the NeMo Customizer deployment!
# The deployed NIM is using llama-2-7b-chat model
BASE_MODEL = "meta/llama-2-7b-chat"
BASE_MODEL_VERSION = "latest"
