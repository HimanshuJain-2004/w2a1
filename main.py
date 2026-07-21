from fastapi import FastAPI

# This creates your server application
app = FastAPI()

# This is your first endpoint! 
# It tells the server: "When someone knocks on the root door (/), run this function."
@app.get("/")
def read_root():
    return {"message": "Hello, server!"}