import type { PipelineTask } from "../services/api";
import { StatusBadge } from "./StatusBadge";

type Props = { tasks: PipelineTask[] };

export function TaskTimeline({ tasks }: Props) {
  if (!tasks.length) {
    return <p className="muted">No task records for this run.</p>;
  }
  return (
    <div className="timeline">
      {tasks.map((t) => (
        <div key={t.task_id} className="timeline-row">
          <div className="task-name">{t.task_id.replace(/_/g, " ")}</div>
          <div className="muted">
            {t.rows_in != null || t.rows_out != null ? (
              <>
                in {t.rows_in ?? "—"} / out {t.rows_out ?? "—"}
              </>
            ) : (
              "—"
            )}
          </div>
          <StatusBadge status={t.status} />
        </div>
      ))}
    </div>
  );
}
