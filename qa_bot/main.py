import uvicorn
import os
from dotenv import load_dotenv

load_dotenv()

if __name__ == "__main__":
    port = int(os.getenv("PORT", 8080))
    uvicorn.run("qa_support_bot.api.server:app", host="0.0.0.0", port=port, reload=True)
