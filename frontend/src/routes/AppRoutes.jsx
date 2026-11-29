import { Route, Routes } from "react-router-dom";
import MainLayout from "../components/layout/MainLayout";
import LoginPage from "../pages/auth/LoginPage";
import RegisterPage from "../pages/auth/RegisterPage";
import ProfilePage from "../pages/auth/ProfilePage";
import AdminDashboard from "../pages/admin/AdminDashboard";
import AdminAnalyticsPage from "../pages/admin/AdminAnalyticsPage";
import AdminDeliveriesPage from "../pages/admin/AdminDeliveriesPage";
import AdminPaymentsPage from "../pages/admin/AdminPaymentsPage";
import BuyerOrdersPage from "../pages/buyer/BuyerOrdersPage";
import CartPage from "../pages/buyer/CartPage";
import CheckoutPage from "../pages/buyer/CheckoutPage";
import OrderDetailPage from "../pages/buyer/OrderDetailPage";
import FarmerDashboard from "../pages/farmer/FarmerDashboard";
import FarmerListingsPage from "../pages/farmer/FarmerListingsPage";
import FarmerOrdersPage from "../pages/farmer/FarmerOrdersPage";
import ListingFormPage from "../pages/farmer/ListingFormPage";
import AboutPage from "../pages/public/AboutPage";
import HomePage from "../pages/public/HomePage";
import ListingDetailPage from "../pages/public/ListingDetailPage";
import MarketplacePage from "../pages/public/MarketplacePage";
import NotFoundPage from "../pages/public/NotFoundPage";
import NotificationsPage from "../pages/public/NotificationsPage";
import SupportPage from "../pages/public/SupportPage";
import TransporterDeliveriesPage from "../pages/transporter/TransporterDeliveriesPage";
import ProtectedRoute from "./ProtectedRoute";

export default function AppRoutes() {
  return (
    <Routes>
      {/* Auth pages have their own full-screen layout */}
      <Route path="/login" element={<LoginPage />} />
      <Route path="/register" element={<RegisterPage />} />

      <Route element={<MainLayout />}>
        {/* public */}
        <Route path="/" element={<HomePage />} />
        <Route path="/marketplace" element={<MarketplacePage />} />
        <Route path="/marketplace/:id" element={<ListingDetailPage />} />
        <Route path="/about" element={<AboutPage />} />

        {/* any logged-in user */}
        <Route element={<ProtectedRoute />}>
          <Route path="/profile" element={<ProfilePage />} />
          <Route path="/notifications" element={<NotificationsPage />} />
          <Route path="/support" element={<SupportPage />} />
        </Route>

        {/* buyer */}
        <Route element={<ProtectedRoute roles={["buyer"]} />}>
          <Route path="/cart" element={<CartPage />} />
          <Route path="/checkout" element={<CheckoutPage />} />
          <Route path="/orders" element={<BuyerOrdersPage />} />
        </Route>
        {/* order detail is shared by buyer, farmer and admin */}
        <Route element={<ProtectedRoute roles={["buyer", "farmer", "admin"]} />}>
          <Route path="/orders/:id" element={<OrderDetailPage />} />
        </Route>

        {/* farmer */}
        <Route element={<ProtectedRoute roles={["farmer"]} />}>
          <Route path="/farmer" element={<FarmerDashboard />} />
          <Route path="/farmer/listings" element={<FarmerListingsPage />} />
          <Route path="/farmer/listings/new" element={<ListingFormPage />} />
          <Route path="/farmer/listings/:id/edit" element={<ListingFormPage />} />
          <Route path="/farmer/orders" element={<FarmerOrdersPage />} />
        </Route>

        {/* transporter */}
        <Route element={<ProtectedRoute roles={["transporter"]} />}>
          <Route path="/transporter" element={<TransporterDeliveriesPage />} />
        </Route>

        {/* admin */}
        <Route element={<ProtectedRoute roles={["admin"]} />}>
          <Route path="/admin" element={<AdminDashboard />} />
          <Route path="/admin/analytics" element={<AdminAnalyticsPage />} />
          <Route path="/admin/payments" element={<AdminPaymentsPage />} />
          <Route path="/admin/deliveries" element={<AdminDeliveriesPage />} />
        </Route>

        <Route path="*" element={<NotFoundPage />} />
      </Route>
    </Routes>
  );
}
