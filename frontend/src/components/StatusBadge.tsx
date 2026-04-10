type Props = { status: string };

export function StatusBadge({ status }: Props) {
  const s = status.toLowerCase();
  let cls = "pill pill-neutral";
  if (s === "success") cls = "pill pill-success";
  else if (s === "failed") cls = "pill pill-fail";
  else if (s === "running") cls = "pill pill-warn";
  return <span className={cls}>{status}</span>;
}
