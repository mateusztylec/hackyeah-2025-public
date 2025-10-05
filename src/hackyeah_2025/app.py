from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from hackyeah_2025.routers.llm.router import llm_router
from hackyeah_2025.routers.retirement.router import retirement_router
from hackyeah_2025.routers.static_facts.router import static_facts_router

app = FastAPI()

# CORS - allow all origins
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(llm_router)
app.include_router(retirement_router)
app.include_router(static_facts_router)


@app.get("/")
async def root():
    return {"message": "Hello World"}


@app.get("/health")
async def health():
    return {"status": "healthy"}


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=8000)
