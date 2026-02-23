import streamlit as st
import numpy as np
import pandas as pd
import plotly.graph_objects as go
from scipy.stats import norm
import scipy.optimize as opt
import database as db  # Importing our new database module

# --- CORE PRICING ENGINE ---
def black_scholes(S, K, T, r, sigma, option_type="Call"):
    """Calculates the Black-Scholes price for European options."""
    if T <= 0: return max(S - K, 0) if option_type == "Call" else max(K - S, 0)
    d1 = (np.log(S / K) + (r + 0.5 * sigma**2) * T) / (sigma * np.sqrt(T))
    d2 = d1 - sigma * np.sqrt(T)
    if option_type == "Call":
        return S * norm.cdf(d1) - K * np.exp(-r * T) * norm.cdf(d2)
    else:
        return K * np.exp(-r * T) * norm.cdf(-d2) - S * norm.cdf(-d1)

def calculate_greeks(S, K, T, r, sigma):
    """Calculates Option Prices and 1st/2nd order Greeks."""
    if T <= 0: T = 1e-5 
    d1 = (np.log(S / K) + (r + 0.5 * sigma**2) * T) / (sigma * np.sqrt(T))
    d2 = d1 - sigma * np.sqrt(T)
    
    c_price = S * norm.cdf(d1) - K * np.exp(-r * T) * norm.cdf(d2)
    p_price = K * np.exp(-r * T) * norm.cdf(-d2) - S * norm.cdf(-d1)
    
    delta_call, delta_put = norm.cdf(d1), -norm.cdf(-d1)
    gamma = norm.pdf(d1) / (S * sigma * np.sqrt(T))
    vega = S * norm.pdf(d1) * np.sqrt(T) / 100
    theta_call = (- (S * norm.pdf(d1) * sigma) / (2 * np.sqrt(T)) - r * K * np.exp(-r * T) * norm.cdf(d2)) / 365
    theta_put = (- (S * norm.pdf(d1) * sigma) / (2 * np.sqrt(T)) + r * K * np.exp(-r * T) * norm.cdf(-d2)) / 365
    rho_call = (K * T * np.exp(-r * T) * norm.cdf(d2)) / 100
    rho_put = (-K * T * np.exp(-r * T) * norm.cdf(-d2)) / 100
    
    return {"Price": (c_price, p_price), "Delta": (delta_call, delta_put), "Gamma": gamma, "Vega": vega, "Theta": (theta_call, theta_put), "Rho": (rho_call, rho_put)}

def implied_volatility(market_price, S, K, T, r, option_type="Call"):
    """Calculates Implied Volatility using Brent's method."""
    if market_price <= 0 or T <= 0: return np.nan
    if option_type == "Call" and market_price < max(0, S - K * np.exp(-r * T)): return np.nan
    if option_type == "Put" and market_price < max(0, K * np.exp(-r * T) - S): return np.nan

    def objective_function(sigma):
        return black_scholes(S, K, T, r, sigma, option_type) - market_price

    try:
        result = opt.brentq(objective_function, 1e-4, 5.0)
        return result
    except ValueError:
        print('Alguma inconsistência nos parâmetros. Verifique os inputs e tente novamente.')
        return np.nan

# --- GLOBAL SIDEBAR ---
st.set_page_config(page_title="Black-Scholes Terminal", layout="wide", initial_sidebar_state="expanded")

st.markdown("""
<style>
    .call-card { background-color: #2E7D32; color: white; padding: 20px; border-radius: 10px; text-align: center; font-size: 22px; font-weight: bold; margin-bottom: 15px; }
    .put-card { background-color: #C62828; color: white; padding: 20px; border-radius: 10px; text-align: center; font-size: 22px; font-weight: bold; margin-bottom: 15px; }
</style>
""", unsafe_allow_html=True)

st.title("Black-Scholes Pricing Model: Advanced Option Analytics")

# --- SIDEBAR GLOBAL ---
st.sidebar.title("Black-Scholes Model")
st.sidebar.header("Global Market Parameters")
S = st.sidebar.number_input("Spot Price (S)", value=100.0, step=1.0)
r_pct = st.sidebar.number_input("Risk-Free Rate (%)", value=5.0, step=0.1) / 100
vol_pct = st.sidebar.number_input("Implied Volatility (%)", value=20.0, step=1.0) / 100

st.sidebar.markdown("---")
st.sidebar.header("Heatmap Parameters")
min_spot, max_spot =  st.sidebar.slider("Select a range of Spot Prices", float(S*0.5), float(S* 2.0), (float(S * 0.8), float(S * 1.2)), step=1.)
min_vol, max_vol =  st.sidebar.slider("Select a range of Vol", 0., 200.*vol_pct, (85.*vol_pct, 115.*vol_pct), step=1.)

