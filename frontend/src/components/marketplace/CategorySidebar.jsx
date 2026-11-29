import { LayoutGrid, Tag } from "lucide-react";

export default function CategorySidebar({ categories = [], active, onSelect }) {
  return (
    <aside className="cat-list" aria-label="Categories">
      <button className={`cat-item${!active ? " active" : ""}`} onClick={() => onSelect("")}><LayoutGrid size={20} /> All Products</button>
      {categories.map((c) => (
        <button key={c.id} className={`cat-item${active === c.slug ? " active" : ""}`} onClick={() => onSelect(c.slug)}>
          <Tag size={18} aria-hidden /> {c.name}
        </button>
      ))}
    </aside>
  );
}
