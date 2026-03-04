from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.scenario import Scenario, TestCase
from app.schemas.scenario import ScenarioCreate, ScenarioRead, ScenarioSummary
from app.services.test_generator import generate_test_cases

router = APIRouter(prefix="/scenarios", tags=["Scenarios"])


@router.post("/", response_model=ScenarioRead, status_code=status.HTTP_201_CREATED)
def create_scenario(payload: ScenarioCreate, db: Session = Depends(get_db)):
    """
    Create a new scenario, auto-generate test cases and persist everything.
    """
    # Persist the scenario first to get an ID
    scenario = Scenario(
        title=payload.title,
        description=payload.description,
        context=payload.context,
        coverage_type=payload.coverage_type,
    )
    db.add(scenario)
    db.flush()  # obtain scenario.id without committing

    # Generate test cases using the template engine
    generated = generate_test_cases(payload)

    for tc_data in generated:
        tc = TestCase(
            scenario_id=scenario.id,
            type=tc_data.type,
            given=tc_data.given,
            when=tc_data.when,
            then=tc_data.then,
        )
        db.add(tc)

    db.commit()
    db.refresh(scenario)
    return scenario


@router.get("/", response_model=list[ScenarioSummary])
def list_scenarios(db: Session = Depends(get_db)):
    """Return a lightweight list of all saved scenarios."""
    scenarios = db.query(Scenario).order_by(Scenario.created_at.desc()).all()

    result = []
    for s in scenarios:
        result.append(
            ScenarioSummary(
                id=s.id,
                title=s.title,
                coverage_type=s.coverage_type,
                created_at=s.created_at,
                test_case_count=len(s.test_cases),
            )
        )
    return result


@router.get("/{scenario_id}", response_model=ScenarioRead)
def get_scenario(scenario_id: int, db: Session = Depends(get_db)):
    """Retrieve a single scenario with its test cases."""
    scenario = db.query(Scenario).filter(Scenario.id == scenario_id).first()
    if not scenario:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Scenario {scenario_id} not found",
        )
    return scenario


@router.delete("/{scenario_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_scenario(scenario_id: int, db: Session = Depends(get_db)):
    """Delete a scenario and all its test cases (cascade)."""
    scenario = db.query(Scenario).filter(Scenario.id == scenario_id).first()
    if not scenario:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Scenario {scenario_id} not found",
        )
    db.delete(scenario)
    db.commit()
