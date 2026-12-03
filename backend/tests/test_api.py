import pytest
from fastapi.testclient import TestClient
from app.api.main import app
from app.domain.evaluation import evaluate
from app.domain.solvers import solver_names

client = TestClient(app)


def test_list_algorithms_returns_registered_solvers():
    response = client.get("/api/algorithms")

    assert response.status_code == 200
    assert response.json() == {"algorithms": solver_names()}


def test_solve_returns_route_and_converted_metrics(brasov5):
    response = client.post(
        "/api/solve",
        json={
            "instance_id": "brasov-5",
            "algorithm": "brute-force",
            "seed": 0,
        },
    )

    assert response.status_code == 200
    result = response.json()

    assert result["instance_id"] == "brasov-5"
    assert result["algorithm"] == "brute-force"

    tour = result["tour"]
    assert sorted(tour) == list(brasov5.customers)

    evaluation = evaluate(brasov5, tour)
    metrics = result["metrics"]

    assert metrics["travel_time_minutes"] == pytest.approx(
        evaluation.travel_time_s / 60
    )
    assert metrics["distance_km"] == pytest.approx(
        evaluation.distance_m / 1000
    )
    assert metrics["waiting_minutes"] == pytest.approx(
        evaluation.waiting_s / 60
    )
    assert metrics["lateness_minutes"] == pytest.approx(
        evaluation.lateness_s / 60
    )
    assert metrics["late_stops"] == evaluation.late_stops
    assert metrics["objective_score"] == pytest.approx(evaluation.cost)


def test_solve_rejects_unknown_instance():
    response = client.post(
        "/api/solve",
        json={
            "instance_id": "not-a-real-instance",
            "algorithm": "brute-force",
            "seed": 0,
        },
    )

    assert response.status_code == 404


def test_solve_rejects_unknown_algorithm():
    response = client.post(
        "/api/solve",
        json={
            "instance_id": "brasov-5",
            "algorithm": "not-a-real-algorithm",
            "seed": 0,
        },
    )

    assert response.status_code == 422