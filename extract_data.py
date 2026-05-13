import os
import json
import ssl
import urllib3
from typing import List, Literal
from pydantic import BaseModel, Field
from dotenv import load_dotenv

# הגדרות SSL לנטפרי
os.environ['CURL_CA_BUNDLE'] = ""
os.environ['PYTHONHTTPSVERIFY'] = "0"
ssl._create_default_https_context = ssl._create_unverified_context
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

from llama_index.core import SimpleDirectoryReader, Settings
from llama_index.llms.cohere import Cohere
from llama_index.core.program import LLMTextCompletionProgram

load_dotenv()

class Decision(BaseModel):
    title: str = Field(description="כותרת ההחלטה הטכנית")
    summary: str = Field(description="תמצית ההחלטה")
    observed_at: str = Field(description="תאריך זיהוי ההחלטה (ISO 8601)")

class Rule(BaseModel):
    rule: str = Field(description="נוסח הכלל או ההנחיה")
    scope: str = Field(description="תחום האחריות (UI, Backend, וכו')")

class WarningItem(BaseModel):
    area: str = Field(description="אזור המערכת הרגיש")
    message: str = Field(description="תיאור האזהרה")
    severity: Literal["low", "medium", "high"] = Field(description="רמת חומרה")

class ProjectData(BaseModel):
    decisions: List[Decision]
    rules: List[Rule]
    warnings: List[WarningItem]

# הגדרת המודל
llm = Cohere(api_key=os.getenv("COHERE_API_KEY"), model="command-r-plus-08-2024")

def extract_project_info():
    print("Starting extraction from docs...")
    documents = SimpleDirectoryReader("./docs", recursive=True).load_data()
    all_content = "\n\n".join([d.text for d in documents])

    # יצירת תוכנית חילוץ מובנית
    prompt_template_str = """
    Analyze the following technical documentation and extract all decisions, rules, and warnings into the structured format.
    Documentation:
    {desktop_content}
    """
    
    program = LLMTextCompletionProgram.from_defaults(
        output_cls=ProjectData,
        prompt_template_str=prompt_template_str,
        llm=llm,
        verbose=True
    )

    output = program(desktop_content=all_content)
    
    # שמירה לקובץ JSON
    with open("project_data.json", "w", encoding="utf-8") as f:
        json.dump(output.dict(), f, ensure_ascii=False, indent=4)
    
    print("Extraction complete! Saved to project_data.json")

if __name__ == "__main__":
    extract_project_info()