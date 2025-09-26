from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import uvicorn
from brain_service import brain_service

# Initialize FastAPI app
app = FastAPI(title="Quivr Brain API", description="REST API for Quivr Brain")

# Define request and response models
class QuestionRequest(BaseModel):
    question: str

class AnswerResponse(BaseModel):
    answer: str

# API endpoint to ask a question
@app.post("/ask", response_model=AnswerResponse)
def ask_question(request: QuestionRequest):
    try:
        print(f'---------> question: {request.question}')
        # Call the brain service directly as a synchronous function
        # Changed to a synchronous endpoint to avoid event loop issues
        answer = brain_service.ask_question(request.question)
        return {"answer": answer}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error processing question: {str(e)}")

# Health check endpoint
@app.get("/health")
def health_check():
    return {"status": "healthy"}

# Run the API server when the script is executed directly
if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
    # question = 'What is the link github repository in the document'
    # answer = brain_service.ask_question(question)
    # print(f'---------> answer: {answer}')