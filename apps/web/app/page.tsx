import { JobSearch } from "@/components/job-search";

export default function Home() {
  return (
    <main>
      <header className="topbar">
        <a className="brand" href="#top" aria-label="VagaCerta, início">
          <span className="brandMark" aria-hidden="true">V</span>
          VagaCerta
        </a>
        <span className="topbarNote">Busca ao vivo · sem cadastro</span>
      </header>

      <section className="hero" id="top">
        <div className="eyebrow">Vagas tech, sem ruído</div>
        <h1>Encontre a vaga certa.<br /><em>Candidate-se hoje.</em></h1>
        <p className="heroCopy">
          Escolha sua stack e busque até 20 oportunidades diretamente nas fontes públicas.
          Nada é salvo depois que você fecha a página.
        </p>
      </section>

      <JobSearch />

      <footer>
        <p>VagaCerta reúne links públicos. A candidatura acontece no site da empresa.</p>
      </footer>
    </main>
  );
}

