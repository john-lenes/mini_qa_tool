from datetime import datetime
from pydantic import BaseModel, Field
from typing import Literal


# ──────────────────────────────────────────────
# TestCase schemas
# ──────────────────────────────────────────────

CoverageType = Literal["happy_path", "edge_case", "negative", "all"]
TestCaseType = Literal["happy_path", "edge_case", "negative"]


class TestCaseBase(BaseModel):
    type: TestCaseType
    given: str
    when: str
    then: str


class TestCaseRead(TestCaseBase):
    id: int
    scenario_id: int

    model_config = {"from_attributes": True}


# ──────────────────────────────────────────────
# Scenario schemas
# ──────────────────────────────────────────────


class ScenarioCreate(BaseModel):
    title: str = Field(..., min_length=1, max_length=255, examples=["Login de usuário"])
    description: str = Field(
        ...,
        min_length=1,
        examples=["O usuário tenta fazer login com email e senha válidos"],
    )
    context: str | None = Field(
        default=None,
        examples=["Sistema de autenticação com JWT. Máximo de 3 tentativas."],
    )
    coverage_type: CoverageType = Field(
        default="all",
        description="Tipos de casos de teste desejados",
    )


class ScenarioRead(BaseModel):
    id: int
    title: str
    description: str
    context: str | None
    coverage_type: str
    created_at: datetime
    test_cases: list[TestCaseRead] = []

    model_config = {"from_attributes": True}


class ScenarioSummary(BaseModel):
    """Lightweight view used in list endpoints."""

    id: int
    title: str
    coverage_type: str
    created_at: datetime
    test_case_count: int = 0

    model_config = {"from_attributes": True}
