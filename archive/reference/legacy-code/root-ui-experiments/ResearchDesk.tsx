import { useMemo, useState } from 'react'
import {
  AlertTriangle,
  ArrowRight,
  Bell,
  BookOpen,
  Building2,
  Check,
  ChevronDown,
  FileSearch,
  Gauge,
  Landmark,
  Library,
  ListChecks,
  Search,
  ShieldCheck,
  SlidersHorizontal,
  Sparkles,
  TrendingUp,
} from 'lucide-react'
import { useNavigate } from 'react-router-dom'
import { INDUSTRIAL_COMPANIES } from '../data.js'
import { getFinancialSnapshot, getHealthMetrics, scoreCompany } from '../engine.js'
import { compactPeso, PageHeading, panel } from '../format'
import { useResearch } from '../ResearchContext'
import { cn } from '@/lib/utils'

const STARTER_UNIVERSE = [
  { label: 'REIT income', count: 12, tone: 'Dividend-first', color: '#0f766e' },
  { label: 'PSEi core', count: 30, tone: 'Large, followed names', color: '#2563eb' },
  { label: 'Banks', count: 8, tone: 'Capital and credit quality', color: '#7c2d12' },
  { label: 'Power & utilities', count: 10, tone: 'Cash flow and debt', color: '#a16207' },
]

const WORKFLOW = [
  { icon: FileSearch, title: 'Read the filing', copy: 'Extract only investor-useful line items and cite the exact source.' },
  { icon: ListChecks, title: 'Run the checklist', copy: 'Separate business quality, debt, cash flow, and dividend sustainability.' },
  { icon: BookOpen, title: 'Explain plainly', copy: 'Turn the filing into beginner language without making a buy/sell call.' },
]

const DISCLOSURES = [
  { symbol: 'RCR', type: 'Cash dividend', note: 'Explain payout date, yield math, and what the board approved.', severity: 'Income' },
  { symbol: 'BDO', type: 'Director shareholding', note: 'Low urgency, archive under governance monitoring.', severity: 'Governance' },
  { symbol: 'MWIDE', type: 'Material information', note: 'Summarize what changed and whether debt/cash flow may be affected.', severity: 'Watch' },
]

