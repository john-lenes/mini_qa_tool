"""Markdown exporter for test cases."""

from app.models.scenario import Scenario

TYPE_LABELS: dict[str, str] = {
    "happy_path": "Happy Path",
    "edge_case": "Edge Case",
    "negative": "Negative Case",
}


def export_to_markdown(scenario: Scenario) -> str:
    """
    Render a scenario and its test cases as a Markdown string.
    """
    lines: list[str] = []

    lines.append(f"# {scenario.title}")
    lines.append("")
    lines.append(f"**Descrição:** {scenario.description}")
    if scenario.context:
        lines.append(f"**Contexto:** {scenario.context}")
    lines.append(f"**Cobertura:** {scenario.coverage_type}")
    lines.append(f"**Criado em:** {scenario.created_at.strftime('%Y-%m-%d %H:%M:%S')}")
    lines.append("")
    lines.append("---")
    lines.append("")
    lines.append("## Casos de Teste")
    lines.append("")

    for idx, tc in enumerate(scenario.test_cases, start=1):
        label = TYPE_LABELS.get(tc.type, tc.type)
        lines.append(f"### CT-{idx:02d} — {label}")
        lines.append("")
        lines.append(f"- **Given:** {tc.given}")
        lines.append(f"- **When:** {tc.when}")
        lines.append(f"- **Then:** {tc.then}")
        lines.append("")

    return "\n".join(lines)
