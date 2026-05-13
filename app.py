import os
import json
import ssl
import urllib3
from typing import List, Literal, Optional, Union

from dotenv import load_dotenv
from pinecone import Pinecone
import gradio as gr

# LlamaIndex & Workflow Imports
from llama_index.core.workflow import (
    Event, 
    StartEvent, 
    StopEvent, 
    Workflow, 
    step
)
from llama_index.core import VectorStoreIndex, Settings
from llama_index.llms.cohere import Cohere
from llama_index.embeddings.cohere import CohereEmbedding
from llama_index.vector_stores.pinecone import PineconeVectorStore
from llama_index.core.llms import ChatMessage

# --- הגדרות SSL (נטפרי) ---
os.environ['CURL_CA_BUNDLE'] = ""
os.environ['PYTHONHTTPSVERIFY'] = "0"
ssl._create_default_https_context = ssl._create_unverified_context
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

load_dotenv()

# --- הגדרות מודלים ---
Settings.embed_model = CohereEmbedding(
    api_key=os.getenv("COHERE_API_KEY"), 
    model_name="embed-multilingual-v3.0"
)
Settings.llm = Cohere(
    api_key=os.getenv("COHERE_API_KEY"), 
    model="command-r-plus-08-2024"
)

# --- אירועים (Events) ---
class RouteEvent(Event):
    query: str
    route: Literal["semantic", "structured"]

class RetrievalEvent(Event):
    context: str
    query: str

# --- Workflow ---
class AgenticRAGWorkflow(Workflow):
    
    @step
    async def router(self, ev: StartEvent) -> RouteEvent:
        """שלב 1: ניתוב חכם המעדיף נתונים מובנים למילות מפתח ספציפיות"""
        query = ev.get("query")
        
        prompt = (
            "Analyze the user query and decide the route.\n"
            "If the query asks for 'decisions', 'rules', 'guidelines', 'warnings', or a 'list' of technical items, choose 'structured'.\n"
            "If it's a general 'how-to', 'explain', or 'why' question, choose 'semantic'.\n"
            f"Query: {query}\n"
            "Respond ONLY with: 'structured' or 'semantic'."
        )
        
        messages = [ChatMessage(role="user", content=prompt)]
        response = await Settings.llm.achat(messages)
        route_decision = response.message.content.strip().lower()
        
        selected_route = "structured" if "structured" in route_decision else "semantic"
        print(f"DEBUG: Routing to --> {selected_route}")
        return RouteEvent(query=query, route=selected_route)

    @step
    async def handle_structured(self, ev: RouteEvent) -> Optional[RetrievalEvent]:
        """שלב 2א: שליפה מה-JSON המובנה"""
        if ev.route != "structured":
            return None

        try:
            with open("project_data.json", "r", encoding="utf-8") as f:
                data = json.load(f)
            
            # הזרקת המידע המובנה כקונטקסט
            context = f"Project Structured Data (Decisions/Rules/Warnings): {json.dumps(data, ensure_ascii=False)}"
            return RetrievalEvent(context=context, query=ev.query)
        
        except FileNotFoundError:
            return RouteEvent(query=ev.query, route="semantic")

    @step
    async def handle_semantic(self, ev: RouteEvent) -> Optional[RetrievalEvent]:
        """שלב 2ב: שליפה סמנטית מ-Pinecone"""
        if ev.route != "semantic":
            return None

        pc = Pinecone(api_key=os.getenv("PINECONE_API_KEY"))
        pinecone_index = pc.Index(os.getenv("PINECONE_INDEX_NAME"))
        vector_store = PineconeVectorStore(pinecone_index=pinecone_index)
        
        index = VectorStoreIndex.from_vector_store(vector_store)
        retriever = index.as_retriever(similarity_top_k=3)
        nodes = retriever.retrieve(ev.query)
        
        context = "\n".join([n.text for n in nodes])
        return RetrievalEvent(context=context, query=ev.query)

    @step
    async def synthesize(self, ev: RetrievalEvent) -> StopEvent:
        """שלב 3: סינתזה עם דגש על הפרדת תשתיות מהתוכן המקורי"""
        system_instruction = (
            "אתה עוזר טכני מומחה המנתח את הפרויקט המתועד בלבד.\n"
            "דגש קריטי: התעלם לחלוטין מכל מידע הקשור לתשתית ה-RAG שבה אתה פועל (כמו Pinecone, Cohere, Python, LlamaIndex).\n"
            "ענה אך ורק על בסיס התוכן הפונקציונלי של הפרויקט שסופק בקונטקסט (כגון CSS, JavaScript, UI, החלטות פיתוח).\n"
            "אם השאלה אינה קשורה לתוכן הפרויקט אלא למימוש ה-RAG, ציין שאין מידע על כך בתיעוד הפרויקט."
        )
        
        user_message = f"Context:\n{ev.context}\n\nQuestion: {ev.query}"
        
        messages = [
            ChatMessage(role="system", content=system_instruction),
            ChatMessage(role="user", content=user_message)
        ]
        
        response = await Settings.llm.achat(messages)
        return StopEvent(result=response.message.content)

# --- הפעלה ---
wf = AgenticRAGWorkflow(timeout=60)

async def run_app(message, history):
    if not message.strip():
        return "נא להזין שאלה."
    try:
        result = await wf.run(query=message)
        return result
    except Exception as e:
        return f"שגיאה: {str(e)}"

demo = gr.ChatInterface(
    fn=run_app, 
    title="Project Technical Explorer",
    description="מערכת לניתוח החלטות והנחיות טכניות מתוך תיעוד הפרויקט."
)

if __name__ == "__main__":
    # הפקת תרשים זרימה להגשה
    try:
        from llama_index.utils.workflow import draw_all_possible_flows
        draw_all_possible_flows(AgenticRAGWorkflow, filename="workflow_v3_final.html")
    except ImportError:
        pass

    demo.launch()