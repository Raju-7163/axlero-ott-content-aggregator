from fastapi import FastAPI

app = FastAPI(
title="OTT content Aggregator Api",
description="An API for discovering movies and TV shows across streaming platforms.",
version="0.1.0"
)

@app.get("/")
async def root()->dict[str,str]:
    return{
        
            "message": "OTT Content Aggregator API is running"
    }

@app.get("/health")
async def health_check() -> dict[str,str]:
    return {"status":"healthy"}