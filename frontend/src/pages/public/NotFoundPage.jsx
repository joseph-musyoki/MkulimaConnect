import { Link } from "react-router-dom";
import EmptyState from "../../components/common/EmptyState";

export default function NotFoundPage() {
  return <EmptyState emoji="🌾" title="Page not found"><Link to="/" className="btn btn-primary">Back to home</Link></EmptyState>;
}
