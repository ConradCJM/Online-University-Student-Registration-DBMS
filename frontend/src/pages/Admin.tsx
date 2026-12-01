import { useCallback, useEffect, useState } from "react";
import { api, errorText } from "../api";
import type { Catalog, CourseRow } from "../types";

interface Message {
  kind: "ok" | "error";
  text: string;
}

export default function Admin() {
  const [catalogs, setCatalogs] = useState<Catalog[]>([]);
  const [catalogId, setCatalogId] = useState<number | null>(null);
  const [courses, setCourses] = useState<CourseRow[]>([]);
  const [addable, setAddable] = useState<CourseRow[]>([]);
  const [message, setMessage] = useState<Message | null>(null);

  const fail = (err: unknown) => setMessage({ kind: "error", text: errorText(err) });

  useEffect(() => {
    api<Catalog[]>("/catalogs")
      .then((c) => {
        setCatalogs(c);
        if (c.length > 0) setCatalogId(c[0].id);
      })
      .catch(fail);
  }, []);

  const loadCatalog = useCallback(async (id: number) => {
    const [c, a] = await Promise.all([
      api<CourseRow[]>(`/catalogs/${id}/courses`),
      api<CourseRow[]>(`/catalogs/${id}/addable-courses`),
    ]);
    setCourses(c);
    setAddable(a);
  }, []);

  useEffect(() => {
    if (catalogId !== null) loadCatalog(catalogId).catch(fail);
  }, [catalogId, loadCatalog]);

  async function add(courseId: string) {
    if (catalogId === null) return;
    try {
      await api(`/catalogs/${catalogId}/courses`, { method: "POST", body: JSON.stringify({ courseId }) });
      setMessage({ kind: "ok", text: `Added ${courseId}` });
      await loadCatalog(catalogId);
    } catch (err) {
      fail(err);
    }
  }

  async function remove(courseId: string) {
    if (catalogId === null) return;
    try {
      await api(`/catalogs/${catalogId}/courses/${encodeURIComponent(courseId)}`, { method: "DELETE" });
      setMessage({ kind: "ok", text: `Removed ${courseId}` });
      await loadCatalog(catalogId);
    } catch (err) {
      fail(err);
    }
  }

  return (
    <>
      {message && <p className={`msg ${message.kind}`}>{message.text}</p>}

      <section className="card">
        <label>
          Catalog{" "}
          <select value={catalogId ?? ""} onChange={(e) => setCatalogId(Number(e.target.value))}>
            {catalogs.map((c) => (
              <option key={c.id} value={c.id}>
                {c.name}
              </option>
            ))}
          </select>
        </label>
      </section>

      <section className="card">
        <h2>Courses in this catalog</h2>
        <CourseTable rows={courses} action="Remove" onAction={(id) => void remove(id)} empty="This catalog is empty." />
      </section>

      <section className="card">
        <h2>Courses you can add</h2>
        <CourseTable
          rows={addable}
          action="Add"
          onAction={(id) => void add(id)}
          empty="Nothing to add (only courses from departments you manage are shown)."
        />
      </section>
    </>
  );
}

function CourseTable(props: {
  rows: CourseRow[];
  action: string;
  onAction: (courseId: string) => void;
  empty: string;
}) {
  if (props.rows.length === 0) return <p className="muted">{props.empty}</p>;
  return (
    <table>
      <thead>
        <tr>
          <th>Course</th>
          <th>Name</th>
          <th>Credits</th>
          <th>Department</th>
          <th />
        </tr>
      </thead>
      <tbody>
        {props.rows.map((c) => (
          <tr key={c.courseId}>
            <td>{c.courseId}</td>
            <td>{c.courseName}</td>
            <td>{c.creditHours}</td>
            <td>{c.department}</td>
            <td>
              <button onClick={() => props.onAction(c.courseId)}>{props.action}</button>
            </td>
          </tr>
        ))}
      </tbody>
    </table>
  );
}
