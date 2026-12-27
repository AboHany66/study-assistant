import os 
import requests
import time
from dotenv import load_dotenv
from pydantic import BaseModel

load_dotenv()
key = os.getenv("API_KEY")


url = "https://generativelanguage.googleapis.com/v1beta/interactions"

headers = {"x-goog-api-key":key,
          "Content-Type":"application/json"          
 }

last_id = ""

class GeminiReply(BaseModel):
     id:str
class GeminiAnswer(BaseModel):
     text:str

def ask_llm(question: str, last_id: str) -> tuple[str, str, int, int]:
        answer = "answer not found"

        body = {"model": "gemini-3.5-flash-lite",
                "input": question
        }

        if last_id != "":
             body["previous_interaction_id"] = last_id

        tries = 0

        while tries < 3:
            response = requests.post(url, headers = headers, json=body)
            data = response.json()
            status = response.status_code
            if status == 200:
                reply = GeminiReply.model_validate(data)
                ans=GeminiAnswer.model_validate(data["steps"][1]["content"][0])
                answer=ans.text
                tries+=1
                last_id = reply.id
                
                break
            elif status >= 500:
                time.sleep(3)
                tries+=1    
            else:
                print("the problem is from your end")
                #print(status)
                #print(data)
                break  
        return answer,last_id,status,tries 


while True:
        question = input("write your question type quit to end the chat : ")
        if question == "quit":
             break
        answer, last_id,status,tries= ask_llm(question, last_id)
        print(f"the code took: {tries} tries")
        print(status)
        print(answer)


