import React from "react";
import type { TestCase } from "../types";
import TypeBadge from "./TypeBadge";

interface TestCaseCardProps {
  testCase: TestCase;
  index: number;
}

const TestCaseCard: React.FC<TestCaseCardProps> = ({ testCase, index }) => {
  return (
    <div className="bg-white rounded-xl border border-gray-200 shadow-sm p-5 flex flex-col gap-3">
      {/* Header */}
      <div className="flex items-center justify-between">
        <span className="text-sm font-mono text-gray-400">
          CT-{String(index).padStart(2, "0")}
        </span>
        <TypeBadge type={testCase.type} />
      </div>

      {/* Given / When / Then */}
      <div className="space-y-2 text-sm">
        <div className="flex gap-2">
          <span className="font-bold text-indigo-600 min-w-[52px]">Given</span>
          <span className="text-gray-700">{testCase.given}</span>
        </div>
        <div className="flex gap-2">
          <span className="font-bold text-purple-600 min-w-[52px]">When</span>
          <span className="text-gray-700">{testCase.when}</span>
        </div>
        <div className="flex gap-2">
          <span className="font-bold text-teal-600 min-w-[52px]">Then</span>
          <span className="text-gray-700">{testCase.then}</span>
        </div>
      </div>
    </div>
  );
};

export default TestCaseCard;
