from app.domain.instance import Instance
from app.domain.solvers import get_solver
from app.domain.solvers.base import Solution


def solve_instance(instance: Instance, algorithm: str, seed: int = 0) -> Solution:
    """Run the selected solver against an already-loaded instance."""
    solver = get_solver(algorithm)
    return solver.solve(instance, {"seed": seed})