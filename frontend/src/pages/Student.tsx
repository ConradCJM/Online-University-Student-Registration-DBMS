import { useCallback, useEffect, useState } from "react";
import { api, errorText } from "../api";
import type { AvailableSection, Enrollment } from "../types";

interface Message {
  kind: "ok" | "error";
  text: string;
}

export default function Student() {
  const [enrolled, setEnrolled] = useState<Enrollment[]>([]);
  const [available, setAvailable] = useState<AvailableSection[]>([]);
  const [message, setMessage] = useState<Message | null>(null);

  const load = useCallback(async () => {
    const [e, a] = await Promise.all([
      api<Enrollment[]>("/me/enrollments"),
      api<AvailableSection[]>("/me/available-sections"),
    ]);
    setEnrolled(e);
    setAvailable(a);
  }, []);

  useEffect(() => {
    load().catch((err) => setMessage({ kind: "error", text: errorText(err) }));
  }, [load]);

  async function enroll(s: AvailableSection) {
    try {
      const r = await api<{ message: string }>("/enrollments", {
        method: "POST",
        body: JSON.stringify({ courseId: s.courseId, sectionNumber: s.sectionNumber }),
      });
      setMessage({ kind: "ok", text: `${s.courseId}: ${r.message}` });
      await load();
    } catch (err) {
      setMessage({ kind: "error", text: errorText(err) });
    }
  }

  async function drop(e: Enrollment) {
    try {
      await api(`/enrollments/${encodeURIComponent(e.courseId)}/${e.sectionNumber}`, { method: "DELETE" });
      setMessage({ kind: "ok", text: `Dropped ${e.courseId} section ${e.sectionNumber}` });
      await load();
    } catch (err) {
      setMessage({ kind: "error", text: errorText(err) });
    }
  }

  return (
    <>
      {message && <p className={`msg ${message.kind}`}>{message.text}</p>}

      <section className="card">
        <h2>My courses</h2>
        {enrolled.length === 0 ? (
          <p className="muted">You are not enrolled in anything yet.</p>
        ) : (
          <table>
            <thead>
              <tr>
                <th>Course</th>
                <th>Name</th>
                <th>Section</th>
                <th>Term</th>
                <th>Status</th>
                <th />
              </tr>
            </thead>
            <tbody>
              {enrolled.map((e) => (
                <tr key={`${e.courseId}-${e.sectionNumber}`}>
                  <td>{e.courseId}</td>
                  <td>{e.courseName}</td>
                  <td>{e.sectionNumber}</td>
                  <td>
                    {e.semester} {e.year}
                  </td>
                  <td>{e.status}</td>
                  <td>
                    <button onClick={() => void drop(e)}>{e.status === "waitlisted" ? "Leave waitlist" : "Drop"}</button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        )}
      </section>

      <section className="card">
        <h2>Available courses</h2>
        {available.length === 0 ? (
          <p className="muted">No other sections available.</p>
        ) : (
          <table>
            <thead>
              <tr>
                <th>Course</th>
                <th>Name</th>
                <th>Section</th>
                <th>Term</th>
                <th>Seats</th>
                <th />
              </tr>
            </thead>
            <tbody>
              {available.map((s) => {
                const full = s.enrolledCount >= s.capacity;
                return (
                  <tr key={`${s.courseId}-${s.sectionNumber}`}>
                    <td>{s.courseId}</td>
                    <td>{s.courseName}</td>
                    <td>{s.sectionNumber}</td>
                    <td>
                      {s.semester} {s.year}
                    </td>
                    <td>
                      {s.enrolledCount}/{s.capacity}
                    </td>
                    <td>
                      <button onClick={() => void enroll(s)}>{full ? "Join waitlist" : "Add"}</button>
                    </td>
                  </tr>
                );
              })}
            </tbody>
          </table>
        )}
      </section>
    </>
  );
}
