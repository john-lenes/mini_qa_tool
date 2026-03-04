// Shared TypeScript types mirroring the backend Pydantic schemas

export type CoverageType = "happy_path" | "edge_case" | "negative" | "all";
export type TestCaseType = "happy_path" | "edge_case" | "negative";

export interface TestCase {
  id: number;
  scenario_id: number;
  type: TestCaseType;
  given: string;
  when: string;
  then: string;
}

export interface Scenario {
  id: number;
  title: string;
  description: string;
  context: string | null;
  coverage_type: CoverageType;
  created_at: string;
  test_cases: TestCase[];
}

export interface ScenarioSummary {
  id: number;
  title: string;
  coverage_type: CoverageType;
  created_at: string;
  test_case_count: number;
}

export interface ScenarioCreate {
  title: string;
  description: string;
  context?: string;
  coverage_type: CoverageType;
}
