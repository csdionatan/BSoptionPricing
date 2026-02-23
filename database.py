import streamlit as st
from supabase import create_client, Client
import pandas as pd

# Initialize the connection only once using Streamlit's cache
@st.cache_resource
def init_connection() -> Client:
    try:
        url = st.secrets["SUPABASE_URL"]
        key = st.secrets["SUPABASE_KEY"]
        return create_client(url, key)
    except Exception as e:
        st.warning("Database credentials not found in secrets.toml. Local DB features will be disabled.")
        return None

supabase = init_connection()

def save_portfolio(username: str, name: str, spot: float, vol: float, legs_df: pd.DataFrame):
    """Saves the portfolio strategy attached to a specific username."""
    if supabase is None:
        return False, "Database not connected."
    
    try:
        legs_dict = legs_df.to_dict(orient='records')
        
        data = {
            "username": username.strip().lower(), # Normalize the username
            "portfolio_name": name,
            "spot_price": spot,
            "global_vol": vol,
            "legs_data": legs_dict
        }
        
        response = supabase.table("portfolios").insert(data).execute()
        return True, "Portfolio saved successfully!"
    except Exception as e:
        return False, f"Error saving portfolio: {e}"

def load_portfolios(username: str):
    """Fetches portfolios strictly for the given username."""
    if supabase is None or not username:
        return []
    
    try:
        # The .eq() method acts as a SQL WHERE clause (WHERE username = 'X')
        response = supabase.table("portfolios").select("*").eq("username", username.strip().lower()).order("created_at", desc=True).execute()
        return response.data
    except Exception as e:
        st.error(f"Error loading portfolios: {e}")
        return []