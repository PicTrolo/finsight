import { useEffect, useMemo, useState } from 'react'
import {
  AlertTriangle,
  ChevronDown,
  CircleDot,
  Database,
  FileCheck2,
  FileWarning,
  Search,
  ShieldAlert,
} from 'lucide-react'
import { PageHeading, panel } from '../format'
import { cn } from '@/lib/utils'

type Evidence = {
  document: string
  documentHash: string
  filingType: string
  filingPeriod: string
  scope: string
  page: number
  line: number
  rawLabel: string
  rawText: string
  noteReference: string | null
  periodAlignment: string
  confidence: number
  values: Array<{
    period: string | null
    kind: string | null
    reportedValue: number | null
    normalizedValue: number | null
    raw: string | null
  }>
}

type Requirement = {
  key: string
  label: string
  role: 'required' | 'recommended'
  status: 'candidate_found' | 'review_required' | 'missing'
  periods: string[]
  candidateCount: number
  safeEvidenceCount: number
  evidence: Evidence[]
}

type Filing = {
  filename: string
  sha256: string
  document_type: string
  period: string
  scope: string
  page_count?: number
  fact_count?: number
  low_text_pages?: number
  processed: boolean
  exclusion_reason?: string
}

type Company = {
  symbol: string
  name: string
  archetype: string
  primaryModel: string
  modelExplanation: string
  status: string
  statusReason: string
  coverage: {
    requiredCandidates: number
    requiredTotal: number
    requiredCandidateRatio: number
    annualFilings: number
    quarterlyFilings: number
    parentOnlyFilings: number
    resolvedAnnualPeriods: string[]
    resolvedQuarterPeriods: string[]
    resolvedYtdPeriods: string[]
  }
  requirements: Requirement[]
  filings: Filing[]
}

type Dataset = {
  generatedAt: string
  parserVersion: string
  reviewPolicy: string
  totals: {
    receivedPdfs: number
    uniqueDocuments: number
    duplicateCopies: number
    processedFinancialStatements: number
    excludedDocuments: number
    companiesInUpload: number
    wave1Companies: number
  }
  warnings: string[]
  companies: Company[]
}

function humanModel(value: string) {
  const known: Record<string, string> = {
    residual_income: 'Residual income',
    sotp: 'Sum-of-the-parts',
    rnav: 'Revalued NAV',
    nav_ddm_affo: 'NAV + DDM + AFFO',
    fcff_dcf: 'FCFF DCF',
    regulated_dcf: 'Regulated DCF',
    asset_segment_dcf_sotp: 'Segment DCF + SOTP',
    concession_dcf: 'Concession DCF',
    finite_life_nav: 'Finite-life mine NAV',
    mine_nav_plus_power_dcf: 'Mine NAV + power DCF',
    nav_per_unit: 'NAV per unit',
    lease_adjusted_dcf: 'Lease-adjusted DCF',
  }
  return known[value] ?? value.replace(/_/g, ' ')
}

function evidenceValue(value: Evidence['values'][number]) {
  if (value.reportedValue == null) return '—'
  return value.raw?.trim() || String(value.reportedValue)
}

export default function FilingData() {
  const [data, setData] = useState<Dataset | null>(null)
  const [error, setError] = useState('')

  useEffect(() => {
    fetch('/data/archetype-testing.json')
      .then((response) => {
        if (!response.ok) throw new Error(`Dataset request failed (${response.status})`)
        return response.json() as Promise<Dataset>
      })
      .then(setData)
      .catch((reason: unknown) => setError(reason instanceof Error ? reason.message : 'Dataset request failed'))
  }, [])

  if (error) {
    return <div className={cn(panel, 'p-6 text-sm text-[#b42318]')}>Filing evidence could not be loaded: {error}</div>
  }
  if (!data) {
    return <div className={cn(panel, 'p-6 text-sm text-[var(--app-muted)]')}>Loading filing evidence…</div>
  }
  return <FilingDataView data={data} />
}

