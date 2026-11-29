import { STATUS_TONE } from "../../utils/constants";
import { label } from "../../utils/format";

export default function StatusBadge({ status }) {
  return <span className={`badge badge-${STATUS_TONE[status] || "grey"}`}>{label(status)}</span>;
}
