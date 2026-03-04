"""CSV exporter for test cases."""

import csv
import io

from app.models.scenario import Scenario


def export_to_csv(scenario: Scenario) -> str:
    """
    Render test cases as a UTF-8 CSV string.
    Columns: id, type, given, when, then
    """
    output = io.StringIO()
    writer = csv.writer(output, quoting=csv.QUOTE_ALL)

    # Header row
    writer.writerow(["id", "type", "given", "when", "then"])

    for tc in scenario.test_cases:
        writer.writerow([tc.id, tc.type, tc.given, tc.when, tc.then])

    return output.getvalue()
