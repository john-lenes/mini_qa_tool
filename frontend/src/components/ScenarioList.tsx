import React from "react";
import type { ScenarioSummary } from "../types";

interface ScenarioListProps {
  scenarios: ScenarioSummary[];
  activeId: number | null;
  onSelect: (id: number) => void;
  onDelete: (id: number) => void;
}

const COVERAGE_LABELS: Record<string, string> = {
  all: "Todos",
  happy_path: "Happy Path",
  edge_case: "Edge Case",
  negative: "Negative",
};

const ScenarioList: React.FC<ScenarioListProps> = ({
  scenarios,
  activeId,
  onSelect,
  onDelete,
}) => {
  if (scenarios.length === 0) {
    return (
      <p className="text-xs text-gray-400 px-1 py-4 text-center">
        Nenhum cenário salvo ainda.
      </p>
    );
  }

  return (
    <ul className="flex flex-col gap-1.5">
      {scenarios.map((s) => (
        <li key={s.id}>
          <div
            onClick={() => onSelect(s.id)}
            className={`cursor-pointer rounded-lg px-3 py-2.5 transition-colors flex items-start justify-between gap-2 ${
              activeId === s.id
                ? "bg-indigo-50 border border-indigo-300"
                : "bg-white border border-gray-200 hover:bg-gray-50"
            }`}
          >
            <div className="flex-1 min-w-0">
              <p className="text-sm font-medium text-gray-800 truncate">
                {s.title}
              </p>
              <p className="text-xs text-gray-400 mt-0.5">
                {COVERAGE_LABELS[s.coverage_type] ?? s.coverage_type} ·{" "}
                {s.test_case_count} caso{s.test_case_count !== 1 ? "s" : ""}
              </p>
            </div>

            {/* Delete button */}
            <button
              onClick={(e) => {
                e.stopPropagation();
                onDelete(s.id);
              }}
              title="Excluir cenário"
              className="text-gray-300 hover:text-red-500 transition-colors text-base leading-none mt-0.5 flex-shrink-0"
            >
              ✕
            </button>
          </div>
        </li>
      ))}
    </ul>
  );
};

export default ScenarioList;
