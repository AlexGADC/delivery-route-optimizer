from pathlib import Path

from fastapi import FastAPI, HTTPException

from app.api.schemas import SolveMetrics, SolveRequest, SolveResponse
from app.domain.solvers import solver_names
from app.infrastructure.instance_files import load_instance
from app.services.solve import solve_instance


REPOSITORY_ROOT = Path(__file__).resolve().parents[3]
INSTANCE_FILES = {
    "brasov-5": REPOSITORY_ROOT / "data" / "instances" / "brasov-5.json",
}


app = FastAPI(title="Delivery Route Optimizer API")


@app.get("/health")
def health_check() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/api/algorithms")
def list_algorithms() -> dict[str, list[str]]:
    return {"algorithms": solver_names()}


@app.post("/api/solve", response_model=SolveResponse)
def solve_route(request: SolveRequest) -> SolveResponse:
    instance_path = INSTANCE_FILES.get(request.instance_id)
    if instance_path is None:
        raise HTTPException(
            status_code=404,
            detail=f"Unknown instance: {request.instance_id}",
        )

    if request.algorithm not in solver_names():
        raise HTTPException(
            status_code=422,
            detail=f"Unknown algorithm: {request.algorithm}",
        )

    instance = load_instance(instance_path)
    solution = solve_instance(instance, request.algorithm, request.seed)
    evaluation = solution.evaluation

    return SolveResponse(
        instance_id=request.instance_id,
        algorithm=solution.algorithm,
        tour=list(solution.tour),
        metrics=SolveMetrics(
            travel_time_minutes=evaluation.travel_time_s / 60,
            distance_km=evaluation.distance_m / 1000,
            waiting_minutes=evaluation.waiting_s / 60,
            lateness_minutes=evaluation.lateness_s / 60,
            late_stops=evaluation.late_stops,
            objective_score=evaluation.cost,
        ),
    )