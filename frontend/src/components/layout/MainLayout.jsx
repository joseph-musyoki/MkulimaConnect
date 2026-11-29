import { Outlet } from "react-router-dom";
import BottomNav from "./BottomNav";
import Footer from "./Footer";
import Navbar from "./Navbar";

export default function MainLayout() {
  return (
    <div className="app">
      <Navbar />
      <main className="main"><Outlet /></main>
      <Footer />
      <BottomNav />
    </div>
  );
}
