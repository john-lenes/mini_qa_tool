import React from "react";
import type { TestCaseType } from "../types";

interface BadgeProps {
  type: TestCaseType;
}

const CONFIG: Record<TestCaseType, { label: string; classes: string }> = {
  happy_path: {
    label: "Happy Path",
    classes: "bg-green-100 text-green-800 border border-green-300",
  },
  edge_case: {
    label: "Edge Case",
    classes: "bg-yellow-100 text-yellow-800 border border-yellow-300",
  },
  negative: {
    label: "Negative",
    classes: "bg-red-100 text-red-800 border border-red-300",
  },
};

const TypeBadge: React.FC<BadgeProps> = ({ type }) => {
  const { label, classes } = CONFIG[type];
  return (
    <span className={`inline-block text-xs font-semibold px-2 py-0.5 rounded-full ${classes}`}>
      {label}
    </span>
  );
};

export default TypeBadge;