# Initialize Session State for the Portfolio Builder
if 'portfolio_df' not in st.session_state:
    st.session_state.portfolio_df = pd.DataFrame({
        "Type": ["Call", "Put"],
        "Strike": [105.0, 95.0],
        "Position": [1, 1],
        "Premium": [2.5, 3.0]
    })


# Tabs Definition
tab1, tab2, tab3 = st.tabs(["1. Single Option & Heatmap", "2. Portfolio Strategy Builder", "3. Volatility Surface (3D)"])

# ==========================================
# TAB 1: SINGLE OPTION & HEATMAP
# ==========================================
with tab1:
    col_in1, col_in2, col_in3 = st.columns(3)
    K = col_in1.number_input("Strike (K)", value=100.0, step=1.0)
    t_days = col_in2.number_input("Days to Expiry", value=365, min_value=1)
    suggested_price = black_scholes(S, K, t_days/365, r_pct, vol_pct, "Call")
    market_price = col_in3.number_input("Market/Purchase Price (for IV & PnL)", value=suggested_price, step=0.1)
    
    T = t_days / 365
    greeks = calculate_greeks(S, K, T, r_pct, vol_pct)
    
    # Cards de Preço Teórico
    c_price, p_price = greeks["Price"]
    col_c, col_p = st.columns(2)
    col_c.markdown(f'<div class="call-card">Theoretical CALL Value<br>${c_price:.2f}</div>', unsafe_allow_html=True)
    col_p.markdown(f'<div class="put-card">Theoretical PUT Value<br>${p_price:.2f}</div>', unsafe_allow_html=True)
    
    # Gregas e Calculadora de IV Lado a Lado
    col_greeks, col_iv = st.columns([1, 1.2])
    
    with col_greeks:
        st.subheader("📌 Greeks")
        df_greeks = pd.DataFrame({
            "Greek": ["Delta", "Gamma", "Vega", "Theta", "Rho"],
            "Call": [f"{greeks['Delta'][0]:.4f}", f"{greeks['Gamma']:.4f}", f"{greeks['Vega']:.4f}", f"{greeks['Theta'][0]:.4f}", f"{greeks['Rho'][0]:.4f}"],
            "Put": [f"{greeks['Delta'][1]:.4f}", f"{greeks['Gamma']:.4f}", f"{greeks['Vega']:.4f}", f"{greeks['Theta'][1]:.4f}", f"{greeks['Rho'][1]:.4f}"]
        })
        st.dataframe(df_greeks, hide_index=True, use_container_width=True)
        
    with col_iv:
        st.subheader("🎯 Implied Volatility Solver")
        iv_type = st.radio("Calculate IV for:", ["Call", "Put"], horizontal=True)
        calc_iv = implied_volatility(market_price, S, K, T, r_pct, iv_type)
        
        if np.isnan(calc_iv):
            st.error("Market Price breaks arbitrage bounds. IV cannot be calculated.")
        else:
            st.success(f"**Calculated Implied Volatility:** {calc_iv*100:.2f}%")
            
            p_range = np.linspace(market_price * 0.5, market_price * 1.5, 20)
            print(p_range)
            fig_iv = go.Figure()
            for spot_shock in [S * 0.9, S, S * 1.1]:
                ivs = [implied_volatility(p, spot_shock, K, T, r_pct, iv_type) * 100 for p in p_range]
                print(ivs)
                fig_iv.add_trace(go.Scatter(x=ivs, y=p_range, mode='lines', name=f"Spot = {spot_shock:.1f}"))
            
            fig_iv.update_layout(title="IV Sensitivity vs Option Price", yaxis_title="Option Market Price ($)", xaxis_title="Implied Volatility (%)", height=300, margin=dict(t=30, b=0))
            st.plotly_chart(fig_iv, use_container_width=True)

    # HEATMAPS
    st.markdown("---")
    st.subheader("Options Price - Interactive Heatmap")

    s_range = np.linspace(min_spot, max_spot, 10)
    v_range = np.linspace(min_vol/100, max_vol/100, 10)

    def generate_heatmap_data(opt_type):
        z_pnl = []
        text_labels = []
        z_current_val = []

        for v in v_range:
            row = []
            labels = []
            row_current_val = []
            for s_val in s_range:
                res = calculate_greeks(s_val, K, T, r_pct, v)
                val = round(res["Price"][0],2) if opt_type == "Call" else res["Price"][1]
                pnl = val - market_price
                row.append(pnl)
                row_current_val.append(val)
                labels.append(f"Spot: {s_val:.2f}<br>Vol: {v*100:.1f}%<br>PnL: ${pnl:.2f}")
            z_pnl.append(row)
            z_current_val.append(row_current_val)
            text_labels.append(labels)
        return z_pnl, z_current_val, text_labels

    z_pnl_call, z_val_call, labels_call = generate_heatmap_data("Call")
    z_pnl_put, z_val_put, labels_put = generate_heatmap_data("Put")

    
    col_heat_call, col_heat_put = st.columns(2)

    with col_heat_call:
        st.write("**Call Price Heatmap**")
        fig_call = go.Figure(data=go.Heatmap(
            z=z_pnl_call, x=np.round(s_range, 2), y=np.round(v_range, 2),
            colorscale='RdYlGn', text=z_val_call, texttemplate="%{text:.2f}",
            hoverinfo='text', hovertext=labels_call
        ))
        fig_call.update_layout(xaxis_title="Spot Price", yaxis_title="Volatility", height=500, margin=dict(l=0, r=0, t=30, b=0))
        st.plotly_chart(fig_call, use_container_width=True)

    with col_heat_put:
        st.write("**Put Price Heatmap**")
        fig_put = go.Figure(data=go.Heatmap(
            z=z_pnl_put, x=np.round(s_range, 2), y=np.round(v_range, 2),
            colorscale='RdYlGn', text=z_val_put, texttemplate="%{text:.2f}",
            hoverinfo='text', hovertext=labels_put
        ))
        fig_put.update_layout(xaxis_title="Spot Price", yaxis_title="Volatility", height=500, margin=dict(l=0, r=0, t=30, b=0))
        st.plotly_chart(fig_put, use_container_width=True)

