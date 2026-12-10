from fastapi import FastAPI, HTTPException, Header

app = FastAPI(title="FastAPI DevOps TP App")


@app.get("/")
def read_root():
    return {"message": "Welcome to my FastAPI application!"}


@app.get("/addition")
def addition(a: int, b: int):
    return {
        "result a+b=": a + b,
        "developer": "Dev1",
    }


@app.get("/secure")
async def secure_endpoint(api_key: str = Header(...)):
    if api_key != "mysecretkey":
        raise HTTPException(status_code=401, detail="Unauthorized")
    return {"message": "Welcome to the secure endpoint!"}
