from langchain_extraction import LangExtract
from schema import contract_schema

def train_model():
    extractor = LangExtract(schema=contract_schema)
    extractor.fit(data_folder="data/samples/")  # folder with labeled JSON examples
    extractor.save("models/contract_model.json")
    print("✅ Model trained and saved to models/contract_model.json")

if __name__ == "__main__":
    train_model()
