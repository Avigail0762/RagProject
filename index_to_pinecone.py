import os
import ssl
import urllib3
from dotenv import load_dotenv
from pinecone import Pinecone
from llama_index.core import VectorStoreIndex, SimpleDirectoryReader, StorageContext, Settings
from llama_index.embeddings.cohere import CohereEmbedding
from llama_index.vector_stores.pinecone import PineconeVectorStore

# הגדרות SSL (נטפרי)
os.environ['PYTHONHTTPSVERIFY'] = "0"
ssl._create_default_https_context = ssl._create_unverified_context
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

load_dotenv()

# הגדרות מודל ה-Embedding
Settings.embed_model = CohereEmbedding(
    api_key=os.getenv("COHERE_API_KEY"), 
    model_name="embed-multilingual-v3.0"
)

def run_indexing():
    print("טוען קבצים מתיקיית docs...")
    # קריאת הקבצים
    documents = SimpleDirectoryReader("./docs", recursive=True, required_exts=[".md"]).load_data()
    
    if not documents:
        print("שגיאה: לא נמצאו קבצים בתיקיית docs.")
        return

    # חיבור ל-Pinecone
    pc = Pinecone(api_key=os.getenv("PINECONE_API_KEY"))
    pinecone_index = pc.Index(os.getenv("PINECONE_INDEX_NAME"))
    
    # הגדרת ה-Vector Store
    vector_store = PineconeVectorStore(pinecone_index=pinecone_index)
    storage_context = StorageContext.from_defaults(vector_store=vector_store)
    
    # יצירת האינדקס והעלאה ל-Pinecone
    print(f"מעלה {len(documents)} מסמכים ל-Pinecone...")
    VectorStoreIndex.from_documents(
        documents, 
        storage_context=storage_context, 
        show_progress=True
    )
    print("האינדוקס הסתיים בהצלחה!")

if __name__ == "__main__":
    run_indexing()