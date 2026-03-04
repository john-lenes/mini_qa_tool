from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.responses import Response
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.scenario import Scenario
from app.exporters.markdown_exporter import export_to_markdown
from app.exporters.csv_exporter import export_to_csv

router = APIRouter(prefix="/export", tags=["Export"])


def _get_scenario_or_404(scenario_id: int, db: Session) -> Scenario:
    scenario = db.query(Scenario).filter(Scenario.id == scenario_id).first()
    if not scenario:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Scenario {scenario_id} not found",
        )
    return scenario


@router.get("/{scenario_id}/markdown")
def export_markdown(scenario_id: int, db: Session = Depends(get_db)):
    """Export a scenario's test cases as a Markdown file download."""
    scenario = _get_scenario_or_404(scenario_id, db)
    content = export_to_markdown(scenario)

    safe_title = "".join(c if c.isalnum() or c in "-_" else "_" for c in scenario.title)
    filename = f"test_cases_{safe_title}.md"

    return Response(
        content=content.encode("utf-8"),
        media_type="text/markdown",
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )


@router.get("/{scenario_id}/csv")
def export_csv(scenario_id: int, db: Session = Depends(get_db)):
    """Export a scenario's test cases as a CSV file download."""
    scenario = _get_scenario_or_404(scenario_id, db)
    content = export_to_csv(scenario)

    safe_title = "".join(c if c.isalnum() or c in "-_" else "_" for c in scenario.title)
    filename = f"test_cases_{safe_title}.csv"

    return Response(
        content=content.encode("utf-8"),
        media_type="text/csv",
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )
