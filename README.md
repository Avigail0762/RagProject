Agentic RAG Project - Documentation Analyzer
מערכת RAG (Retrieval-Augmented Generation) מתקדמת המבוססת על ארכיטקטורת Workflow אג'נטית. המערכת נועדה לנתח מסמכי תיעוד טכניים (Markdown), לחלץ מהם תובנות מובנות ולספק מענה מדויק לשאלות משתמש באמצעות מנגנון ניתוב (Router) חכם.

🎯 מטרת הפרויקט
הפרויקט פותר את מגבלות החיפוש הסמנטי הסטנדרטי על ידי שילוב של שכבת נתונים מובנית (Structured Data) מעל מסמכי ה-Markdown. המערכת יודעת להבחין בין שאלות הדורשות הבנה רחבה (Semantic Search) לבין שאלות הדורשות שליפת עובדות, חוקים והחלטות ספציפיות (Data Extraction).

🏗️ ארכיטקטורה וטכנולוגיות
Core Framework: LlamaIndex (Workflows).

LLM: Cohere (Command R+).

Vector DB: Pinecone.

Embedding: Cohere Multilingual v3.0.

UI: Gradio.

Data Structure: Pydantic.

📂 מבנה הפרויקט
app.py: היישום המרכזי המנהל את ה-Workflow והממשק הוויזואלי.

extract_data.py: סקריפט לחילוץ מידע מובנה (Decisions, Rules, Warnings) לקובץ JSON.

index_to_pinecone.py: סקריפט לאינדוקס וקטורי של המסמכים ל-Pinecone.

project_data.json: בסיס הנתונים המובנה שנוצר בתהליך ה-Extraction.

docs/: תיקייה המכילה את קבצי ה-Markdown לניתוח.

🚀 הוראות הרצה
1. התקנת סביבת עבודה
הפרויקט מנוהל באמצעות uv. להתקנת התלויות הריצו:

Bash
uv sync
2. הגדרת משתני סביבה
צרו קובץ .env והזינו את המפתחות הבאים:

קטע קוד
COHERE_API_KEY=your_key
PINECONE_API_KEY=your_key
PINECONE_INDEX_NAME=your_index_name
3. הכנת הנתונים
הניחו את קבצי התיעוד בתיקיית docs/.

הריצו חילוץ נתונים מובנים:

Bash
uv run extract_data.py
הריצו אינדוקס וקטורי:

Bash
uv run index_to_pinecone.py
4. הרצת המערכת
Bash
uv run app.py
❓ דוגמאות לשאלות שה-Agent יודע לענות

"מהן כל ההחלטות הטכניות שהתקבלו בפרויקט?"

"תן לי רשימה של כללי ה-UI המוגדרים בתיעוד."

האם רכיב המקלדת הוויזואלית הוא SVG דינמי או בנוי מ-HTML Elements? מה היתרון בבחירה הזו?

באילו אירועי מקלדת (Keyboard Events) השתמשת כדי לזהות לחיצות במצב התרגול?


📊 תרשים ה-Workflow
ניתן למצוא תרשים זרימה ויזואלי של ה-Workflow בקובץ: workflow_visual.html (נוצר אוטומטית בהרצה הראשונה).