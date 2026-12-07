from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI

load_dotenv()

model = ChatGoogleGenerativeAI(model="gemini-3.7-flash")
response = model.invoke("What is the capital of Telangana?")
print(response.text)