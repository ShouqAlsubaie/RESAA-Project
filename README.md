# RESAA — AI-Powered Platform for Smart and Transparent Land Auctions

RESAA is an AI-powered real estate auction platform designed to bring transparency, fairness, and efficiency to land auctions in Saudi Arabia. It connects sellers and bidders through a secure, data-driven system that combines intelligent price analytics with real-time fraud detection — supporting confident, informed decisions on both sides of the auction.

This repository contains the full implementation delivered as part of our CPIT-499 Graduation Project II at King Abdulaziz University.

## The Problem

Land auctions in Saudi Arabia face recurring challenges that hurt both sellers and bidders:

- **Price uncertainty** — buyers risk overpaying, sellers struggle to set a competitive opening price
- **Poor auction timing** — sellers have no reliable way to know when to list for maximum participation
- **Fraudulent bidding** — no built-in protection against suspicious or manipulative bidding behavior

RESAA addresses each of these with a dedicated AI model, wrapped in a single, easy-to-use platform.

## Key Features

- 🏷️ **Fair Price Estimation** — market-based price predictions so bidders can judge true property value
- 📈 **Opening Price Recommendations** — AI-suggested starting prices to help sellers launch competitive auctions
- ⏱️ **Optimal Auction Timing** — data-driven guidance on the best time to list a property
- 🚨 **Fraud Detection** — real-time monitoring that flags suspicious bidding activity during live auctions
- 🔍 **Interactive Browsing & Filtering** — map-based search and comparison tools for exploring listings
- 📊 **Seller Dashboard** — performance charts and auction summary metrics for sellers

## Tech Stack

| Layer | Technology |
|---|---|
| Frontend | React |
| Backend / AI API | Flask (Python) |
| Database & Auth | Supabase |
| Machine Learning | Python, scikit-learn, pandas, CatBoost |
| Real Estate Data | Aqarsas API |
| Version Control | GitHub |

## AI Models

RESAA runs five machine learning models behind the scenes:

1. **Land Price Prediction Model** — estimates fair market value for a property
2. **Opening Price Recommendation Model** — suggests a competitive starting bid
3. **Optimal Auction Timing Model** — recommends the best time window to list an auction
4. **Land-Use Recommendation Model** — suggests suitable development types
5. **Fraud Detection Model** — flags suspicious bidding patterns in real time

## Project Structure

```
├── src/
│   ├── app/
│   │   ├── components/     # UI components (auction, wallet, profile, forms, etc.)
│   │   └── models/          # Data models (Bidder, Property, Seller, User)
│   ├── lib/                 # Supabase client and shared utilities
│   ├── styles/               # Tailwind and theme styling
│   └── types/                # TypeScript types
├── Resaa_AI/                 # AI/ML models and Flask API
└── catboost_info/            # Model training logs
```

## Methodology

The project followed a structured **Waterfall development model**, starting with requirements elicitation through interviews and questionnaires with real estate stakeholders in Saudi Arabia, followed by use-case analysis, object-oriented system design (UML class, sequence, and ER diagrams), implementation, and testing.

## Team

Developed as a Graduation Project (CPIT-499) at the **Department of Information Technology, Faculty of Computing and Information Technology, King Abdulaziz University**, Jeddah — Spring 2026.

- Ola Al-Asmari
- Shouq Al-Subaie
- Elaf Basmair

## Getting Started

### Prerequisites
- Node.js and npm
- Python 3.x
- A Supabase project (URL + API key)

### Frontend
```bash
npm install
npm run dev
```

### Backend / AI API
```bash
cd Resaa_AI
pip install -r requirements.txt
python app.py
```

Add your Supabase and API credentials to a `.env` file before running the project.
