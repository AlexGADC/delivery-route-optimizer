from pydantic import BaseModel


class SolveRequest(BaseModel):
    instance_id: str
    algorithm: str
    seed: int = 0


class SolveMetrics(BaseModel):
    travel_time_minutes: float
    distance_km: float
    waiting_minutes: float
    lateness_minutes: float
    late_stops: int
    objective_score: float


class SolveResponse(BaseModel):
    instance_id: str
    algorithm: str
    tour: list[int]
    metrics: SolveMetrics