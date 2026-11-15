import { useCallback, useEffect, useMemo, useRef, useState } from "react";
import type { ReactNode } from "react";
import {
  ArrowDownUp,
  ArrowRight,
  BriefcaseBusiness,
  Check,
  ChevronDown,
  CircleAlert,
  Clock3,
  FileText,
  Layers3,
  LoaderCircle,
  Search,
  ShieldCheck,
  Sparkles,
  Wallet,
  X,
} from "lucide-react";
import { api, type Job, type Proposal, type ProposalInput } from "./lib/api";

type View = "discover" | "proposals";

const money = (amount: number) =>
  new Intl.NumberFormat("en-US", { style: "currency", currency: "USD", maximumFractionDigits: 0 }).format(amount);

function App() {
  const [view, setView] = useState<View>("discover");
  const [jobs, setJobs] = useState<Job[]>([]);
  const [proposals, setProposals] = useState<Proposal[]>([]);
  const [selected, setSelected] = useState<Job | null>(null);
  const [query, setQuery] = useState("");
  const [filter, setFilter] = useState("");
  const [draft, setDraft] = useState<ProposalInput | null>(null);
  const [rate, setRate] = useState("");
  const [busy, setBusy] = useState(false);
  const [loading, setLoading] = useState(true);
  const [connected, setConnected] = useState(false);
  const [error, setError] = useState("");
  const [notice, setNotice] = useState("");
  const loadRequest = useRef(0);

  const refresh = useCallback(async () => {
    const requestId = ++loadRequest.current;
    setLoading(true);
    setError("");
    try {
      const [health, nextJobs, nextProposals] = await Promise.all([
        api.health(),
        api.jobs(query, filter),
        api.proposals(),
      ]);
      if (requestId !== loadRequest.current) return;
      setJobs(nextJobs);
      setProposals(nextProposals);
      setConnected(health.status === "ok");
      setSelected((current) => current ? nextJobs.find((job) => job.id === current.id) ?? null : null);
    } catch (reason) {
      if (requestId !== loadRequest.current) return;
      setConnected(false);
      setError(reason instanceof Error ? reason.message : "Could not connect to GigBid.");
    } finally {
      if (requestId === loadRequest.current) setLoading(false);
    }
  }, [query, filter]);

  useEffect(() => {
    void refresh();
  }, [refresh]);

  const stats = useMemo(() => ({
    opportunities: jobs.length,
    strong: jobs.filter((job) => job.recommendation === "bid").length,
    drafts: proposals.filter((proposal) => proposal.status === "drafted").length,
  }), [jobs, proposals]);

  const beginDraft = async (job: Job) => {
    setSelected(job);
    setDraft(null);
    setNotice("");
    setBusy(true);
    try {
      setDraft(await api.draftTemplate(job.id));
      setRate(String(Math.round((job.budget_min + job.budget_max) / 2)));
    } catch (reason) {
      setError(reason instanceof Error ? reason.message : "Could not prepare a draft.");
    } finally {
      setBusy(false);
    }
  };

  const saveDraft = async () => {
    if (!draft || draft.cover_letter.trim().length < 20) return;
    setBusy(true);
    setError("");
    try {
      const saved = await api.saveProposal({
        ...draft,
        proposed_rate: rate ? Number(rate) : null,
      });
      setProposals((current) => [saved, ...current.filter((item) => item.id !== saved.id)]);
      setNotice("Draft saved. Review it before approving.");
      setDraft(null);
    } catch (reason) {
      setError(reason instanceof Error ? reason.message : "Could not save your draft.");
    } finally {
      setBusy(false);
    }
  };

  const approve = async (proposal: Proposal) => {
    setBusy(true);
    setError("");
    try {
      const updated = await api.approveProposal(proposal.id);
      setProposals((current) => current.map((item) => item.id === updated.id ? updated : item));
      setNotice("Approved locally. GigBid has not sent this proposal to a client.");
    } catch (reason) {
      setError(reason instanceof Error ? reason.message : "Could not approve this draft.");
    } finally {
      setBusy(false);
    }
  };

  return (
    <div className="app-shell">
      <aside className="sidebar">
        <a className="brand" href="#" onClick={() => setView("discover")} aria-label="GigBid home">
          <span className="brand-mark"><Layers3 size={19} /></span>
          <span>gig<span>bid</span></span>
        </a>
        <div className="workspace-label">WORKSPACE</div>
        <button className={`nav-item ${view === "discover" ? "active" : ""}`} onClick={() => setView("discover")}>
          <BriefcaseBusiness size={17} /> Discover jobs <span className="nav-count">{jobs.length}</span>
        </button>
        <button className={`nav-item ${view === "proposals" ? "active" : ""}`} onClick={() => setView("proposals")}>
          <FileText size={17} /> Proposals <span className="nav-count">{proposals.length}</span>
        </button>
        <div className="sidebar-bottom">
          <div className="demo-card">
            <div className="demo-icon"><ShieldCheck size={16} /></div>
            <div>
              <strong>Safe demo mode</strong>
              <p>Drafts stay local. Nothing is sent.</p>
            </div>
          </div>
          <div className="user-chip">
            <div className="avatar">D</div>
            <div><strong>Demo freelancer</strong><small>Local profile</small></div>
            <ChevronDown size={15} className="muted" />
          </div>
        </div>
      </aside>

      <main className="main-content">
        <header className="topbar">
          <div className="breadcrumb">Workspace <span>/</span> {view === "discover" ? "Discover jobs" : "Proposals"}</div>
          <div className="topbar-right">
            <span className={`connection-dot ${connected ? "" : "disconnected"}`} />
            {connected ? "Demo marketplace connected" : "Marketplace unavailable"}
            <button className="icon-button" aria-label="Notifications"><CircleAlert size={17} /></button>
          </div>
        </header>

        <div className="page-wrap">
          <section className="welcome-row">
            <div>
              <div className="eyebrow"><Sparkles size={14} /> YOUR FREELANCE COPILOT</div>
              <h1>{view === "discover" ? "Find work that fits." : "Your proposal pipeline."}</h1>
              <p className="subheading">
                {view === "discover"
                  ? "Fictional listings with example fit and risk signals."
                  : "Review and manage your locally saved proposal drafts."}
              </p>
            </div>
            <button className="outline-button" onClick={() => void refresh()} disabled={loading}>
              {loading ? <LoaderCircle className="spin" size={16} /> : <ArrowDownUp size={16} />} Refresh
            </button>
          </section>

          <section className="stats-row" aria-label="Workspace overview">
            <Stat icon={<BriefcaseBusiness size={16} />} label="Open opportunities" value={String(stats.opportunities).padStart(2, "0")} caption="in your feed" />
            <Stat icon={<Sparkles size={16} />} label="Strong matches" value={String(stats.strong).padStart(2, "0")} caption="worth a closer look" />
            <Stat icon={<FileText size={16} />} label="Draft proposals" value={String(stats.drafts).padStart(2, "0")} caption="ready for review" />
            <Stat icon={<Wallet size={16} />} label="Connects budget" value="42" caption="demo balance" />
          </section>

          {error && <div className="alert error-alert"><CircleAlert size={17} /><span>{error}</span><button onClick={() => void refresh()}>Retry</button></div>}
          {notice && <div className="alert success-alert"><Check size={17} /><span>{notice}</span><button aria-label="Dismiss" onClick={() => setNotice("")}><X size={15} /></button></div>}

          {view === "discover" ? (
            <section className={`work-area ${selected ? "" : "no-selection"}`}>
              <div className="job-column">
                <div className="section-heading">
                  <div><h2>Demo opportunities</h2><p>Sample fit, risk, and budget signals from fictional briefs.</p></div>
                  <span className="result-count">{jobs.length} JOBS</span>
                </div>
                <div className="filter-row">
                  <label className="search-box">
                    <Search size={16} />
                    <input value={query} onChange={(event) => setQuery(event.target.value)} placeholder="Search roles, skills..." />
                    {query && <button aria-label="Clear search" onClick={() => setQuery("")}><X size={14} /></button>}
                  </label>
                  <label className="select-box">
                    <select value={filter} onChange={(event) => setFilter(event.target.value)} aria-label="Filter by recommendation">
                      <option value="">All recommendations</option>
                      <option value="bid">Strong fit</option>
                      <option value="review">Review</option>
                      <option value="skip">Skip</option>
                    </select><ChevronDown size={14} />
                  </label>
                </div>
                <div className="job-list">
                  {loading && jobs.length === 0 ? <LoadingState /> : jobs.length === 0 ? <EmptyState title="No jobs match" body="Try another search or clear the recommendation filter." /> :
                    jobs.map((job) => (
                      <JobCard key={job.id} job={job} selected={selected?.id === job.id} onSelect={() => setSelected(job)} />
                    ))}
                </div>
              </div>

              <section className="detail-column">
                {selected ? (
                  <JobDetail
                    job={selected}
                    draft={draft}
                    rate={rate}
                    busy={busy}
                    onDraft={() => void beginDraft(selected)}
                    onDraftChange={(value) => setDraft((current) => current ? { ...current, cover_letter: value, idempotency_key: crypto.randomUUID() } : current)}
                    onRateChange={(value) => {
                      setRate(value);
                      setDraft((current) => current ? { ...current, idempotency_key: crypto.randomUUID() } : current);
                    }}
                    onSave={() => void saveDraft()}
                    onClose={() => { setSelected(null); setDraft(null); }}
                  />
                ) : <EmptyDetail />}
              </section>
            </section>
          ) : (
            <ProposalList proposals={proposals} busy={busy} onApprove={(proposal) => void approve(proposal)} />
          )}

          <footer className="page-footer">
            <span><ShieldCheck size={14} /> Local demo · fictional listings</span>
            <span>Human review is required before any real-world action.</span>
          </footer>
        </div>
      </main>
    </div>
  );
}

