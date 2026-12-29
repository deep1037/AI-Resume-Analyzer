import { useState } from 'react';

type Analysis = {
  ats_score: number;
  keyword_similarity: number;
  word_count: number;
  matched_skills: string[];
  missing_skills: string[];
  strengths: string[];
  weaknesses: string[];
  recommendations: string[];
  detected_sections: string[];
};

const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000';

function App() {
  const [resumeText, setResumeText] = useState('');
  const [jobDescription, setJobDescription] = useState('');
  const [file, setFile] = useState<File | null>(null);
  const [result, setResult] = useState<Analysis | null>(null);
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(false);

  async function analyze() {
    setLoading(true);
    setError('');
    setResult(null);
    try {
      const endpoint = file ? `${API_URL}/api/upload` : `${API_URL}/api/analyze`;
      const response = file
        ? await (async () => {
            const form = new FormData();
            form.append('file', file);
            if (jobDescription) form.append('job_description', jobDescription);
            return fetch(endpoint, { method: 'POST', body: form });
          })()
        : await fetch(endpoint, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ resume_text: resumeText, job_description: jobDescription }),
          });
      const payload = await response.json();
      if (!response.ok) throw new Error(payload.detail || 'Analysis failed.');
      setResult(payload);
    } catch (caught) {
      setError(caught instanceof Error ? caught.message : 'Analysis failed.');
    } finally {
      setLoading(false);
    }
  }

  return (
    <main className="min-h-screen px-5 py-10 md:px-10">
      <div className="mx-auto max-w-6xl">
        <header className="mb-8 flex items-center justify-between">
          <div>
            <p className="text-sm font-semibold uppercase tracking-[0.25em] text-cyan-400">Career Intelligence</p>
            <h1 className="mt-2 text-3xl font-bold text-white md:text-5xl">AI Resume Analyzer</h1>
          </div>
          <span className="rounded-full border border-emerald-400/30 bg-emerald-400/10 px-4 py-2 text-sm text-emerald-300">ATS-ready</span>
        </header>
        <section className="grid gap-6 lg:grid-cols-2">
          <div className="glass rounded-3xl p-6">
            <label className="mb-3 block text-sm font-semibold text-slate-200">Resume PDF or DOCX</label>
            <input type="file" accept=".pdf,.docx" onChange={(event) => setFile(event.target.files?.[0] || null)} className="mb-5 w-full rounded-xl border border-slate-700 bg-slate-950/50 p-3 text-sm text-slate-300" />
            <label className="mb-3 block text-sm font-semibold text-slate-200">Or paste resume text</label>
            <textarea value={resumeText} onChange={(event) => setResumeText(event.target.value)} placeholder="Paste at least 20 characters..." className="h-52 w-full resize-none rounded-xl border border-slate-700 bg-slate-950/50 p-4 text-sm text-white outline-none focus:border-cyan-400" />
          </div>
          <div className="glass rounded-3xl p-6">
            <label className="mb-3 block text-sm font-semibold text-slate-200">Target job description</label>
            <textarea value={jobDescription} onChange={(event) => setJobDescription(event.target.value)} placeholder="Paste the role requirements..." className="h-52 w-full resize-none rounded-xl border border-slate-700 bg-slate-950/50 p-4 text-sm text-white outline-none focus:border-cyan-400" />
            <button onClick={analyze} disabled={loading || (!file && resumeText.trim().length < 20)} className="mt-5 w-full rounded-xl bg-gradient-to-r from-cyan-500 to-blue-600 px-5 py-3 font-bold text-white disabled:cursor-not-allowed disabled:opacity-50">
              {loading ? 'Analyzing...' : 'Analyze Resume'}
            </button>
            {error && <p role="alert" className="mt-4 rounded-xl border border-red-500/30 bg-red-500/10 p-3 text-sm text-red-300">{error}</p>}
          </div>
        </section>
        {result && (
          <section className="mt-6 grid gap-6 lg:grid-cols-3">
            <ScoreCard label="ATS Score" score={result.ats_score} />
            <ScoreCard label="Job Match" score={result.keyword_similarity} />
            <div className="glass rounded-3xl p-6">
              <p className="text-sm text-slate-400">Resume details</p>
              <p className="mt-2 text-3xl font-bold text-white">{result.word_count}</p>
              <p className="text-sm text-slate-400">words detected</p>
              <div className="mt-4 flex flex-wrap gap-2">{result.detected_sections.map((section) => <span key={section} className="rounded-full bg-slate-800 px-3 py-1 text-xs capitalize text-slate-300">{section}</span>)}</div>
            </div>
            <InsightCard title="Matched skills" items={result.matched_skills} tone="cyan" />
            <InsightCard title="Missing skills" items={result.missing_skills} tone="amber" />
            <InsightCard title="Strengths" items={result.strengths} tone="emerald" />
            <InsightCard title="Weaknesses" items={result.weaknesses} tone="rose" />
            <InsightCard title="Recommendations" items={result.recommendations} tone="blue" />
          </section>
        )}
      </div>
    </main>
  );
}

function ScoreCard({ label, score }: { label: string; score: number }) {
  return (
    <div className="glass rounded-3xl p-6">
      <p className="text-sm text-slate-400">{label}</p>
      <p className="mt-2 text-5xl font-bold text-white">{score}<span className="text-xl text-slate-500">/100</span></p>
      <div className="mt-5 h-2 overflow-hidden rounded-full bg-slate-800"><div className="h-full rounded-full bg-gradient-to-r from-cyan-400 to-blue-500" style={{ width: `${score}%` }} /></div>
    </div>
  );
}

function InsightCard({ title, items, tone }: { title: string; items: string[]; tone: string }) {
  const classes: Record<string, string> = { cyan: 'text-cyan-300', amber: 'text-amber-300', emerald: 'text-emerald-300', rose: 'text-rose-300', blue: 'text-blue-300' };
  return (
    <div className={`glass rounded-3xl p-6 ${classes[tone]}`}>
      <h2 className="text-lg font-bold">{title}</h2>
      {items.length ? <ul className="mt-4 space-y-2 text-sm text-slate-300">{items.map((item) => <li key={item}>• {item}</li>)}</ul> : <p className="mt-4 text-sm text-slate-500">None detected.</p>}
    </div>
  );
}

export default App;