function FilingDataView({ data }: { data: Dataset }) {
  const defaultSymbol = data.companies.find((company) => company.symbol === 'AREIT')?.symbol ?? data.companies[0]?.symbol
  const [symbol, setSymbol] = useState(defaultSymbol)
  const [role, setRole] = useState<'required' | 'recommended'>('required')
  const [query, setQuery] = useState('')
  const [showFilings, setShowFilings] = useState(false)
  const company = data.companies.find((item) => item.symbol === symbol) ?? data.companies[0]
  const requirements = useMemo(() => {
    const normalized = query.trim().toLowerCase()
    return company.requirements.filter((item) => (
      item.role === role
      && (!normalized || item.label.toLowerCase().includes(normalized) || item.key.includes(normalized))
    ))
  }, [company, query, role])

  return (
    <>
      <PageHeading
        eyebrow="Archetype testing"
        title="See what the filings actually contain."
        description="Where table headers can be resolved, annual, standalone-quarter, and YTD columns are kept separate. Every number remains a review candidate—not an approved valuation input."
      >
        <div className="rounded-xl border border-[var(--app-border)] bg-[var(--app-surface)] px-4 py-3 text-xs">
          Parser {data.parserVersion} · {new Date(data.generatedAt).toLocaleString()}
        </div>
      </PageHeading>

      <section className="grid gap-3 sm:grid-cols-2 xl:grid-cols-5">
        <Metric label="PDFs received" value={data.totals.receivedPdfs} detail={`${data.totals.uniqueDocuments} unique`} />
        <Metric label="Parsed statements" value={data.totals.processedFinancialStatements} detail="entity-checked" />
        <Metric label="Duplicates" value={data.totals.duplicateCopies} detail="hash removed" />
        <Metric label="Excluded" value={data.totals.excludedDocuments} detail="wrong/non-FS/failed" />
        <Metric label="Companies" value={data.totals.companiesInUpload} detail={`${data.totals.wave1Companies} Wave 1 target`} />
      </section>

      <section className="mt-5 rounded-2xl border border-[#a16207]/30 bg-[#a16207]/10 p-4">
        <div className="flex gap-3">
          <AlertTriangle className="mt-0.5 h-5 w-5 shrink-0 text-[#a16207]" />
          <div>
            <strong className="text-xs">Pipeline limits</strong>
            <ul className="mt-2 list-disc space-y-1 pl-4 text-[11px] leading-relaxed text-[var(--app-muted-strong)]">
              {data.warnings.map((warning) => <li key={warning}>{warning}</li>)}
            </ul>
          </div>
        </div>
      </section>

      <section className={cn(panel, 'mt-5 overflow-hidden')}>
        <div className="grid gap-4 border-b border-[var(--app-border)] p-5 lg:grid-cols-[minmax(260px,.65fr)_1fr] lg:p-7">
          <label>
            <span className="mb-2 block text-[9px] font-bold uppercase tracking-[.14em] text-[var(--app-muted)]">Company</span>
            <select
              value={company.symbol}
              onChange={(event) => setSymbol(event.target.value)}
              className="h-12 w-full rounded-xl border border-[var(--app-border)] bg-[var(--app-bg)] px-3 text-sm font-bold"
            >
              {data.companies.map((item) => (
                <option key={item.symbol} value={item.symbol}>{item.symbol} · {item.name}</option>
              ))}
            </select>
          </label>
          <div className="rounded-2xl border border-[#a16207]/30 bg-[#a16207]/10 p-4">
            <div className="flex gap-3">
              <ShieldAlert className="mt-0.5 h-5 w-5 shrink-0 text-[#a16207]" />
              <div>
                <p className="text-[9px] font-bold uppercase tracking-[.14em] text-[#a16207]">Valuation withheld</p>
                <h2 className="mt-1 text-lg font-bold">{humanModel(company.primaryModel)}</h2>
                <p className="mt-1 text-xs leading-relaxed text-[var(--app-muted-strong)]">{company.modelExplanation}</p>
                <p className="mt-2 text-[11px] leading-relaxed text-[var(--app-muted)]">{company.statusReason}</p>
              </div>
            </div>
          </div>
        </div>

        <div className="grid gap-4 p-5 lg:grid-cols-4 lg:p-7">
          <Metric label="Required candidates" value={`${company.coverage.requiredCandidates}/${company.coverage.requiredTotal}`} detail="not human-approved" />
          <Metric label="Annual filings" value={company.coverage.annualFilings} detail={company.coverage.resolvedAnnualPeriods.join(' · ') || 'periods unresolved'} />
          <Metric label="Quarterly filings" value={company.coverage.quarterlyFilings} detail={`${company.coverage.resolvedQuarterPeriods.length} quarter columns`} />
          <Metric label="YTD columns" value={company.coverage.resolvedYtdPeriods.length} detail="kept separate" />
        </div>
      </section>

      <section className={cn(panel, 'mt-5 overflow-hidden')}>
        <div className="flex flex-col gap-4 border-b border-[var(--app-border)] p-5 lg:flex-row lg:items-center lg:justify-between">
          <div>
            <p className="text-[9px] font-bold uppercase tracking-[.14em] text-[var(--app-muted)]">Model input finder</p>
            <h2 className="mt-1 text-xl font-bold">Line items for {humanModel(company.primaryModel)}</h2>
          </div>
          <div className="flex flex-col gap-2 sm:flex-row">
            <div className="grid grid-cols-2 rounded-xl border border-[var(--app-border)] bg-[var(--app-bg)] p-1">
              {(['required', 'recommended'] as const).map((item) => (
                <button
                  key={item}
                  onClick={() => setRole(item)}
                  className={cn('rounded-lg px-3 py-2 text-xs font-bold capitalize', role === item && 'bg-[var(--app-text)] text-[var(--app-bg)]')}
                >
                  {item}
                </button>
              ))}
            </div>
            <label className="relative">
              <Search className="absolute left-3 top-1/2 h-4 w-4 -translate-y-1/2 text-[var(--app-muted)]" />
              <input
                value={query}
                onChange={(event) => setQuery(event.target.value)}
                placeholder="Find a line item"
                className="h-11 w-full rounded-xl border border-[var(--app-border)] bg-[var(--app-bg)] pl-10 pr-3 text-sm sm:w-56"
              />
            </label>
          </div>
        </div>

        <div className="divide-y divide-[var(--app-border)]">
          {requirements.map((item) => (
            <details key={item.key} className="group">
              <summary className="grid cursor-pointer list-none gap-3 p-5 sm:grid-cols-[32px_minmax(180px,.8fr)_minmax(180px,1.2fr)_auto] sm:items-center">
                <StatusIcon status={item.status} />
                <span>
                  <strong className="block text-sm">{item.label}</strong>
                  <small className="text-[10px] font-mono text-[var(--app-muted)]">{item.key}</small>
                </span>
                <span className="flex flex-wrap gap-1.5">
                  {item.periods.slice(0, 8).map((period) => (
                    <span key={period} className="rounded-md bg-[var(--app-subtle)] px-2 py-1 text-[9px] font-bold">{period}</span>
                  ))}
                  {!item.periods.length && <span className="text-xs text-[var(--app-muted)]">No safely aligned statement columns</span>}
                </span>
                <span className="flex items-center justify-end gap-2 text-[10px] font-bold text-[var(--app-muted)]">
                  {item.safeEvidenceCount} aligned candidate{item.safeEvidenceCount === 1 ? '' : 's'}
                  <ChevronDown className="h-4 w-4 transition-transform group-open:rotate-180" />
                </span>
              </summary>
              <div className="border-t border-[var(--app-border)] bg-[var(--app-bg)] p-5">
                {!item.evidence.length ? (
                  <div className="flex gap-3 rounded-xl border border-[#a16207]/30 bg-[#a16207]/10 p-4 text-xs leading-relaxed">
                    <FileWarning className="h-4 w-4 shrink-0 text-[#a16207]" />
                    The parser found no exact, statement-aligned candidate to display. A raw-text match may exist, but it needs manual review.
                  </div>
                ) : (
                  <div className="grid gap-3">
                    {item.evidence.map((evidence) => (
                      <article key={`${evidence.documentHash}-${evidence.page}-${evidence.line}`} className="rounded-2xl border border-[var(--app-border)] bg-[var(--app-surface)] p-4">
                        <div className="flex flex-col gap-2 sm:flex-row sm:items-start sm:justify-between">
                          <div className="min-w-0">
                            <p className="truncate text-xs font-bold">{evidence.document}</p>
                            <p className="mt-1 text-[10px] text-[var(--app-muted)]">
                              {evidence.filingPeriod} · {evidence.scope.replace(/_/g, ' ')} · page {evidence.page}, line {evidence.line} · hash {evidence.documentHash.slice(0, 12)}
                            </p>
                          </div>
                          <span className="w-fit rounded-md bg-[#a16207]/10 px-2 py-1 text-[9px] font-bold text-[#a16207]">HUMAN REVIEW</span>
                        </div>
                        <div className="mt-3 flex flex-wrap gap-2">
                          {evidence.values.map((value, index) => (
                            <div key={`${value.period}-${index}`} className="rounded-xl border border-[var(--app-border)] bg-[var(--app-bg)] px-3 py-2">
                              <small className="block text-[8px] font-bold uppercase tracking-[.1em] text-[var(--app-muted)]">{value.period ?? 'Period unresolved'}</small>
                              <strong className="mt-1 block font-mono text-xs">{evidenceValue(value)}</strong>
                              {value.kind === 'year_to_date' && <span className="text-[8px] font-bold text-[#a16207]">YTD · not standalone quarter</span>}
                            </div>
                          ))}
                        </div>
                        <p className="mt-3 rounded-lg bg-[var(--app-subtle)] p-3 font-mono text-[10px] leading-relaxed text-[var(--app-muted-strong)]">{evidence.rawText}</p>
                      </article>
                    ))}
                  </div>
                )}
              </div>
            </details>
          ))}
        </div>
      </section>

      <section className={cn(panel, 'mt-5 overflow-hidden')}>
        <button onClick={() => setShowFilings((value) => !value)} className="flex w-full items-center justify-between p-5 text-left">
          <span>
            <span className="text-[9px] font-bold uppercase tracking-[.14em] text-[var(--app-muted)]">Audit trail</span>
            <strong className="mt-1 block text-lg">Included, supplemental, and excluded PDFs</strong>
          </span>
          <ChevronDown className={cn('h-5 w-5', showFilings && 'rotate-180')} />
        </button>
        {showFilings && (
          <div className="divide-y divide-[var(--app-border)] border-t border-[var(--app-border)]">
            {company.filings.map((filing) => (
              <div key={`${filing.sha256}-${filing.filename}`} className="grid gap-2 p-4 text-xs sm:grid-cols-[24px_1fr_auto] sm:items-center">
                {filing.processed ? <FileCheck2 className="h-4 w-4 text-[#0f766e]" /> : <FileWarning className="h-4 w-4 text-[#a16207]" />}
                <span className="min-w-0">
                  <strong className="block truncate">{filing.filename}</strong>
                  <small className="text-[10px] text-[var(--app-muted)]">
                    {filing.period} · {filing.scope.replace(/_/g, ' ')}
                    {filing.exclusion_reason ? ` · ${filing.exclusion_reason}` : ''}
                  </small>
                </span>
                <span className="text-[10px] text-[var(--app-muted)]">{filing.page_count ? `${filing.page_count} pages` : filing.document_type}</span>
              </div>
            ))}
          </div>
        )}
      </section>

      <div className="mt-5 flex gap-3 rounded-2xl border border-[var(--app-border)] bg-[var(--app-subtle)] p-4 text-xs leading-relaxed text-[var(--app-muted-strong)]">
        <Database className="h-5 w-5 shrink-0" />
        {data.reviewPolicy}
      </div>
    </>
  )
}

function Metric({ label, value, detail }: { label: string; value: string | number; detail: string }) {
  return (
    <div className={cn(panel, 'p-4')}>
      <small className="block text-[8px] font-bold uppercase tracking-[.12em] text-[var(--app-muted)]">{label}</small>
      <strong className="mt-2 block font-serif text-2xl font-normal">{value}</strong>
      <span className="mt-1 block truncate text-[10px] text-[var(--app-muted)]" title={detail}>{detail}</span>
    </div>
  )
}

function StatusIcon({ status }: { status: Requirement['status'] }) {
  if (status === 'candidate_found') return <CircleDot className="h-5 w-5 text-[#a16207]" />
  if (status === 'review_required') return <AlertTriangle className="h-5 w-5 text-[#a16207]" />
  return <FileWarning className="h-5 w-5 text-[#b42318]" />
}
