from fastapi import FastAPI

app = FastAPI(title="LumiChess")


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}
