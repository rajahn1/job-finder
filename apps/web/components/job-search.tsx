"use client";

import { FormEvent, useEffect, useMemo, useState } from "react";

const API_URL = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";
const MAX_TECHNOLOGIES = 4;

type Technology = {
  id: string;
  label: string;
};

type WorkMode = "remote" | "hybrid" | "on-site" | "unspecified";

type Job = {
  id: string;
  source: string;
  title: string;
  company: string;
  location: string;
  work_mode: WorkMode;
  description: string;
  apply_url: string;
  published_at: string | null;
};

type SourceStatus = {
  source: string;
  status: "ok" | "error" | "timeout";
  jobs_found: number;
  message: string | null;
};

type SearchResponse = {
  jobs: Job[];
  sources: SourceStatus[];
  technologies: Technology[];
  duration_ms: number;
};

const WORK_MODES: ReadonlyArray<{ value: "all" | WorkMode; label: string }> = [
  { value: "all", label: "Todos" },
  { value: "remote", label: "Remoto" },
  { value: "hybrid", label: "Híbrido" },
  { value: "on-site", label: "Presencial" },
];

const MODE_LABELS: Record<WorkMode, string> = {
  remote: "Remoto",
  hybrid: "Híbrido",
  "on-site": "Presencial",
  unspecified: "Não informado",
};

export function JobSearch() {
  const [catalog, setCatalog] = useState<Technology[]>([]);
  const [selected, setSelected] = useState<Technology[]>([]);
  const [country, setCountry] = useState("Brasil");
  const [workMode, setWorkMode] = useState<"all" | WorkMode>("all");
  const [result, setResult] = useState<SearchResponse | null>(null);
  const [loading, setLoading] = useState(false);
  const [catalogError, setCatalogError] = useState(false);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    const controller = new AbortController();
    fetch(`${API_URL}/api/v1/metadata/technologies`, { signal: controller.signal })
      .then((response) => {
        if (!response.ok) throw new Error("metadata");
        return response.json() as Promise<Technology[]>;
      })
      .then(setCatalog)
      .catch((reason: unknown) => {
        if (reason instanceof DOMException && reason.name === "AbortError") return;
        setCatalogError(true);
      });
    return () => controller.abort();
  }, []);

  const visibleJobs = useMemo(() => {
    if (!result) return [];
    if (workMode === "all") return result.jobs;
    return result.jobs.filter((job) => job.work_mode === workMode);
  }, [result, workMode]);

  function addTechnology(technologyId: string) {
    const technology = catalog.find((item) => item.id === technologyId);
    if (!technology || selected.some((item) => item.id === technology.id)) return;
    if (selected.length >= MAX_TECHNOLOGIES) return;
    setSelected((items) => [...items, technology]);
  }

  function removeTechnology(technologyId: string) {
    setSelected((items) => items.filter((item) => item.id !== technologyId));
  }

  async function submitSearch(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    if (selected.length === 0 || !country.trim()) return;

    setLoading(true);
    setError(null);
    setResult(null);
    setWorkMode("all");
    const controller = new AbortController();
    const timeout = window.setTimeout(() => controller.abort(), 25_000);
    try {
      const response = await fetch(`${API_URL}/api/v1/jobs/search`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          technologies: selected.map((technology) => technology.id),
          country: country.trim(),
        }),
        signal: controller.signal,
      });
      if (!response.ok) throw new Error("search");
      setResult(await response.json() as SearchResponse);
    } catch (reason: unknown) {
      const timedOut = reason instanceof DOMException && reason.name === "AbortError";
      setError(
        timedOut
          ? "A busca demorou mais que o esperado. Tente novamente em instantes."
          : "Não foi possível concluir a busca. Confirme se a API está disponível.",
      );
    } finally {
      window.clearTimeout(timeout);
      setLoading(false);
    }
  }

  const availableCatalog = catalog.filter(
    (technology) => !selected.some((item) => item.id === technology.id),
  );

  return (
    <section className="searchSection" aria-labelledby="search-title">
      <form className="searchPanel" onSubmit={submitSearch}>
        <div className="stepLabel"><span>01</span> Defina sua busca</div>
        <h2 id="search-title">Qual é a sua stack?</h2>
        <p className="fieldHint">Todas as tecnologias escolhidas precisam aparecer na vaga.</p>

        <div className="formGrid">
          <div className="field fieldWide">
            <label htmlFor="technology">Tecnologias</label>
            <select
              id="technology"
              value=""
              onChange={(event) => addTechnology(event.target.value)}
              disabled={catalog.length === 0 || selected.length >= MAX_TECHNOLOGIES}
            >
              <option value="">
                {selected.length >= MAX_TECHNOLOGIES
                  ? "Limite de 4 tecnologias"
                  : "Selecione uma tecnologia"}
              </option>
              {availableCatalog.map((technology) => (
                <option key={technology.id} value={technology.id}>{technology.label}</option>
              ))}
            </select>
            {catalogError && (
              <span className="fieldError" role="alert">Não foi possível carregar a lista.</span>
            )}
            <div className="chips" aria-live="polite">
              {selected.map((technology) => (
                <button
                  className="chip"
                  key={technology.id}
                  type="button"
                  onClick={() => removeTechnology(technology.id)}
                  aria-label={`Remover ${technology.label}`}
                >
                  {technology.label}<span aria-hidden="true">×</span>
                </button>
              ))}
            </div>
          </div>

          <div className="field">
            <label htmlFor="country">País</label>
            <input
              id="country"
              value={country}
              onChange={(event) => setCountry(event.target.value)}
              list="countries"
              maxLength={80}
              required
            />
            <datalist id="countries">
              <option value="Brasil" />
              <option value="Portugal" />
              <option value="Estados Unidos" />
              <option value="Canadá" />
              <option value="Alemanha" />
              <option value="Espanha" />
            </datalist>
          </div>

          <button className="searchButton" type="submit" disabled={loading || selected.length === 0}>
            {loading ? <span className="spinner" aria-hidden="true" /> : <span aria-hidden="true">↗</span>}
            {loading ? "Buscando vagas…" : "Buscar vagas agora"}
          </button>
        </div>
      </form>

      {loading && <LoadingState />}
      {error && <div className="message errorMessage" role="alert">{error}</div>}
      {result && (
        <div className="results" aria-live="polite">
          <div className="resultsHeader">
            <div>
              <div className="stepLabel"><span>02</span> Oportunidades encontradas</div>
              <h2>{result.jobs.length} {result.jobs.length === 1 ? "vaga compatível" : "vagas compatíveis"}</h2>
              <p>Busca concluída em {(result.duration_ms / 1000).toFixed(1)}s.</p>
            </div>
            <div className="modeFilters" aria-label="Filtrar por modelo de trabalho">
              {WORK_MODES.map((mode) => (
                <button
                  key={mode.value}
                  type="button"
                  className={workMode === mode.value ? "active" : ""}
                  onClick={() => setWorkMode(mode.value)}
                  aria-pressed={workMode === mode.value}
                >
                  {mode.label}
                </button>
              ))}
            </div>
          </div>

          <SourceNotices sources={result.sources} />

          {visibleJobs.length > 0 ? (
            <div className="jobList">
              {visibleJobs.map((job, index) => <JobCard key={job.id} job={job} index={index} />)}
            </div>
          ) : (
            <div className="emptyState">
              <strong>Nenhuma vaga neste modelo de trabalho.</strong>
              <span>Experimente outro filtro ou faça uma nova busca.</span>
            </div>
          )}
        </div>
      )}
    </section>
  );
}

