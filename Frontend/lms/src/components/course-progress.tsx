"use client"

import { useState, type CSSProperties } from "react"
import { Card, CardHeader, CardTitle } from "@/components/dashboard-card"

export type CourseProgressRow ={
  id : number;
  course_code : string;
  course_name : string;
  completed : number;
  total: number;
  next_section?: string | null;
}

function ProgressRing({ percent, size = 164, strokeWidth = 18 }: { percent: number; size?: number; strokeWidth?: number }) {
  const radius = (size - strokeWidth) / 2
  const circumference = 2 * Math.PI * radius
  const offset = circumference - (percent / 100) * circumference

  return (
    <div
      className="progress-ring"
      style={{ width: size, height: size }}
      role="progressbar"
      aria-valuenow={percent}
      aria-valuemin={0}
      aria-valuemax={100}
      aria-label="Course progress"
    >
      <svg width={size} height={size} className="progress-svg" aria-hidden="true">
        <circle cx={size / 2} cy={size / 2} r={radius} fill="none" strokeWidth={strokeWidth} className="progress-track" />
        <circle
          cx={size / 2}
          cy={size / 2}
          r={radius}
          fill="none"
          strokeWidth={strokeWidth}
          strokeLinecap="round"
          strokeOpacity={percent === 0 ? 0 : 1}
          strokeDasharray={circumference}
          strokeDashoffset={offset}
          style={{ "--ring-circumference": circumference } as CSSProperties}
          className="progress-fill"
        />
      </svg>
      <div className="progress-label">
        <span className="progress-percent">{percent}%</span>
        <span className="muted-small">Completed</span>
      </div>
    </div>
  )
}

const guestCourses: CourseProgressRow[] = ["ICS 31", "ICS 32", "ICS 33"].map(
  (code, index) => ({
    id: index,
    course_code: code,
    course_name: code,
    completed: 0,
    total: 0,
  }),
);

export function CourseProgress({ courses }: { courses?: CourseProgressRow[] }) {
  const isGuest = courses === undefined;
  const availableCourses = courses ?? guestCourses;
  const [courseId, setCourseId] = useState("");

  const course = availableCourses.find((item) => String(item.id) === courseId) ?? availableCourses[0];

  if (!course) return <Card><p>No courses available.</p></Card>;

  const percent = course.total > 0
    ? Math.round((course.completed / course.total) * 100)
    : 0;
  return (
    <Card>
      <CardHeader>
        <CardTitle>Course Progress</CardTitle>
        <select
          aria-label="Select a course"
          value={String(course.id)}
          onChange={(event) => setCourseId(event.target.value)}
        >
          {availableCourses.map(({ id, course_code }) => (
            <option key={id} value={String(id)}>{course_code}</option>
          ))}
        </select>
      </CardHeader>
      <div className="progress-content">
        <h3 className="course-title">{course.course_name}</h3>
        {isGuest ? (
          <>
            <ProgressRing percent={0} />
            <p className="muted-small">Sign in to view your course progress.</p>
          </>
        ) : course.total > 0 ? (
          <>
            <ProgressRing percent={percent} />
            <p className="muted-small">{course.completed} of {course.total} sections completed</p>
          </>
        ) : <p>No sections have been added yet.</p>}
        {!isGuest && course.total > 0 && (
          <div className="next-section">
            <span className="muted">Next section</span>
            <span className="medium">{course.next_section ?? "Course complete"}</span>
          </div>
        )}
      </div>
    </Card>
  );
}