# ==========================================
# TAB 2: PORTFOLIO STRATEGY BUILDER
# ==========================================
with tab2:
    st.header("Complex Strategy Visualizer & Database")
    st.write(f"Combine multiple options to create strategies. **Note:** Uses global Implied Volatility ({vol_pct*100:.1f}%).")
    
    # --- DATABASE INTEGRATION (SAVE/LOAD) ---
    st.markdown("### 💾 Database Management")
    
    # Create a unique session variable for the username
    if 'current_user' not in st.session_state:
        st.session_state.current_user = "guest"
        
    st.info("💡 Enter a unique Workspace ID (e.g., your name) to isolate your saved portfolios from other visitors.")
    current_user = st.text_input("Workspace ID / Username:", value=st.session_state.current_user)
    st.session_state.current_user = current_user

    st.markdown("<br>", unsafe_allow_html=True)
    col_db1, col_db2 = st.columns(2)
    
    with col_db1:
        st.write("**Save Current Strategy**")
        portfolio_name = st.text_input("Enter Portfolio Name to Save:", value="Guest Portfolio")
        if st.button("Save to Database"):
            if portfolio_name and current_user:
                # Pass the current_user to the database
                success, msg = db.save_portfolio(current_user, portfolio_name, S, vol_pct, st.session_state.portfolio_df)
                if success:
                    st.success(msg)
                else:
                    st.error(msg)
            else:
                st.warning("Please enter a Workspace ID and a Portfolio Name.")
                
    with col_db2:
        st.write("**Load Saved Strategy**")
        # Load only the portfolios belonging to the current_user
        saved_portfolios = db.load_portfolios(current_user)
        
        if saved_portfolios:
            port_dict = {p['portfolio_name']: p for p in saved_portfolios}
            selected_port_name = st.selectbox("Select Portfolio:", list(port_dict.keys()))
            
            if st.button("Load Portfolio"):
                loaded_data = port_dict[selected_port_name]['legs_data']
                st.session_state.portfolio_df = pd.DataFrame(loaded_data)
                st.success(f"Loaded '{selected_port_name}' successfully!")
                st.rerun()
        else:
            st.info(f"No portfolios found for workspace '{current_user}'.")

    st.markdown("---")
    st.write("**Edit Strategy Legs:**")
    # Bind the data editor to the session state
    edited_df = st.data_editor(st.session_state.portfolio_df, 
                               column_config = {"Type":
                                   st.column_config.SelectboxColumn("Type", options=["Call", "Put"], width="150px")},
                               num_rows="dynamic",
                               use_container_width=True)
    # Update session state if user makes edits
    st.session_state.portfolio_df = edited_df
    
        
    button_calculate = st.button("Calculate Portfolio Payoff")    
    spot_range = st.slider("Select Spot Price Range for Payoff Chart", float(S*0.5), float(S*2.0), (float(S*0.8), float(S*1.2)), step=1.0)
    spot_range = np.linspace(spot_range[0], spot_range[1], 100)
    
    if button_calculate:

        total_payoff = np.zeros_like(spot_range)
        total_delta = 0.0
        
        for index, row in edited_df.iterrows():
            pos = float(row["Position"])
            k_leg = float(row["Strike"])
            prem = float(row["Premium"])
            opt_type = row["Type"]
            
            if opt_type == "Call":
                payoff = np.maximum(spot_range - k_leg, 0) - prem
            else:
                payoff = np.maximum(k_leg - spot_range, 0) - prem
                
            total_payoff += payoff * pos
            
            greeks_leg = calculate_greeks(S, k_leg, 30/365, r_pct, vol_pct)
            d = greeks_leg["Delta"][0] if opt_type == "Call" else greeks_leg["Delta"][1]
            total_delta += d * pos

        # fig_payoff = go.Figure()
        # fig_payoff.add_trace(go.Scatter(x=spot_range, y=total_payoff, fill='tozeroy', name="Total PnL", 
        #                                 fillcolor='rgba(0, 128, 0, 0.2)' if sum(total_payoff)>0 else 'rgba(255, 0, 0, 0.2)'))
        # fig_payoff.add_hline(y=0, line_dash="dash", line_color="white")
        # fig_payoff.update_layout(title=f"Strategy Payoff at Expiry (Total Portfolio Delta: {total_delta:.3f})", 
        #                          xaxis_title="Spot Price at Expiry", yaxis_title="PnL ($)", height=500)
        # st.plotly_chart(fig_payoff, use_container_width=True)
        
        # Split the payoff into positive (profit) and negative (loss) areas
        y_pos = np.where(total_payoff > 0, total_payoff, 0)
        y_neg = np.where(total_payoff <= 0, total_payoff, 0)

        fig_payoff = go.Figure()

        # 1. Fill Profit Area (Green)
        fig_payoff.add_trace(go.Scatter(
            x=spot_range, 
            y=y_pos, 
            fill='tozeroy', 
            mode='none', # Hides the line itself, just keeps the fill
            fillcolor='rgba(0, 128, 0, 0.3)', 
            name="Profit",
            showlegend=False
        ))

        # 2. Fill Loss Area (Red)
        fig_payoff.add_trace(go.Scatter(
            x=spot_range, 
            y=y_neg, 
            fill='tozeroy', 
            mode='none', 
            fillcolor='rgba(255, 0, 0, 0.3)', 
            name="Loss",
            showlegend=False
        ))

        # 3. Draw the main continuous payoff line
        fig_payoff.add_trace(go.Scatter(
            x=spot_range, 
            y=total_payoff, 
            mode='lines',
            line=dict(color='white', width=2),
            name="Total PnL"
        ))

        fig_payoff.add_hline(y=0, line_dash="dash", line_color="gray")
        fig_payoff.update_layout(
            title=f"Strategy Payoff at Expiry (Total Portfolio Delta: {total_delta:.3f})", 
            xaxis_title="Spot Price at Expiry", 
            yaxis_title="PnL ($)", 
            height=500
        )
        
        st.plotly_chart(fig_payoff, use_container_width=True)

