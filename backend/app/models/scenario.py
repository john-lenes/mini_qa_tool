from datetime import datetime
from sqlalchemy import String, Text, DateTime, ForeignKey, Integer
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class Scenario(Base):
    __tablename__ = "scenarios"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=False)
    context: Mapped[str | None] = mapped_column(Text, nullable=True)
    coverage_type: Mapped[str] = mapped_column(String(50), default="all")
    created_at: Mapped[datetime] = mapped_column(
        DateTime, default=datetime.utcnow, nullable=False
    )

    # Relationship: one scenario → many test cases
    test_cases: Mapped[list["TestCase"]] = relationship(
        "TestCase", back_populates="scenario", cascade="all, delete-orphan"
    )


class TestCase(Base):
    __tablename__ = "test_cases"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    scenario_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("scenarios.id"), nullable=False
    )
    # Type: "happy_path" | "edge_case" | "negative"
    type: Mapped[str] = mapped_column(String(50), nullable=False)
    given: Mapped[str] = mapped_column(Text, nullable=False)
    when: Mapped[str] = mapped_column(Text, nullable=False)
    then: Mapped[str] = mapped_column(Text, nullable=False)

    scenario: Mapped["Scenario"] = relationship("Scenario", back_populates="test_cases")
