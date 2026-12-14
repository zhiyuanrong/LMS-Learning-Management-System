import { DashboardIcon } from "./dashboard-icon";
import { Card, CardHeader, CardTitle } from "@/components/dashboard-card"
import { cookies } from "next/headers";

type StudyActivity = {
  start_date: string;
  end_date: string;
  study_dates: string[];
  current_streak: number;
  is_signed_in: boolean;
};

const dateKey = (date: Date) => date.toISOString().slice(0, 10);
const monthName = new Intl.DateTimeFormat("en-US", { month: "short", timeZone: "UTC" });

export async function StudyLog() {
  const session = (await cookies()).get("sessionid");
  const baseUrl = process.env.DJANGO_API_URL ?? "http://127.0.0.1:8000";
  const response = await fetch(new URL("/api/dashboard/study-activity/", baseUrl), {
    headers: session ? { Cookie: `sessionid=${session.value}` } : undefined,
    cache: "no-store",
  }).catch(() => null);

  if (!response?.ok) {
    return (
      <Card>
        <CardHeader><CardTitle>Study Activity</CardTitle><DashboardIcon name="calendar" /></CardHeader>
        <p className="muted-small">Could not load study activity.</p>
      </Card>
    );
  }

  const activity: StudyActivity = await response.json();
  const activeDates = new Set(activity.study_dates);
  const current = new Date(`${activity.start_date}T00:00:00Z`);
  const end = new Date(`${activity.end_date}T00:00:00Z`);
  const weeks: Date[][] = [];

  while (current <= end) {
    const week: Date[] = [];
    for (let day = 0; day < 7 && current <= end; day++) {
      week.push(new Date(current));
      current.setUTCDate(current.getUTCDate() + 1);
    }
    weeks.push(week);
  }

  const monthLabels = weeks.map((week, index) => {
    const firstOfMonth = week.find((day) => day.getUTCDate() === 1);
    const labelDate = firstOfMonth ?? (index === 0 ? week[0] : undefined);
    return labelDate ? monthName.format(labelDate) : "";
  });

  return (
    <Card>
      <CardHeader>
        <CardTitle>Study Activity</CardTitle>
        <DashboardIcon name="calendar" />
      </CardHeader>
      <div className="card-stack">
        <dl className="stats">
          <div className="stat">
            <dt className="muted-small">Study days</dt>
            <dd className="subheading">{activeDates.size}</dd>
          </div>
          <div className="stat">
            <dt className="muted-small">Current streak</dt>
            <dd className="subheading">{activity.current_streak} d</dd>
          </div>
          <div className="stat">
            <dt className="muted-small">Total time</dt>
            <dd className="subheading">{activity.is_signed_in ? "—" : "0 h"}</dd>
          </div>
        </dl>

        <div className="heatmap-scroll">
          <div className="heatmap">
            <div className="heatmap-months" aria-hidden="true">
              {monthLabels.map((label, i) => (
                <span key={i} className="month-label">
                  {label}
                </span>
              ))}
            </div>
            <div className="heatmap-weeks" role="grid" aria-label="Study activity over the past 20 weeks">
              {weeks.map((week, wi) => (
                <div key={wi} className="heatmap-week" role="row">
                  {week.map((day) => {
                    const key = dateKey(day);
                    const active = activeDates.has(key);
                    const label = `${key}: ${active ? "Studied" : "No study activity"}`;
                    return (
                      <div
                        key={key}
                        role="gridcell"
                        title={label}
                        aria-label={label}
                        className={`heatmap-day ${active ? "level-four" : "level-zero"}`}
                      />
                    )
                  })}
                </div>
              ))}
            </div>
          </div>
        </div>

        <div className="heatmap-key" aria-hidden="true">
          <span>No activity</span>
          <span className="heatmap-day level-zero" />
          <span className="heatmap-day level-four" />
          <span>Studied</span>
        </div>
      </div>
    </Card>
  )
}
