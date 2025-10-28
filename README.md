1) Create a virtual environment and install dependencies:

pip install langchain langchain-extract pypdf pandas openai


Install requirements: pip install -r requirements.txt

2) Run: python src/train_model.py

3) extract:python src/extract_contract.py







🟢 Upload all your PDFs → data/raw/

🟢 Run → python src/extract_contract.py

🟢 Get outputs → data/processed/


Folder	Purpose
data/raw/	Store all contract PDF files you want to extract
data/processed/	Where all output JSONs (extracted info) will be saved
data/samples/	Store training examples (labeled JSONs) for LangExtract fine-tuning
models/	Save your trained LangExtract model (contract_model.json)
src/	Contains all the Python source code for extraction, training, and schema setup