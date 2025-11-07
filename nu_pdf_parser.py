
import pdfplumber, re
import pandas as pd
from datetime import datetime

MONTHS = {
    "ENE":1,"FEB":2,"MAR":3,"ABR":4,"MAY":5,"JUN":6,
    "JUL":7,"AGO":8,"SEP":9,"OCT":10,"NOV":11,"DIC":12
}

def _guess_year(text:str)->int:
    m = re.search(r"(\d{4})", text)
    return int(m.group(1)) if m else datetime.now().year

def read_nu_pdf(path:str, exclude_payments:bool=True)->pd.DataFrame:
    rows = []
    with pdfplumber.open(path) as pdf:
        text = "\n".join((p.extract_text() or "") for p in pdf.pages)
    year = _guess_year(text)
    lines = text.splitlines()
    in_block = False
    for ln in lines:
        if "TRANSACCIONES DE" in ln and "MONTOS EN PESOS" in ln:
            in_block = True
            continue
        if in_block and ("Saldo final del periodo" in ln or "SALDO A MESES" in ln):
            in_block = False
        if not in_block:
            continue

        m = re.search(r"\s*(\d{2})\s+(ENE|FEB|MAR|ABR|MAY|JUN|JUL|AGO|SEP|OCT|NOV|DIC)\s+(.+?)\s+(-?\s*\$[\d.,]+)$", ln)
        if not m:
            continue
        dd, mon, desc, amt = m.groups()
        # monto
        amt = amt.replace(" ", "").replace("$","").replace(",","")
        try:
            val = float(amt)
        except:
            val = float(amt.replace("-",""))
        desc_l = desc.lower()
        tipo = "gasto"
        if "pago a tu tarjeta" in desc_l:
            tipo = "pago_tarjeta"
        elif "retiro de efectivo" in desc_l:
            tipo = "retiro_efectivo"
        elif "a meses" in desc_l or "msi" in desc_l:
            tipo = "msi"
        monto = -abs(val) if tipo in ("gasto","retiro_efectivo","msi") else abs(val)
        fecha = datetime(year, MONTHS[mon], int(dd))
        rows.append({"fecha": fecha, "descripcion": desc.strip(), "monto": monto, "tipo": tipo, "fuente": "Nu"})
    df = pd.DataFrame(rows)
    if exclude_payments and not df.empty:
        df = df[df["tipo"] != "pago_tarjeta"]
    return df.sort_values("fecha") if not df.empty else pd.DataFrame(columns=["fecha","descripcion","monto","tipo","fuente"])
