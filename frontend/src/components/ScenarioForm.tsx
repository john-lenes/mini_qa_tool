import React, { useState } from "react";
import type { CoverageType, ScenarioCreate } from "../types";

interface ScenarioFormProps {
  onSubmit: (data: ScenarioCreate) => Promise<void>;
  isLoading: boolean;
}

const COVERAGE_OPTIONS: { value: CoverageType; label: string }[] = [
  { value: "all", label: "Todos os tipos" },
  { value: "happy_path", label: "Apenas Happy Path" },
  { value: "edge_case", label: "Apenas Edge Cases" },
  { value: "negative", label: "Apenas Negativos" },
];

const ScenarioForm: React.FC<ScenarioFormProps> = ({ onSubmit, isLoading }) => {
  const [title, setTitle] = useState("");
  const [description, setDescription] = useState("");
  const [context, setContext] = useState("");
  const [coverageType, setCoverageType] = useState<CoverageType>("all");
  const [errors, setErrors] = useState<Record<string, string>>({});

  const validate = (): boolean => {
    const newErrors: Record<string, string> = {};
    if (!title.trim()) newErrors.title = "Título é obrigatório.";
    if (!description.trim()) newErrors.description = "Descrição é obrigatória.";
    setErrors(newErrors);
    return Object.keys(newErrors).length === 0;
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!validate()) return;
    await onSubmit({
      title: title.trim(),
      description: description.trim(),
      context: context.trim() || undefined,
      coverage_type: coverageType,
    });
  };

  const inputBase =
    "w-full rounded-lg border border-gray-300 px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-indigo-400 bg-white";
  const errorClass = "border-red-400 focus:ring-red-400";

  return (
    <form onSubmit={handleSubmit} className="flex flex-col gap-4">
      {/* Title */}
      <div>
        <label className="block text-sm font-medium text-gray-700 mb-1">
          Título <span className="text-red-500">*</span>
        </label>
        <input
          type="text"
          value={title}
          onChange={(e) => setTitle(e.target.value)}
          placeholder="Ex: Login de usuário com credenciais válidas"
          className={`${inputBase} ${errors.title ? errorClass : ""}`}
        />
        {errors.title && (
          <p className="mt-1 text-xs text-red-500">{errors.title}</p>
        )}
      </div>

      {/* Description */}
      <div>
        <label className="block text-sm font-medium text-gray-700 mb-1">
          Descrição do cenário <span className="text-red-500">*</span>
        </label>
        <textarea
          value={description}
          onChange={(e) => setDescription(e.target.value)}
          placeholder="Ex: O usuário tenta fazer login com email e senha válidos no sistema..."
          rows={3}
          className={`${inputBase} resize-none ${errors.description ? errorClass : ""}`}
        />
        {errors.description && (
          <p className="mt-1 text-xs text-red-500">{errors.description}</p>
        )}
      </div>

      {/* Context */}
      <div>
        <label className="block text-sm font-medium text-gray-700 mb-1">
          Contexto adicional{" "}
          <span className="text-gray-400 font-normal">(opcional)</span>
        </label>
        <textarea
          value={context}
          onChange={(e) => setContext(e.target.value)}
          placeholder="Ex: Autenticação via JWT, máximo 3 tentativas, usuário pode ser admin ou cliente"
          rows={2}
          className={`${inputBase} resize-none`}
        />
      </div>

      {/* Coverage type */}
      <div>
        <label className="block text-sm font-medium text-gray-700 mb-1">
          Tipo de cobertura
        </label>
        <select
          value={coverageType}
          onChange={(e) => setCoverageType(e.target.value as CoverageType)}
          className={inputBase}
        >
          {COVERAGE_OPTIONS.map((o) => (
            <option key={o.value} value={o.value}>
              {o.label}
            </option>
          ))}
        </select>
      </div>

      <button
        type="submit"
        disabled={isLoading}
        className="mt-1 rounded-lg bg-indigo-600 hover:bg-indigo-700 disabled:bg-indigo-300 text-white font-semibold py-2.5 text-sm transition-colors"
      >
        {isLoading ? "Gerando..." : "Gerar Casos de Teste"}
      </button>
    </form>
  );
};

export default ScenarioForm;
