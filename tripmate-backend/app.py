import logging

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

from backend import run_travel_agent

app = FastAPI(title="TripMate API")
log = logging.getLogger("tripmate")


class TravelRequest(BaseModel):
    query: str = Field(min_length=5, max_length=1000)
    thread_id: str | None = None


class TravelResponse(BaseModel):
    thread_id: str
    answer: str
    flight_results: str
    hotel_results: str
    itinerary: str
    llm_calls: int


# plain def: the agent is blocking, so FastAPI runs it in a threadpool
@app.post("/api/travel", response_model=TravelResponse)
def plan_trip(body: TravelRequest):
    try:
        result = run_travel_agent(body.query.strip(), body.thread_id)
    except Exception:
        log.exception("travel agent failed")
        raise HTTPException(502, "Plan could not be created. Check the server logs.")
    # tavily may return a dict/list; the UI expects text
    result["hotel_results"] = str(result["hotel_results"])
    return result