function SourceNotices({ sources }: { sources: SourceStatus[] }) {
  const warnings = sources.filter((source) => source.status !== "ok");
  if (warnings.length === 0) return null;
  return (
    <div className="sourceNotice" role="status">
      <strong>Busca parcial:</strong>{" "}
      {warnings.map((source) => `${source.source}: ${source.message}`).join(" · ")}
    </div>
  );
}

function JobCard({ job, index }: { job: Job; index: number }) {
  const published = job.published_at
    ? new Intl.DateTimeFormat("pt-BR", { day: "2-digit", month: "short" }).format(new Date(job.published_at))
    : null;
  return (
    <article className="jobCard">
      <span className="jobIndex" aria-hidden="true">{String(index + 1).padStart(2, "0")}</span>
      <div className="jobMain">
        <div className="jobMeta">
          <span>{job.source}</span>
          <span>{MODE_LABELS[job.work_mode]}</span>
          {published && <span>Publicada em {published}</span>}
        </div>
        <h3>{job.title}</h3>
        <p className="company">{job.company}</p>
        <p className="location"><span aria-hidden="true">⌖</span>{job.location}</p>
      </div>
      <a className="applyLink" href={job.apply_url} target="_blank" rel="noreferrer">
        Ver vaga <span aria-hidden="true">↗</span>
      </a>
    </article>
  );
}

function LoadingState() {
  return (
    <div className="loadingState" role="status">
      <div className="pulseLine" />
      <div className="pulseLine short" />
      <p>Consultando Gupy e páginas públicas de empresas. Isso pode levar até 20 segundos.</p>
    </div>
  );
}