export default function ResearchDesk() {
  const navigate = useNavigate()
  const { risk, setSelectedSymbol } = useResearch()
  const activeRisk = risk ?? 3
  const [selectedSymbol, selectSymbol] = useState('SCC')
  const [mode, setMode] = useState<'beginner' | 'income' | 'risk'>('beginner')
  const company = INDUSTRIAL_COMPANIES.find((item) => item.symbol === selectedSymbol) ?? INDUSTRIAL_COMPANIES[0]
  const financials = getFinancialSnapshot(company)
  const score = scoreCompany(company, activeRisk)
  const health = getHealthMetrics(company, activeRisk)
  const signals = useMemo(() => [...health.pnl, ...health.balance].filter((item) => item.status !== 'unavailable'), [health])
  const passCount = signals.filter((item) => item.status === 'pass').length
  const watchCount = signals.filter((item) => item.status === 'watch').length

  function openBrief() {
    setSelectedSymbol(company.symbol)
    navigate('/brief')
  }

  return (
    <>
      <PageHeading
        eyebrow="Product mock-up"
        title="Understand Philippine stocks before you buy them."
        description="A filing-based research desk for beginners. No historical price charts, no live quotes, no black-box prediction."
      >
        <div className="flex w-full flex-col gap-2 sm:w-auto sm:flex-row">
          <button className="flex h-11 items-center justify-center gap-2 rounded-xl border border-[var(--app-border)] bg-[var(--app-surface)] px-4 text-xs font-bold">
            <Bell className="h-4 w-4" /> Disclosure alerts
          </button>
          <button onClick={openBrief} className="flex h-11 items-center justify-center gap-2 rounded-xl bg-[var(--app-text)] px-4 text-xs font-bold text-[var(--app-bg)]">
            <Sparkles className="h-4 w-4" /> Generate brief
          </button>
        </div>
      </PageHeading>

      <section className="grid gap-5 xl:grid-cols-[minmax(0,1.08fr)_minmax(360px,.92fr)]">
        <div className="rounded-[24px] border border-[var(--app-border)] bg-[var(--app-feature)] p-5 shadow-[0_18px_50px_var(--app-shadow)] sm:p-7">
          <div className="flex flex-col gap-4 md:flex-row md:items-start md:justify-between">
            <div>
              <span className="inline-flex items-center gap-2 rounded-lg border border-[var(--app-border)] bg-[var(--app-surface)] px-3 py-2 text-[9px] font-bold uppercase tracking-[.14em] text-[var(--app-muted)]">
                <ShieldCheck className="h-3.5 w-3.5" /> License-light wedge
              </span>
              <h2 className="mt-5 max-w-2xl text-3xl font-semibold leading-[1.03] tracking-[-.04em] sm:text-5xl">
                Company explainability, not market-data replication.
              </h2>
              <p className="mt-4 max-w-2xl text-sm leading-relaxed text-[var(--app-muted)]">
                The app focuses on filings, dividends, risk notes, and plain-English checklists so beginners can understand a business before opening their broker app.
              </p>
            </div>
            <div className="grid min-w-[190px] grid-cols-2 gap-2 rounded-2xl border border-[var(--app-border)] bg-[var(--app-surface)] p-3">
              <Metric label="Companies" value="30" detail="starter universe" />
              <Metric label="Charts" value="0" detail="licensed prices" />
              <Metric label="Fields" value="32" detail="per company" />
              <Metric label="Review" value="Yes" detail="source cited" />
            </div>
          </div>

          <div className="mt-8 grid gap-3 md:grid-cols-3">
            {WORKFLOW.map(({ icon: Icon, title, copy }, index) => (
              <article key={title} className="rounded-2xl border border-[var(--app-border)] bg-[var(--app-surface)] p-4">
                <div className="flex items-center justify-between">
                  <span className="grid h-10 w-10 place-items-center rounded-xl text-white" style={{ background: ['#0f766e', '#2563eb', '#a16207'][index] }}>
                    <Icon className="h-5 w-5" />
                  </span>
                  <span className="font-serif text-lg text-[var(--app-muted)]">0{index + 1}</span>
                </div>
                <h3 className="mt-4 text-sm font-bold">{title}</h3>
                <p className="mt-2 text-xs leading-relaxed text-[var(--app-muted)]">{copy}</p>
              </article>
            ))}
          </div>
        </div>

        <aside className={cn(panel, 'overflow-hidden')}>
          <div className="flex items-center justify-between border-b border-[var(--app-border)] px-5 py-4">
            <div>
              <p className="text-[9px] font-bold uppercase tracking-[.14em] text-[var(--app-muted)]">Starter universe</p>
              <h2 className="mt-1 text-lg font-bold">Start where beginners care</h2>
            </div>
            <button className="grid h-10 w-10 place-items-center rounded-xl border border-[var(--app-border)]" title="Filter universe">
              <SlidersHorizontal className="h-4 w-4" />
            </button>
          </div>
          <div className="grid gap-2 p-5">
            {STARTER_UNIVERSE.map((item) => (
              <button key={item.label} className="grid grid-cols-[10px_1fr_auto] items-center gap-3 rounded-2xl border border-[var(--app-border)] bg-[var(--app-bg)] p-3 text-left">
                <span className="h-10 rounded-full" style={{ background: item.color }} />
                <span>
                  <strong className="block text-sm">{item.label}</strong>
                  <small className="text-[11px] text-[var(--app-muted)]">{item.tone}</small>
                </span>
                <span className="rounded-lg bg-[var(--app-subtle)] px-2.5 py-1.5 text-[10px] font-bold">{item.count} names</span>
              </button>
            ))}
          </div>
        </aside>
      </section>

      <section className="mt-6 grid gap-5 xl:grid-cols-[360px_minmax(0,1fr)]">
        <aside className={cn(panel, 'overflow-hidden')}>
          <div className="border-b border-[var(--app-border)] p-5">
            <label className="relative block">
              <Search className="absolute left-3 top-1/2 h-4 w-4 -translate-y-1/2 text-[var(--app-muted)]" />
              <input className="h-11 w-full rounded-xl border border-[var(--app-border)] bg-[var(--app-bg)] pl-10 pr-3 text-sm outline-none focus:ring-2 focus:ring-[var(--app-text)]/20" placeholder="Search covered stocks" />
            </label>
          </div>
          <div className="divide-y divide-[var(--app-border)]">
            {INDUSTRIAL_COMPANIES.map((item) => {
              const selected = item.symbol === company.symbol
              const itemScore = scoreCompany(item, activeRisk)
              return (
                <button
                  key={item.symbol}
                  onClick={() => selectSymbol(item.symbol)}
                  className={cn('grid w-full grid-cols-[42px_1fr_auto] items-center gap-3 p-4 text-left', selected && 'bg-[var(--app-subtle)]')}
                >
                  <span className="grid h-10 w-10 place-items-center rounded-xl text-[11px] font-extrabold text-white" style={{ background: item.color }}>{item.symbol.slice(0, 2)}</span>
                  <span className="min-w-0">
                    <strong className="block text-sm">{item.symbol}</strong>
                    <small className="block truncate text-[11px] text-[var(--app-muted)]">{item.shortName}</small>
                  </span>
                  <span className="font-serif text-xl">{itemScore}</span>
                </button>
              )
            })}
          </div>
        </aside>

        <div className={cn(panel, 'overflow-hidden')}>
          <div className="grid gap-5 border-b border-[var(--app-border)] p-5 lg:grid-cols-[1fr_auto] lg:p-7">
            <div className="flex gap-4">
              <span className="grid h-14 w-14 shrink-0 place-items-center rounded-2xl text-sm font-extrabold text-white" style={{ background: company.color }}>{company.symbol.slice(0, 2)}</span>
              <div>
                <p className="text-[10px] font-bold uppercase tracking-[.14em] text-[var(--app-muted)]">{company.subsector}</p>
                <h2 className="mt-1 text-2xl font-semibold tracking-[-.03em]">{company.name}</h2>
                <p className="mt-2 max-w-3xl text-sm leading-relaxed text-[var(--app-muted)]">{company.insight}</p>
              </div>
            </div>
            <div className="grid grid-cols-3 gap-2 lg:w-[320px]">
              <Metric label="Score" value={String(score)} detail="/100" />
              <Metric label="Pass" value={String(passCount)} detail="checks" />
              <Metric label="Watch" value={String(watchCount)} detail="items" />
            </div>
          </div>

          <div className="grid border-b border-[var(--app-border)] md:grid-cols-3">
            <ModeButton active={mode === 'beginner'} icon={Library} label="Beginner view" onClick={() => setMode('beginner')} />
            <ModeButton active={mode === 'income'} icon={Landmark} label="Income view" onClick={() => setMode('income')} />
            <ModeButton active={mode === 'risk'} icon={Gauge} label="Risk view" onClick={() => setMode('risk')} />
          </div>

          <div className="grid gap-6 p-5 lg:grid-cols-[minmax(0,1fr)_320px] lg:p-7">
            <div>
              <div className="grid gap-3 sm:grid-cols-3">
                <Fact label={`Revenue · ${financials.period}`} value={compactPeso(financials.revenue)} />
                <Fact label={`Net income · ${financials.period}`} value={compactPeso(financials.netIncome)} />
                <Fact label={`Debt · ${financials.period}`} value={compactPeso(financials.debt)} />
              </div>

              <div className="mt-6 rounded-2xl border border-[var(--app-border)] bg-[var(--app-bg)] p-4">
                <div className="flex items-center justify-between">
                  <h3 className="text-sm font-bold">Plain-English brief</h3>
                  <span className="rounded-lg bg-[var(--app-subtle)] px-2.5 py-1.5 text-[9px] font-bold uppercase tracking-[.1em] text-[var(--app-muted)]">{mode}</span>
                </div>
                <p className="mt-3 text-sm leading-[1.75] text-[var(--app-muted-strong)]">
                  {mode === 'income' && `${company.shortName} is reviewed through an income lens: can reported cash flow, debt load, and earnings quality support future dividends without leaning too hard on borrowing?`}
                  {mode === 'risk' && `${company.shortName} is reviewed through a risk lens: debt, interest cost, earnings volatility, and missing cash-flow lines are surfaced before any valuation output.`}
                  {mode === 'beginner' && `${company.shortName} is presented as a business first: what it does, how it makes money, which numbers matter, and what a new investor should verify next.`}
                </p>
                <div className="mt-4 grid gap-2">
                  {signals.slice(0, 4).map((signal) => (
                    <div key={signal.label} className="grid grid-cols-[22px_1fr_auto] items-center gap-3 rounded-xl bg-[var(--app-subtle)] p-3">
                      {signal.status === 'pass' ? <Check className="h-4 w-4 text-[#0f766e]" /> : <AlertTriangle className="h-4 w-4 text-[#a16207]" />}
                      <span className="text-xs font-medium">{signal.label}</span>
                      <span className="text-[10px] font-bold text-[var(--app-muted)]">{signal.value}</span>
                    </div>
                  ))}
                </div>
              </div>
            </div>

            <aside className="rounded-2xl border border-[var(--app-border)] bg-[var(--app-bg)] p-4">
              <div className="flex items-center gap-2">
                <Building2 className="h-5 w-5" />
                <h3 className="text-sm font-bold">What the user sees next</h3>
              </div>
              <div className="mt-4 space-y-3">
                <NextAction title="Read company explainer" copy="Business model, segment exposure, and beginner difficulty." />
                <NextAction title="Open dividend checklist" copy="Payout, debt pressure, cash conversion, and ex-date notes." />
                <NextAction title="Compare with peer" copy="Side-by-side fundamentals without price-history charts." />
              </div>
              <button onClick={openBrief} className="mt-5 flex h-11 w-full items-center justify-center gap-2 rounded-xl border border-[var(--app-border)] bg-[var(--app-surface)] text-xs font-bold">
                Open smart brief <ArrowRight className="h-4 w-4" />
              </button>
            </aside>
          </div>
        </div>
      </section>

      <section className="mt-6 grid gap-5 lg:grid-cols-[1fr_1fr]">
        <div className={cn(panel, 'p-5 lg:p-7')}>
          <div className="flex items-center justify-between gap-4">
            <div>
              <p className="text-[9px] font-bold uppercase tracking-[.14em] text-[var(--app-muted)]">Disclosure monitor</p>
              <h2 className="mt-1 text-xl font-bold">Turn PSE EDGE noise into tasks</h2>
            </div>
            <button className="flex h-10 items-center gap-2 rounded-xl border border-[var(--app-border)] px-3 text-xs font-bold">All types <ChevronDown className="h-4 w-4" /></button>
          </div>
          <div className="mt-5 grid gap-3">
            {DISCLOSURES.map((item) => (
              <article key={`${item.symbol}-${item.type}`} className="grid gap-3 rounded-2xl border border-[var(--app-border)] bg-[var(--app-bg)] p-4 sm:grid-cols-[64px_1fr_auto] sm:items-center">
                <strong className="text-lg">{item.symbol}</strong>
                <span>
                  <small className="text-[10px] font-bold uppercase tracking-[.12em] text-[var(--app-muted)]">{item.type}</small>
                  <p className="mt-1 text-xs leading-relaxed text-[var(--app-muted-strong)]">{item.note}</p>
                </span>
                <span className="w-fit rounded-lg bg-[var(--app-subtle)] px-2.5 py-1.5 text-[10px] font-bold">{item.severity}</span>
              </article>
            ))}
          </div>
        </div>

        <div className={cn(panel, 'p-5 lg:p-7')}>
          <p className="text-[9px] font-bold uppercase tracking-[.14em] text-[var(--app-muted)]">Positioning</p>
          <h2 className="mt-1 text-xl font-bold">Why this can coexist with brokers</h2>
          <div className="mt-5 grid gap-3">
            <Positioning icon={ShieldCheck} title="Avoid licensed price dependency" copy="The product does not need historical OHLC charts to deliver the core value." />
            <Positioning icon={TrendingUp} title="Send users to their broker when ready" copy="The app helps users understand; execution remains with broker platforms." />
            <Positioning icon={Sparkles} title="Use AI where it is useful" copy="Summarization, extraction review, and explanation are stronger than prediction." />
          </div>
        </div>
      </section>
    </>
  )
}

