from fastapi import FastAPI

app = FastAPI(
    title="Sentinel OSINT API",
    description="Digital Footprint Intelligence Platform",
    version="0.1.0"
)

@app.get("/")
async def root():
    return {
        "application": "Sentinel OSINT",
        "version": "0.1.0",
        "status": "onlne"
    }

@app.get("/health")
async def healt_check():
    return {
        "status": "healthy"
    }