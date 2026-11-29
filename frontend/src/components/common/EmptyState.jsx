export default function EmptyState({ emoji = "🌱", title, children }) {
  return (
    <div className="empty">
      <div className="emoji">{emoji}</div>
      <h3>{title}</h3>
      {children}
    </div>
  );
}
