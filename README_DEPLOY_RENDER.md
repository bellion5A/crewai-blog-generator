# CrewAI Blog Generator - Render Deployment

Upload all files in this folder to the root of your GitHub repository.

Required Render settings:
- Build Command: pip install -r requirements.txt
- Start Command: uvicorn main:app --host 0.0.0.0 --port $PORT

Environment Variables in Render:
- GEMINI_API_KEY = your new Gemini API key
- BLOG_LLM_MODEL = gemini/gemini-2.0-flash
- ALLOWED_ORIGINS = *

After deploy, use:
https://YOUR-SERVICE.onrender.com/api/blog/generate
