from fastapi import FastAPI
from database import Database
app = FastAPI(title="E-commerce Project DB check")
@app.get('/test-db')
def test_db(db:Database):
    cursor = db.cursor()
    cursor.execute("Select 1")
    result = cursor.fetchone()
    return {"Status":"Connnected to MySQL",
            'result':result}
if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app)