function Stat({ icon, label, value, caption }: { icon: ReactNode; label: string; value: string; caption: string }) {
  return <article className="stat-card"><div className="stat-top"><span className="stat-icon">{icon}</span><span>{label}</span></div><div className="stat-value">{value}</div><div className="stat-caption">{caption}</div></article>;
}

function JobCard({ job, selected, onSelect }: { job: Job; selected: boolean; onSelect: () => void }) {
  const initials = job.client_name.split(/\s+/).map((part) => part[0]).join("").slice(0, 2).toUpperCase();
  return (
    <button className={`job-card ${selected ? "selected" : ""}`} onClick={onSelect}>
      <div className="job-card-top">
        <div className="client-avatar">{initials}</div>
        <span className={`recommendation ${job.recommendation}`}><i />{job.recommendation === "bid" ? "Strong fit" : job.recommendation === "review" ? "Review" : "Low fit"}</span>
      </div>
      <h3>{job.title}</h3>
      <p className="job-client">{job.client_name} <span>·</span> {job.connects} connects</p>
      <div className="skill-row">{job.skills.slice(0, 3).map((skill) => <span className="skill-tag" key={skill}>{skill}</span>)}{job.skills.length > 3 && <span className="skill-more">+{job.skills.length - 3}</span>}</div>
      <div className="job-card-bottom">
        <span className="budget">{money(job.budget_min)}–{money(job.budget_max)}</span>
        <span className={`risk ${job.risk}`}><i />{job.risk} risk</span>
      </div>
      <div className="fit-track"><span style={{ width: `${job.fit_score}%` }} /></div>
      <div className="job-card-footer"><span>Fit score</span><strong>{job.fit_score}%</strong><ArrowRight size={15} /></div>
    </button>
  );
}

