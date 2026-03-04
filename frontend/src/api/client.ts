import axios from "axios";
import type { Scenario, ScenarioCreate, ScenarioSummary } from "../types";

// In local dev, Vite reads this from .env.development → http://localhost:8004
// In Docker, the build-arg bakes in the nginx proxy prefix → /api
const BASE_URL = import.meta.env.VITE_API_BASE_URL ?? "http://localhost:8004";

const api = axios.create({
  baseURL: BASE_URL,
  headers: { "Content-Type": "application/json" },
});

/** Create a new scenario and get generated test cases */
export const createScenario = async (data: ScenarioCreate): Promise<Scenario> => {
  const res = await api.post<Scenario>("/scenarios/", data);
  return res.data;
};

/** List all saved scenarios (lightweight) */
export const listScenarios = async (): Promise<ScenarioSummary[]> => {
  const res = await api.get<ScenarioSummary[]>("/scenarios/");
  return res.data;
};

/** Get a single scenario with its test cases */
export const getScenario = async (id: number): Promise<Scenario> => {
  const res = await api.get<Scenario>(`/scenarios/${id}`);
  return res.data;
};

/** Delete a scenario */
export const deleteScenario = async (id: number): Promise<void> => {
  await api.delete(`/scenarios/${id}`);
};

/** Trigger Markdown download via browser */
export const downloadMarkdown = (id: number): void => {
  window.open(`${BASE_URL}/export/${id}/markdown`, "_blank");
};

/** Trigger CSV download via browser */
export const downloadCsv = (id: number): void => {
  window.open(`${BASE_URL}/export/${id}/csv`, "_blank");
};
