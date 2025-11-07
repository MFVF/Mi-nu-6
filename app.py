
import streamlit as st
import pandas as pd
import numpy as np
import altair as alt
import io, os, importlib.util, regex
from datetime import datetime

st.set_page_config(page_title="mi Nu", layout="wide")

# Load parser
spec = importlib.util.spec_from_file_location("nu_pdf_parser", os.path.join("parsers","nu_pdf_parser.py"))
nu_pdf_parser = importlib.util.module_from_spec(spec)
spec.loader.exec_module(nu_pdf_parser)

@st.cache_data
def load_rules():
    try:
        return pd.read_csv(os.path.join("data","categorization_rules.csv"))
    except:
        return pd.DataFrame(columns=["keyword","category"])

def normalize_text(s):
    if pd.isna(s): return ""
    s = str(s).lower()
    return regex.sub(r"\s+"," ",s).strip()

def apply_rules(desc, rules_df):
    out = []
    for x in desc.astype(str).fillna(""):
        nx = normalize_text(x)
        hit = None
        for _, r in rules_df.iterrows():
            if regex.search(r["keyword"], nx, flags=regex.IGNORECASE):
                hit = r["category"]
                break
        out.append(hit if hit else "Sin categoría")
    return out


import base64, os
from pathlib import Path

# Brand header with logo
logo_file = os.path.join("data","mi_nu_logo.png")
if os.path.exists(logo_file):
    st.image(logo_file, width=96)
st.markdown("<h1 style='margin-top:-10px'>mi Nu</h1>", unsafe_allow_html=True)
st.caption("Carga tu PDF de Nu y obtén KPIs, gráficos, alertas y exportaciones.")


uploaded = st.file_uploader("Sube uno o varios PDFs de Nu", type=["pdf"], accept_multiple_files=True)
exclude = st.checkbox("Excluir pagos a la tarjeta", value=True)

if not uploaded:
    st.info("Carga al menos un PDF para comenzar.", icon="ℹ️")
    st.stop()

dfs = []
for f in uploaded:
    path = os.path.join("data", f.name)
    with open(path, "wb") as o:
        o.write(f.read())
    df = nu_pdf_parser.read_nu_pdf(path, exclude_payments=exclude)
    if not df.empty:
        dfs.append(df)

if not dfs:
    st.error("No pude extraer transacciones. Verifica que sea un estado de cuenta mensual de Nu.")
    st.stop()

df = pd.concat(dfs, ignore_index=True)
rules = load_rules()
df["categoria"] = apply_rules(df["descripcion"], rules)

# KPIs
df["_mes"] = pd.to_datetime(df["fecha"]).dt.to_period("M").astype(str)
total_gastos = df.loc[df["monto"]<0,"monto"].sum()
total_ingresos = df.loc[df["monto"]>=0,"monto"].sum()
neto = total_ingresos + total_gastos
c1,c2,c3 = st.columns(3)
c1.metric("Ingresos (periodo cargado)", f"${total_ingresos:,.2f}")
c2.metric("Gastos (periodo cargado)", f"${total_gastos:,.2f}")
c3.metric("Neto", f"${neto:,.2f}")

st.markdown("---")

# Tendencia (si hay varios meses)
st.subheader("Tendencia mensual por tipo")
piv = df.pivot_table(index="_mes", columns="tipo", values="monto", aggfunc="sum", fill_value=0).reset_index()
melt = piv.melt(id_vars="_mes", var_name="tipo", value_name="monto")
chart = alt.Chart(melt).mark_line(point=True).encode(
    x=alt.X("_mes:N", title="Mes"),
    y=alt.Y("monto:Q", title="Monto"),
    color="tipo:N",
    tooltip=["_mes","tipo","monto"]
).properties(height=320)
st.altair_chart(chart, use_container_width=True)