function JobDetail({
  job, draft, rate, busy, onDraft, onDraftChange, onRateChange, onSave, onClose,
}: {
  job: Job;
  draft: ProposalInput | null;
  rate: string;
  busy: boolean;
  onDraft: () => void;
  onDraftChange: (value: string) => void;
  onRateChange: (value: string) => void;
  onSave: () => void;
  onClose: () => void;
}) {
  return (
    <div className="detail-panel">
      <div className="detail-header">
        <div className="eyebrow">JOB BRIEF <span className="brief-id">#{job.id.slice(-3)}</span></div>
        <button className="icon-button" onClick={onClose} aria-label="Close job details"><X size={17} /></button>
      </div>
      <h2>{job.title}</h2>
      <div className="detail-client"><div className="client-avatar small">{job.client_name.slice(0, 1)}</div><span>{job.client_name}</span><span className={`risk ${job.risk}`}><i />{job.risk} risk</span></div>
      <div className="detail-facts">
        <div><Wallet size={15} /><span><small>Budget range</small><strong>{money(job.budget_min)} – {money(job.budget_max)}</strong></span></div>
        <div><Clock3 size={15} /><span><small>Connects required</small><strong>{job.connects} connects</strong></span></div>
      </div>
      <div className="detail-section"><h3>Project overview</h3><p>{job.description}</p></div>
      <div className="detail-section"><h3>Skills & expertise</h3><div className="skill-row">{job.skills.map((skill) => <span className="skill-tag" key={skill}>{skill}</span>)}</div></div>
      {job.risk === "high" && <div className="high-risk-warning"><CircleAlert size={15} /><span><strong>High-risk listing.</strong> The brief requests a deposit and guarantees returns. GigBid recommends skipping it; never send money or account credentials.</span></div>}
      <div className="match-box">
        <div className="match-icon"><Sparkles size={16} /></div>
        <div><strong>{job.fit_score}% fit score</strong><p>{job.recommendation === "bid" ? "This opportunity aligns with your selected skills." : job.recommendation === "review" ? "Review the requirements and your evidence before deciding." : "This opportunity may not be a good fit. Take extra care before proceeding."}</p></div>
      </div>
      {draft ? (
        <div className="draft-editor">
          <label htmlFor="proposal-text">Proposal draft <span>· edit before saving</span></label>
          <textarea id="proposal-text" value={draft.cover_letter} onChange={(event) => onDraftChange(event.target.value)} rows={8} />
          <label htmlFor="proposal-rate">Proposed fixed price <span>· optional</span></label>
          <div className="rate-input"><span>$</span><input id="proposal-rate" type="number" min="1" value={rate} onChange={(event) => onRateChange(event.target.value)} /></div>
          <div className="draft-note"><ShieldCheck size={15} /> Template uses only details in the job brief. Review all wording and add only verified experience.</div>
          <div className="draft-actions"><button className="text-button" onClick={onClose}>Cancel</button><button className="primary-button" disabled={busy || draft.cover_letter.trim().length < 20} onClick={onSave}>{busy ? <LoaderCircle className="spin" size={15} /> : <FileText size={15} />} Save draft</button></div>
        </div>
      ) : (
        <div className="detail-actions">
          <button className="primary-button full" disabled={busy} onClick={onDraft}>{busy ? <LoaderCircle className="spin" size={16} /> : <Sparkles size={16} />} Prepare proposal draft</button>
          <p>Nothing is sent to the marketplace. You review and edit every draft.</p>
        </div>
      )}
    </div>
  );
}

