import { Link } from "react-router-dom";
import Logo from "../common/Logo";

export default function Footer() {
  return (
    <footer className="footer">
      <div className="footer-inner">
        <Logo tagline="Empowering Kenyan Farmers" />
        <span className="spacer" />
        <Link to="/about">About</Link>
        <Link to="/support">Help</Link>
        <Link to="/support">Contact</Link>
        {/* SAMPLE links - replace with your real social pages */}
        <a href="https://facebook.com/your-page" target="_blank" rel="noopener noreferrer">Facebook</a>
        <a href="https://x.com/your-handle" target="_blank" rel="noopener noreferrer">X</a>
        <a href="https://youtube.com/@your-channel" target="_blank" rel="noopener noreferrer">YouTube</a>
      </div>
    </footer>
  );
}