# Top categorías del mes más reciente
st.subheader("Top categorías (mes más reciente)")
current_month = df["_mes"].max()
df_month = df[df["_mes"]==current_month]
top = (df_month[df_month["monto"]<0]
       .groupby("categoria")["monto"].sum()
       .sort_values(ascending=True).reset_index())
bar = alt.Chart(top).mark_bar().encode(
    x=alt.X("monto:Q", title="Monto"),
    y=alt.Y("categoria:N", sort="-x"),
    tooltip=["categoria","monto"]
).properties(height=360)
st.altair_chart(bar, use_container_width=True)

# Recurrentes simple
st.subheader("Gastos recurrentes (heurístico)")
tmp = df.copy()
tmp["_desc_norm"] = tmp["descripcion"].str.lower().str.replace(r"\d+","",regex=True).str.replace(r"\s+"," ",regex=True).str.strip()
tmp["_ym"] = pd.to_datetime(tmp["fecha"]).dt.to_period("M").astype(str)
recur = (tmp[tmp["monto"]<0].groupby("_desc_norm")["_ym"].nunique().reset_index(name="meses"))
recur = recur[recur["meses"]>=2]
if not recur.empty:
    prom = tmp.groupby("_desc_norm")["monto"].mean().reset_index(name="monto_promedio")
    cat = tmp.groupby("_desc_norm")["categoria"].agg(lambda x: x.value_counts().index[0]).reset_index()
    recur = recur.merge(prom, on="_desc_norm").merge(cat, on="_desc_norm")
st.dataframe(recur.sort_values(["meses","monto_promedio"], ascending=[False, True]), use_container_width=True)

# Alertas >20% vs prom 3M previos
st.subheader("Alertas automáticas (>20% vs promedio 3M previos)")
mc = (df[df["monto"]<0].groupby(["_mes","categoria"])["monto"].sum().abs().reset_index())
if not mc.empty:
    latest = mc["_mes"].max()
    def roll(dfcat):
        dfcat = dfcat.sort_values("_mes")
        dfcat["prom_3m"] = dfcat["monto"].rolling(3, min_periods=3).mean().shift(1)
        return dfcat
    roll_df = mc.groupby("categoria").apply(roll).reset_index(drop=True)
    cur = roll_df[roll_df["_mes"]==latest]
    alerts = cur[(cur["prom_3m"].notna()) & (cur["monto"] > 1.2*cur["prom_3m"])].copy()
    if alerts.empty:
        st.success("Sin alertas en el mes más reciente.")
    else:
        alerts["exceso_%"] = (alerts["monto"]/alerts["prom_3m"] - 1)*100
        st.warning("Categorías por encima de +20% del promedio 3M.")
        st.dataframe(alerts.rename(columns={"_mes":"Mes","categoria":"Categoría","monto":"Gasto mes"})
                     [["Mes","Categoría","Gasto mes","prom_3m","exceso_%"]], use_container_width=True)
else:
    st.info("Aún no hay suficientes meses para alertas.", icon="ℹ️")

# Detalle + export
st.subheader(f"Detalle — {current_month}")
search = st.text_input("Buscar en descripción", "")
cats = st.multiselect("Categorías", sorted(df["categoria"].unique().tolist()))
detail = df_month.copy()
if search:
    detail = detail[detail["descripcion"].str.contains(search, case=False, na=False)]
if cats:
    detail = detail[detail["categoria"].isin(cats)]
st.dataframe(detail.sort_values("fecha", ascending=False), use_container_width=True)

# CSV y Excel
csv_detalle = detail.to_csv(index=False).encode("utf-8")
st.download_button("Descargar detalle (CSV)", data=csv_detalle, file_name=f"mi_nu_detalle_{current_month}.csv", mime="text/csv")

out = io.BytesIO()
with pd.ExcelWriter(out, engine="openpyxl") as w:
    df.to_excel(w, index=False, sheet_name="historico")
    detail.to_excel(w, index=False, sheet_name="mes_actual")
st.download_button("Descargar histórico (Excel)", data=out.getvalue(), file_name="mi_nu_historico.xlsx", mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")