function ProposalList({ proposals, busy, onApprove }: { proposals: Proposal[]; busy: boolean; onApprove: (proposal: Proposal) => void }) {
  if (!proposals.length) return <EmptyState title="No proposals yet" body="Choose a job in Discover and prepare a draft to see it here." />;
  return <section className="proposal-list">
    <div className="section-heading"><div><h2>Saved proposals</h2><p>All drafts are stored in your local demo database.</p></div><span className="result-count">{proposals.length} TOTAL</span></div>
    {proposals.map((proposal) => <article className="proposal-card" key={proposal.id}>
      <div className="proposal-card-head"><div className="proposal-file"><FileText size={18} /></div><div className="proposal-title"><h3>{proposal.job_title}</h3><p>Updated {new Date(proposal.updated_at).toLocaleString()}</p></div><span className={`status-pill ${proposal.status}`}>{proposal.status === "drafted" ? "Draft" : "Approved locally"}</span></div>
      <p className="proposal-excerpt">{proposal.cover_letter}</p>
      <div className="proposal-card-foot"><span>{proposal.proposed_rate ? `${money(proposal.proposed_rate)} proposed price` : "No price set"}</span>{proposal.status === "drafted" && <button className="primary-button small-button" disabled={busy} onClick={() => onApprove(proposal)}>{busy ? <LoaderCircle className="spin" size={14} /> : <Check size={14} />} Approve locally</button>}</div>
      {proposal.status === "drafted" && <div className="approval-warning"><ShieldCheck size={14} /> Local approval only — no client message or proposal is sent.</div>}
    </article>)}
  </section>;
}

function EmptyDetail() {
  return <div className="empty-detail"><div className="empty-illustration"><BriefcaseBusiness size={24} /></div><h3>Select an opportunity</h3><p>Choose a job to review its brief, fit signals, and draft options.</p></div>;
}

function LoadingState() {
  return <div className="loading-state"><LoaderCircle className="spin" size={20} /> Loading opportunities…</div>;
}

function EmptyState({ title, body }: { title: string; body: string }) {
  return <div className="empty-state"><div className="empty-illustration"><Search size={22} /></div><h3>{title}</h3><p>{body}</p></div>;
}

export default App;
