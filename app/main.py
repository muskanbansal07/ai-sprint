from fastapi import FastAPI

app = FastAPI()


@app.get("/")
def root():
    return {"message": "Hi, My name is Muskan"}


# A health check route
@app.get("/health")
def health():
    return {"status":"ok"}