function Metric({ label, value, detail }: { label: string; value: string; detail: string }) {
  return (
    <div className="rounded-xl border border-[var(--app-border)] bg-[var(--app-bg)] p-3">
      <small className="block text-[8px] font-bold uppercase tracking-[.12em] text-[var(--app-muted)]">{label}</small>
      <strong className="mt-1 block font-serif text-2xl font-normal">{value}</strong>
      <span className="text-[10px] text-[var(--app-muted)]">{detail}</span>
    </div>
  )
}

function ModeButton({ active, icon: Icon, label, onClick }: { active: boolean; icon: typeof Library; label: string; onClick: () => void }) {
  return (
    <button onClick={onClick} className={cn('flex h-13 items-center gap-3 border-b border-[var(--app-border)] px-5 py-4 text-left text-sm font-bold md:border-b-0 md:border-r', active && 'bg-[var(--app-subtle)]')}>
      <Icon className="h-4 w-4" /> {label}
    </button>
  )
}

function Fact({ label, value }: { label: string; value: string }) {
  return (
    <div className="rounded-2xl border border-[var(--app-border)] bg-[var(--app-bg)] p-4">
      <small className="block text-[9px] font-bold uppercase tracking-[.12em] text-[var(--app-muted)]">{label}</small>
      <strong className="mt-2 block text-xl tracking-[-.02em]">{value}</strong>
    </div>
  )
}

function NextAction({ title, copy }: { title: string; copy: string }) {
  return (
    <div className="rounded-xl bg-[var(--app-subtle)] p-3">
      <strong className="block text-xs">{title}</strong>
      <p className="mt-1 text-[11px] leading-relaxed text-[var(--app-muted)]">{copy}</p>
    </div>
  )
}

function Positioning({ icon: Icon, title, copy }: { icon: typeof ShieldCheck; title: string; copy: string }) {
  return (
    <article className="flex gap-3 rounded-2xl border border-[var(--app-border)] bg-[var(--app-bg)] p-4">
      <span className="grid h-10 w-10 shrink-0 place-items-center rounded-xl bg-[var(--app-subtle)]"><Icon className="h-5 w-5" /></span>
      <span>
        <strong className="block text-sm">{title}</strong>
        <p className="mt-1 text-xs leading-relaxed text-[var(--app-muted)]">{copy}</p>
      </span>
    </article>
  )
}
