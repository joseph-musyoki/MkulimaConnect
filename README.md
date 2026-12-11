# MkulimaConnect 🌱
### Empowering Kenyan Farmers

**MkulimaConnect** is a web-based agricultural marketplace designed to connect farmers directly with buyers across Kenya. The platform provides a digital environment where farmers can showcase their agricultural products, manage orders, and reach potential customers while buyers can conveniently discover and purchase farm produce.

The project aims to promote digital agriculture, improve market accessibility, and contribute to **Sustainable Development Goal 12: Responsible Consumption and Production**.

## 🎯 Project Objectives

- Connect farmers directly with potential buyers.
- Provide an accessible online marketplace for agricultural products.
- Simplify product discovery and purchasing.
- Support digital payment integration.
- Improve agricultural order and delivery management.
- Encourage responsible agricultural consumption and production.

## ✨ Key Features

### 1. User Management
- User registration and login.
- Authentication and role-based access.
- Farmer and buyer accounts.
- User profile management.

### 2. Agricultural Marketplace
- Browse agricultural products.
- View product categories.
- Search and discover farm produce.
- View individual product details and prices.

### 3. Farmer Dashboard
- Manage agricultural listings.
- Add and update products.
- Monitor incoming orders.
- Manage order fulfilment.

### 4. Buyer Features
- Browse available farm produce.
- Add products to cart.
- Place orders.
- Track order information.

### 5. Payments
- M-Pesa Daraja API integration.
- STK Push payment initiation.
- Payment status management.

*Note: M-Pesa integration is currently configured for sandbox testing.*

### 6. Logistics and Delivery
- Order and delivery management.
- Farmer order preparation.
- Delivery coordination.

### 7. USSD Integration
- USSD-based farmer interaction.
- Supports testing of agricultural services through a mobile-phone menu.

## 🛠️ Technologies Used

| Component | Technology |
|---|---|
| Frontend | React.js |
| Build Tool | Vite |
| Styling | CSS / Bootstrap |
| Backend | Python / Django |
| API | Django REST Framework |
| Database | PostgreSQL |
| Authentication | JWT |
| Payments | Safaricom Daraja API |
| USSD / SMS | Africa's Talking |
| Frontend Hosting | Vercel |
| Backend Hosting | Render |
| Version Control | Git and GitHub |

## 🏗️ System Architecture

The application follows a client-server architecture.

1. The React frontend provides the user interface.
2. The Django REST API handles application logic and requests.
3. PostgreSQL stores application data.
4. External services support payment and USSD functionality.

## 🚀 Live Application

- **Frontend:** https://mkulima-connect-zeta.vercel.app/
- **Backend API:** https://mkulimaconnect-api.onrender.com/

## 📸 Application Screenshots

Add screenshots demonstrating the main user journey.

| Screenshot | Description |
|---|---|
| Homepage | Application landing page |
| Marketplace | Available agricultural products |
| Product Details | Individual product information |
| Checkout / Orders | Buyer purchasing and order process |
| Farmer Dashboard | Farmer product and order management |

Store screenshots in a folder named `screenshots` in the project repository.

## 💻 Running the Project Locally

### Backend Setup

Clone the repository and navigate to the backend directory.

```bash
git clone https://github.com/joseph-musyoki/MkulimaConnect.git
cd MkulimaConnect/backend
```

Create and activate a virtual environment.

```bash
python -m venv shamba
```

On Windows PowerShell:

```powershell
.\shamba\Scripts\Activate.ps1
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Configure your environment variables and database settings.

Run migrations:

```bash
python manage.py migrate
```

Start the development server:

```bash
python manage.py runserver
```

### Frontend Setup

Open another terminal:

```bash
cd MkulimaConnect/frontend
npm install
npm run dev
```

Configure the frontend API URL to point to your running backend.

## 🌍 Sustainable Development Goal

**SDG 12: Responsible Consumption and Production**

MkulimaConnect supports responsible consumption and production by improving access to agricultural products, connecting producers with consumers, and providing digital tools for agricultural market participation.

The platform seeks to reduce barriers between farmers and buyers while encouraging more efficient agricultural market processes.

## 🔮 Future Improvements

- Integration with live M-Pesa payments.
- Live SMS notifications.
- Improved delivery tracking.
- Advanced analytics for farmers.
- Wider adoption of USSD services.
- Enhanced product recommendations.

## 👨‍💻 Developer

**Joseph Musyoki**

Bachelor of Science in Software Engineering

Project: MkulimaConnect

GitHub: https://github.com/joseph-musyoki

Portfolio: https://portfolio-1dvd.vercel.app/

---

*Empowering Kenyan Farmers through Technology.*
