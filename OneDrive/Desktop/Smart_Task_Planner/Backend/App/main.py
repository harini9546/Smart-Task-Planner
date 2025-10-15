from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI()

# Add CORS middleware to allow requests from your frontend origin (use "*" for all origins during dev)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # For dev, allow all origins. For production, specify frontend URL explicitly.
    allow_credentials=True,
    allow_methods=["*"],  # Allow all HTTP methods (OPTIONS, POST, GET, etc)
    allow_headers=["*"],  # Allow all headers
)
