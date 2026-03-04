import { useState, useEffect, useCallback } from "react";
import type { Scenario, ScenarioCreate, ScenarioSummary } from "./types";
import {
  createScenario,
  listScenarios,
  getScenario,
  deleteScenario,
} from "./api/client";
import ScenarioForm from "./components/ScenarioForm";
import ScenarioList from "./components/ScenarioList";
import TestCasePreview from "./components/TestCasePreview";

function App() {
  const [scenarios, setScenarios] = useState<ScenarioSummary[]>([]);
  const [activeScenario, setActiveScenario] = useState<Scenario | null>(null);
  const [isCreating, setIsCreating] = useState(false);
  const [errorMessage, setErrorMessage] = useState<string | null>(null);

  // Load scenario summaries on mount and after mutations
  const refreshList = useCallback(async () => {
    try {
      const data = await listScenarios();
      setScenarios(data);
    } catch {
      setErrorMessage("Não foi possível carregar os cenários. Verifique se o backend está rodando.");
    }
  }, []);

  useEffect(() => {
    refreshList();
  }, [refreshList]);

  const handleCreate = async (data: ScenarioCreate) => {
    setIsCreating(true);
    setErrorMessage(null);
    try {
      const scenario = await createScenario(data);
      setActiveScenario(scenario);
      await refreshList();
    } catch {
      setErrorMessage("Erro ao gerar casos de teste. Tente novamente.");
    } finally {
      setIsCreating(false);
    }
  };

  const handleSelect = async (id: number) => {
    setErrorMessage(null);
    try {
      const scenario = await getScenario(id);
      setActiveScenario(scenario);
    } catch {
      setErrorMessage("Não foi possível carregar o cenário.");
    }
  };

  const handleDelete = async (id: number) => {
    if (!window.confirm("Excluir este cenário e todos os seus casos de teste?")) return;
    try {
      await deleteScenario(id);
      if (activeScenario?.id === id) setActiveScenario(null);
      await refreshList();
    } catch {
      setErrorMessage("Erro ao excluir o cenário.");
    }
  };

  return (
    <div className="min-h-screen bg-gray-50 flex flex-col">
      {/* Top bar */}
      <header className="bg-indigo-700 text-white px-6 py-4 shadow-md">
        <div className="max-w-7xl mx-auto flex items-center gap-3">
          <span className="text-2xl">🧪</span>
          <div>
            <h1 className="text-xl font-bold leading-tight">Mini QA Tool</h1>
            <p className="text-indigo-200 text-xs">
              Gerador de casos de teste Given / When / Then
            </p>
          </div>
        </div>
      </header>

      <div className="flex flex-1 max-w-7xl mx-auto w-full px-4 py-6 gap-6">
        {/* Sidebar */}
        <aside className="w-64 flex-shrink-0 flex flex-col gap-4">
          {/* Form panel */}
          <div className="bg-white rounded-xl border border-gray-200 shadow-sm p-5">
            <h2 className="text-sm font-semibold text-gray-700 mb-4 uppercase tracking-wide">
              Novo Cenário
            </h2>
            <ScenarioForm onSubmit={handleCreate} isLoading={isCreating} />
          </div>

          {/* Saved scenarios */}
          <div className="bg-white rounded-xl border border-gray-200 shadow-sm p-5 flex-1">
            <h2 className="text-sm font-semibold text-gray-700 mb-3 uppercase tracking-wide">
              Cenários Salvos
            </h2>
            <ScenarioList
              scenarios={scenarios}
              activeId={activeScenario?.id ?? null}
              onSelect={handleSelect}
              onDelete={handleDelete}
            />
          </div>
        </aside>

        {/* Main content area */}
        <main className="flex-1 min-w-0">
          {errorMessage && (
            <div className="mb-4 rounded-lg bg-red-50 border border-red-200 text-red-700 text-sm px-4 py-3 flex items-start gap-2">
              <span className="mt-0.5">⚠</span>
              <span>{errorMessage}</span>
            </div>
          )}

          {activeScenario ? (
            <TestCasePreview scenario={activeScenario} />
          ) : (
            <div className="flex flex-col items-center justify-center h-full text-center py-24 text-gray-400">
              <span className="text-5xl mb-4">📋</span>
              <p className="text-base font-medium">
                Crie um cenário para visualizar os casos de teste
              </p>
              <p className="text-sm mt-1">
                Ou selecione um cenário existente na lista ao lado
              </p>
            </div>
          )}
        </main>
      </div>
    </div>
  );
}

export default App;
