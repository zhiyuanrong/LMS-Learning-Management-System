

const LOG_END = new Date(2026, 11, 12)
const LOG_WEEKS = 20

function seeded(n: number) {
  const x = Math.sin(n * 9301 + 49297) * 233280
  return x - Math.floor(x)
}

export type StudyDay = { date: Date; minutes: number }

export function getStudyLog(): StudyDay[][] {
  const start = new Date(LOG_END)
  start.setDate(start.getDate() - start.getDay() - (LOG_WEEKS - 1) * 7)

  const weeks: StudyDay[][] = []
  for (let w = 0; w < LOG_WEEKS; w++) {
    const week: StudyDay[] = []
    for (let d = 0; d < 7; d++) {
      const date = new Date(start)
      date.setDate(start.getDate() + w * 7 + d)
      if (date > LOG_END) break
      const r = seeded(w * 7 + d)
      const minutes = r < 0.3 ? 0 : Math.round(r * 120)
      week.push({ date, minutes })
    }
    weeks.push(week)
  }
  return weeks
}
