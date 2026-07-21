from fastapi import FastAPI

app = FastAPI()

# Your Stage 0 endpoint
@app.get("/")
def read_root():
    return {
        "name": "Task API", 
        "version": "1.0", 
        "endpoints": ["/tasks"]
    }

# Your new Stage 1 Health Check endpoint
@app.get("/health")
def health_check():
    return {"status": "ok"}