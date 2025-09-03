from fastapi import FastAPI
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field

from app.agent import compiled_app, AgentState


app = FastAPI(title="AI Travel Planner API")


class TripRequest(BaseModel):
    destination: str = Field(..., examples=["Tokyo"])
    days: int = Field(..., ge=1, le=60, examples=[5])


@app.post("/plan-trip")
async def plan_trip(request: TripRequest):
    input_state: AgentState = {
        "destination": request.destination,
        "days": request.days,
    }
    try:
        final_state = compiled_app.invoke(input_state)
        return final_state
    except Exception as exc:  # noqa: BLE001 - surface model errors cleanly
        return JSONResponse(
            status_code=502,
            content={
                "error": "upstream_model_error",
                "message": str(exc),
            },
        )


@app.get("/")
async def root():
    return {"message": "AI Travel Planner API. Visit /docs for Swagger UI."}


