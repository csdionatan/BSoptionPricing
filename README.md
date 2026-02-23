# 📈 Pro Quant Terminal: Advanced Options Analytics

![Python](https://img.shields.io/badge/Python-3.9%2B-blue)
![Streamlit](https://img.shields.io/badge/Streamlit-1.30.0-FF4B4B)
![Finance](https://img.shields.io/badge/Domain-Quantitative%20Finance-006400)
![License](https://img.shields.io/badge/License-MIT-gray)

> A full-stack Quantitative Finance web application for options pricing, portfolio risk analysis, and implied volatility surface generation. Built to demonstrate applied financial mathematics and Python engineering.

## 🚀 Overview

This project implements an interactive financial terminal capable of modeling European options using the **Black-Scholes-Merton** differential equation. It goes beyond simple pricing by offering real-world quantitative tools used on trading desks, including Volatility Surface generation, Newton-Raphson Implied Volatility root-finding, and multi-leg portfolio payoff visualizations.

### 🔑 Key Features
* **Black-Scholes Pricing Engine:** Accurate valuation of European Calls and Puts.
* **Greeks Calculation:** Analytical calculation of 1st and 2nd order derivatives (Delta, Gamma, Vega, Theta, Rho) for robust risk management.
* **Implied Volatility Solver:** Uses Brent's numerical optimization method to reverse-engineer Implied Volatility from market prices.
* **Interactive Heatmaps (Plotly):** Simulates portfolio PnL scenarios by shocking Spot Prices and Volatility (Stress Testing).
* **Strategy Builder:** Construct and visualize payoffs for complex multi-leg options strategies (e.g., Iron Condors, Straddles).
* **Volatility Surface (3D):** Synthetic generation and 3D visualization of the Volatility Smile/Skew across strikes and expiries.

## ⚙️ Mathematical Foundation

The core engine relies on the Black-Scholes formula for a non-dividend paying stock:

$$C(S,t) = S \cdot N(d_1) - K e^{-r(T-t)} \cdot N(d_2)$$

Where:
* $d_1 = \frac{\ln(S/K) + (r + \frac{\sigma^2}{2})(T-t)}{\sigma \sqrt{T-t}}$
* $d_2 = d_1 - \sigma \sqrt{T-t}$

*Implied Volatility* is calculated by finding the root $\sigma$ of the objective function: $f(\sigma) = C_{BS}(\sigma) - C_{Market} = 0$.

## 💻 Installation & Usage

1. **Clone the repository:**
   ```bash
   git clone [https://github.com/yourusername/pro-quant-terminal.git](https://github.com/yourusername/pro-quant-terminal.git)
   cd pro-quant-terminal
   ```
2
. **Create a virtual environment & install dependencies:**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows use `venv\Scripts\activate`
   pip install -r requirements.txt
   ```
   Required packages: `streamlit`, `numpy`, `pandas`, `scipy`, `plotly`.

3. **Run the application:**
   ```bash
   streamlit run main.py
   ```


🏗️ Architecture & Cloud Deployment
This app is designed to be hosted on Streamlit Community Cloud.

Future Roadmap (Data Engineering):
To persist user simulation scenarios and historical calculations, the architecture supports integration with PostgreSQL (via Supabase). By capturing data logs of stressed scenarios, the system can support backtesting frameworks—a critical component in algorithmic trading.

👨‍💻 About the Author
I am an aspiring Quantitative Developer / Trader passionate about the intersection of software engineering, data science, and financial markets.

Feel free to connect with me on LinkedIn.