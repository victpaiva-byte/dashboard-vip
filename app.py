import streamlit as st
import pandas as pd
import plotly.express as px

st.set_page_config(page_title="Dashboard VIP", layout="wide")

@st.cache_data
def load_data():
    url = "https://tess-cdn.pareto.io/assets/uploads/a7e907d2-1619-47d3-99a8-911c2add131c.xlsx"
    df = pd.read_excel(url, engine="openpyxl")
    date_cols = ["data_registro", "data_nascimento", "last_dep_date", "first_dep_date", 
                 "last_withd_date", "last_bet_date", "last_login_date"]
    for col in date_cols:
        if col in df.columns:
            df[col] = pd.to_datetime(df[col], errors="coerce")
    if "idade" in df.columns:
        df["idade"] = pd.to_numeric(df["idade"], errors="coerce")
    return df

def br_currency(value):
    if pd.isna(value): return "R$ 0,00"
    return f"R$ {value:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")

st.title("💎 Dashboard Jogadores VIP")
df = load_data()

st.sidebar.header("Filtros")
periodo = st.sidebar.selectbox("Período", ["D1", "D7", "D30", "D60", "D90"], index=2)
df_filtered = df.copy()

if "current_segmentation" in df.columns:
    segs = sorted(df["current_segmentation"].dropna().unique().tolist())
    if segs:
        seg_sel = st.sidebar.multiselect("Segmentação", segs, default=segs)
        if seg_sel: df_filtered = df_filtered[df_filtered["current_segmentation"].isin(seg_sel)]

pagina = st.sidebar.radio("Navegação", ["Visão Geral", "Segmentação", "Tabela"])

if pagina == "Visão Geral":
    st.header("Visão Geral")
    col1, col2, col3 = st.columns(3)
    col1.metric("Jogadores", len(df_filtered))
    col2.metric("GGR LT", br_currency(df_filtered["GGR_LT"].sum() if "GGR_LT" in df_filtered else 0))
    col3.metric("Depósitos LT", br_currency(df_filtered["deposits_amount_LT"].sum() if "deposits_amount_LT" in df_filtered else 0))

    if "current_segmentation" in df_filtered.columns:
        seg_data = df_filtered.groupby("current_segmentation")["GGR_LT"].sum().reset_index()
        fig = px.bar(seg_data, x="current_segmentation", y="GGR_LT", title="GGR por Segmentação")
        st.plotly_chart(fig, use_container_width=True)

elif pagina == "Segmentação":
    st.header("Segmentação")
    if "current_segmentation" in df_filtered.columns:
        seg_stats = df_filtered.groupby("current_segmentation").agg({"c_ecr_id": "count", "GGR_LT": "sum"}).reset_index()
        seg_stats.columns = ["Segmentação", "Jogadores", "GGR LT"]
        st.dataframe(seg_stats, use_container_width=True)

elif pagina == "Tabela":
    st.header("Tabela Detalhada")
    busca = st.text_input("Buscar")
    df_table = df_filtered
    if busca:
        mask = df_table["nome"].astype(str).str.contains(busca, case=False, na=False) if "nome" in df_table else pd.Series(False, index=df_table.index)
        df_table = df_table[mask]
    st.dataframe(df_table.head(100), use_container_width=True)