# ==========================================
# TAB 3: VOLATILITY SURFACE
# ==========================================
with tab3:
    st.header("3D Volatility Surface Generator")
    st.write("Visualização da 'Smile' de volatilidade interpolando strikes e maturidades.")
    
    col_s1, col_s2 = st.columns(2)
    atm_vol = col_s1.number_input("ATM Volatility (%)", value=20.0, step=1.0) / 100
    skew = col_s2.slider("Volatility Skew Factor", min_value=0.0, max_value=2.0, value=0.5, step=0.1)
    
    strikes = np.linspace(S * 0.7, S * 1.3, 20)
    maturities_days = np.linspace(10, 365, 20)
    maturities_years = maturities_days / 365
    
    X, Y = np.meshgrid(strikes, maturities_years)
    
    moneyness = (X / S) - 1
    Z = atm_vol + skew * (moneyness**2) + 0.05 * np.exp(-Y)
    
    
    fig_surf = go.Figure(data=[go.Surface(z=Z*100, x=X, y=maturities_days, colorscale='Viridis')])
    fig_surf.update_layout(title="Implied Volatility Surface", 
                           scene=dict(xaxis_title="Strike Price", 
                                      yaxis_title="Days to Expiry", 
                                      zaxis_title="Implied Volatility (%)"),
                           height=700, margin=dict(l=0, r=0, b=0, t=40))
    st.plotly_chart(fig_surf, use_container_width=True)