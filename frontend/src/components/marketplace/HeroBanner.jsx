import { ArrowRight } from "lucide-react";
import { Link } from "react-router-dom";

export default function HeroBanner() {
  return (
    <section className="hero">
      <div>
        <h1>Fresh Produce<br />Direct from <em>Farmers</em></h1>
        <p>Quality. Fair Prices. Better Livelihoods.</p>
        <Link to="/marketplace" className="btn btn-lime btn-lg">Shop Now <ArrowRight size={18} /></Link>
      </div>
    </section>
  );
}
