#Synchronous Exection and Asynchrnous
#Sysc ->function waits for an operation to finish
#Aync ->can suspend while wating for an awaitable operation
'''import time
def task(name):
    """To Illustrate basic execution"""
    time.sleep(2)
    print(name,"Completed")
task("Order for yash:")
task("Order for Sandeep:")
task("Order for vishu:")'''

#Concurrent mechanism
'''import asyncio
async def task(name):
    await asyncio.sleep(2)
    print(name,"Completed")

async def main():
    await asyncio.gather(task("Order : A"),
                         task("Order : B"),
                         task("Order : vishu"))
asyncio.run(main())'''

#Use async def with non-blocking,awaiting libraries..->FASTAPI
#FASTAPI runs ordinary route functions, in a thread pool..
#Pydantic ->Python data validation and serialization library

from fastapi import FastAPI
import uvicorn
#create an obj
app = FastAPI()
@app.get('/')
def home():
    return {"message":"Welcome to journey of FASTAPI",
            "batch":"PFS-vsp-006,005",
            "name":["vishala","meena"]}
if __name__ == "__main__":
    uvicorn.run(app,port=8002)
    

