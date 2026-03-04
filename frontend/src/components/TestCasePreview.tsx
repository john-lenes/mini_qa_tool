import React from "react";
import type { Scenario } from "../types";
import TestCaseCard from "./TestCaseCard";
import { downloadMarkdown, downloadCsv } from "../api/client";

interface TestCasePreviewProps {
  scenario: Scenario;
}

const TestCasePreview: React.FC<TestCasePreviewProps> = ({ scenario }) => {
  return (
    <div className="flex flex-col gap-4">
      {/* Scenario header */}
      <div className="bg-white rounded-xl border border-gray-200 shadow-sm p-5">
        <h2 className="text-lg font-bold text-gray-800">{scenario.title}</h2>
        <p className="text-sm text-gray-500 mt-1">{scenario.description}</p>
        {scenario.context && (
          <p className="text-xs text-gray-400 mt-1 italic">
            Contexto: {scenario.context}
          </p>
        )}

        {/* Export buttons */}
        <div className="flex gap-2 mt-4">
          <button
            onClick={() => downloadMarkdown(scenario.id)}
            className="flex items-center gap-1.5 text-sm rounded-lg border border-gray-300 px-3 py-1.5 hover:bg-gray-50 transition-colors font-medium text-gray-700"
          >
            <span>⬇</span> Exportar Markdown
          </button>
          <button
            onClick={() => downloadCsv(scenario.id)}
            className="flex items-center gap-1.5 text-sm rounded-lg border border-gray-300 px-3 py-1.5 hover:bg-gray-50 transition-colors font-medium text-gray-700"
          >
            <span>⬇</span> Exportar CSV
          </button>
        </div>
      </div>

      {/* Count summary */}
      <p className="text-xs text-gray-500 px-1">
        {scenario.test_cases.length} caso
        {scenario.test_cases.length !== 1 ? "s" : ""} gerado
        {scenario.test_cases.length !== 1 ? "s" : ""}
      </p>

      {/* Test case cards */}
      <div className="flex flex-col gap-3">
        {scenario.test_cases.map((tc, idx) => (
          <TestCaseCard key={tc.id} testCase={tc} index={idx + 1} />
        ))}
      </div>
    </div>
  );
};

export default TestCasePreview;
