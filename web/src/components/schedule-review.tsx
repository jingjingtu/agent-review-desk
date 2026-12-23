import { useState } from "react"
import { ArrowRightIcon, Clock3Icon } from "lucide-react"
import { Button } from "@/components/ui/button"
import { api } from "@/lib/api"

const examples = [
  ["业务量", "客服团队每天收到几百张工单，人工分诊慢。"],
  ["定时执行", "每天早上 8 点自动跑一遍夜间积压的工单。"],
  ["计划分期", "目前人工导出，以后每周自动导出对账单。"],
  ["明确排除", "不需要定时任务，由客服主动拉取工单。"],
]

type Results = Awaited<ReturnType<typeof api.reviewSchedule>>

export function ScheduleReview() {
  const [text, setText] = useState(examples[0][1])
  const [result, setResult] = useState<Results>()
  const [error, setError] = useState("")
  const [pending, setPending] = useState(false)

  function edit(value: string) {
    setText(value)
    setResult(undefined)
    setError("")
  }

  async function review() {
    setPending(true)
    setError("")
    try {
      setResult(await api.reviewSchedule(text))
    } catch (e) {
      setError(e instanceof Error ? e.message : "评审失败，请重试")
    } finally {
      setPending(false)
    }
  }

  return (
    <details className="group my-6 rounded-xl border bg-background">
      <summary className="flex cursor-pointer list-none items-center gap-3 p-4 text-sm [&::-webkit-details-marker]:hidden">
        <Clock3Icon className="size-5 shrink-0 text-teal-700" />
        <span className="flex-1 font-semibold">“每天收到工单”需要定时任务吗？</span>
        <span className="text-xs text-text-secondary group-open:hidden">试做评审</span>
        <ArrowRightIcon className="size-4 transition-transform group-open:rotate-90" />
      </summary>
      <div className="space-y-3 px-4 pb-5 text-sm">
        <p className="text-xs text-muted-foreground">选择样例或输入需求，对比两套离线规则。仅在本机分析，不保存内容，也不会创建任务。</p>
        <div className="flex flex-wrap gap-2">
          {examples.map(([label, input]) => (
            <Button key={label} size="sm" variant={text === input ? "default" : "outline"}
              aria-pressed={text === input} disabled={pending} onClick={() => edit(input)}>{label}</Button>
          ))}
        </div>
        <textarea className="block w-full resize-y rounded-lg border bg-background p-3 leading-relaxed focus-visible:outline-teal-700"
          aria-label="待评审的需求" rows={3} maxLength={2000} value={text}
          disabled={pending} onChange={e => edit(e.target.value)} />
        <div className="flex items-center justify-between">
          <span className="text-xs text-muted-foreground">s12 · 定时调度</span>
          <Button onClick={review} disabled={pending || !text.trim()}>{pending ? "评审中…" : "对比判断"}</Button>
        </div>
        <div aria-live="polite">
          {error && <p role="alert" className="text-destructive">{error}</p>}
          {result && (
            <>
              <div className="grid gap-2 sm:grid-cols-2">
                {([["关键词基线", result.before], ["当前规则", result.after]] as const).map(([title, item], index) => (
                  <div key={title} className={index ? "rounded-lg bg-teal-50 p-3 text-teal-950" : "rounded-lg bg-muted p-3"}>
                    <div className="flex items-center justify-between gap-2"><span className="text-xs">{title}</span><strong>{item.decision}</strong></div>
                    <p className="mt-2 text-xs leading-relaxed [overflow-wrap:anywhere]">{item.evidence}</p>
                  </div>
                ))}
              </div>
              <p className="mt-3 leading-relaxed"><strong>评审建议　</strong>{result.followup}</p>
            </>
          )}
        </div>
      </div>
    </details>
  )
}
