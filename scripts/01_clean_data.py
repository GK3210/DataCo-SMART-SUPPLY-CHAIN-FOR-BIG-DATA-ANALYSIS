"""Cleaning pipeline: DataCo Smart Supply Chain + tokenized access logs."""
import re
from pathlib import Path
import pandas as pd, numpy as np
from urllib.parse import unquote

ROOT = Path(__file__).resolve().parents[1]
SRC = str(ROOT / "data" / "raw") + "/"        # put the 3 raw CSVs here
OUT = str(ROOT / "data" / "cleaned") + "/"
log = []

# ---------- Spanish -> English country names ----------
ES2EN = {'Afganistán':'Afghanistan','Alemania':'Germany','Arabia Saudí':'Saudi Arabia','Argelia':'Algeria','Bangladés':'Bangladesh','Baréin':'Bahrain','Belice':'Belize','Benín':'Benin','Bielorrusia':'Belarus','Bosnia y Herzegovina':'Bosnia and Herzegovina','Botsuana':'Botswana','Brasil':'Brazil','Bután':'Bhutan','Bélgica':'Belgium','Camboya':'Cambodia','Camerún':'Cameroon','Chipre':'Cyprus','Corea del Sur':'South Korea','Costa de Marfil':'Ivory Coast','Croacia':'Croatia','Dinamarca':'Denmark','Egipto':'Egypt','Emiratos Árabes Unidos':'United Arab Emirates','Eslovaquia':'Slovakia','Eslovenia':'Slovenia','España':'Spain','Estados Unidos':'United States','Etiopía':'Ethiopia','Filipinas':'Philippines','Finlandia':'Finland','Francia':'France','Gabón':'Gabon','Grecia':'Greece','Guadalupe':'Guadeloupe','Guayana Francesa':'French Guiana','Guinea Ecuatorial':'Equatorial Guinea','Haití':'Haiti','Hungría':'Hungary','Irak':'Iraq','Irlanda':'Ireland','Irán':'Iran','Italia':'Italy','Japón':'Japan','Jordania':'Jordan','Kazajistán':'Kazakhstan','Kenia':'Kenya','Kirguistán':'Kyrgyzstan','Lesoto':'Lesotho','Libia':'Libya','Lituania':'Lithuania','Luxemburgo':'Luxembourg','Líbano':'Lebanon','Macedonia':'North Macedonia','Malasia':'Malaysia','Marruecos':'Morocco','Martinica':'Martinique','Moldavia':'Moldova','Myanmar (Birmania)':'Myanmar','México':'Mexico','Noruega':'Norway','Nueva Zelanda':'New Zealand','Níger':'Niger','Omán':'Oman','Pakistán':'Pakistan','Panamá':'Panama','Papúa Nueva Guinea':'Papua New Guinea','Países Bajos':'Netherlands','Perú':'Peru','Polonia':'Poland','Reino Unido':'United Kingdom','República Centroafricana':'Central African Republic','República Checa':'Czech Republic','República Democrática del Congo':'DR Congo','República Dominicana':'Dominican Republic','República de Gambia':'Gambia','República del Congo':'Republic of Congo','Ruanda':'Rwanda','Rumania':'Romania','Rusia':'Russia','Singapur':'Singapore','Siria':'Syria','Suazilandia':'Eswatini','SudAfrica':'South Africa','Sudán':'Sudan','Sudán del Sur':'South Sudan','Suecia':'Sweden','Suiza':'Switzerland','Surinam':'Suriname','Sáhara Occidental':'Western Sahara','Tailandia':'Thailand','Taiwán':'Taiwan','Tayikistán':'Tajikistan','Trinidad y Tobago':'Trinidad and Tobago','Turkmenistán':'Turkmenistan','Turquía':'Turkey','Túnez':'Tunisia','Ucrania':'Ukraine','Uzbekistán':'Uzbekistan','Yibuti':'Djibouti','Zimbabue':'Zimbabwe'}

# =====================================================
# 1. DataCo supply chain
# =====================================================
d = pd.read_csv(SRC + "DataCoSupplyChainDataset.csv", encoding="latin-1")
n0, c0 = d.shape
log.append(f"Raw shape: {n0} rows x {c0} cols")

# trim whitespace in all text columns
for c in d.select_dtypes(include=["object", "string"]).columns:
    d[c] = d[c].str.strip()

# fix swapped City/State/Zip rows (state held zipcode, city held state, street held city)
bad = d["Customer State"].str.fullmatch(r"\d{5}", na=False)
log.append(f"Fixed {bad.sum()} rows where City/State/Zip/Street columns were shifted")
d.loc[bad, "Customer Zipcode"] = d.loc[bad, "Customer State"].astype(float)
d.loc[bad, "Customer State"] = d.loc[bad, "Customer City"]
d.loc[bad, "Customer City"] = d.loc[bad, "Customer Street"]

# country standardisation
d["Customer Country"] = d["Customer Country"].replace({"EE. UU.": "United States"})
d["Order Country"] = d["Order Country"].replace(ES2EN)

# customer name
d["Customer Lname"] = d["Customer Lname"].fillna("")
d["customer_name"] = (d["Customer Fname"].str.strip() + " " + d["Customer Lname"]).str.strip()

# dates
d["order_date"] = pd.to_datetime(d["order date (DateOrders)"], format="%m/%d/%Y %H:%M")
d["shipping_date"] = pd.to_datetime(d["shipping date (DateOrders)"], format="%m/%d/%Y %H:%M")

# coordinates: restore sign-flipped longitudes, null the unrecoverable
flip = (d["Longitude"] > 0) & d["Latitude"].between(17, 72)
d.loc[flip, "Longitude"] *= -1
badgeo = ~(d["Latitude"].between(17, 72) & d["Longitude"].between(-170, -60))
log.append(f"Longitude sign fixed on {flip.sum()} rows; {badgeo.sum()} unrecoverable lat/long set to blank")
d.loc[badgeo, ["Latitude", "Longitude"]] = np.nan

# drop useless / duplicate / PII columns
drop = {
 "Product Description": "100% empty", "Product Status": "constant 0", "Order Zipcode": "86% empty",
 "Customer Email": "masked (XXXXXXXXX)", "Customer Password": "masked (XXXXXXXXX)",
 "Customer Street": "PII, not needed for analysis", "Customer Fname": "merged into customer_name",
 "Customer Lname": "merged into customer_name", "Product Image": "URL, no analytic value",
 "Benefit per order": "identical to Order Profit Per Order", "Sales per customer": "identical to Order Item Total",
 "Order Item Cardprod Id": "identical to Product Card Id", "Product Category Id": "identical to Category Id",
 "Order Customer Id": "identical to Customer Id", "Order Item Product Price": "identical to Product Price",
 "order date (DateOrders)": "replaced by order_date", "shipping date (DateOrders)": "replaced by shipping_date"}
for k, v in drop.items():
    log.append(f"Dropped '{k}': {v}")
d = d.drop(columns=list(drop))

# derived fields
d["order_year"] = d["order_date"].dt.year
d["order_month"] = d["order_date"].dt.month
d["order_month_name"] = d["order_date"].dt.strftime("%b")
d["order_year_month"] = d["order_date"].dt.strftime("%Y-%m")
d["order_weekday"] = d["order_date"].dt.day_name()
d["order_hour"] = d["order_date"].dt.hour
d["shipping_delay_days"] = d["Days for shipping (real)"] - d["Days for shipment (scheduled)"]
d["is_late"] = (d["Delivery Status"] == "Late delivery").astype(int)
d["is_loss_making"] = (d["Order Profit Per Order"] < 0).astype(int)
d["profit_margin_pct"] = (d["Order Profit Per Order"] / d["Sales"].replace(0, np.nan) * 100).round(2)
d["discount_amount_pct"] = (d["Order Item Discount"] / d["Sales"].replace(0, np.nan) * 100).round(2)
d["is_fraud_or_cancelled"] = d["Order Status"].isin(["SUSPECTED_FRAUD", "CANCELED"]).astype(int)

# snake_case column names
def snake(c):
    c = re.sub(r"[^0-9a-zA-Z]+", "_", c).strip("_").lower()
    return c
d.columns = [snake(c) for c in d.columns]
d = d.rename(columns={"order_profit_per_order": "profit_per_order", "sales": "sales_amount",
                      "days_for_shipping_real": "days_shipping_real",
                      "days_for_shipment_scheduled": "days_shipping_scheduled"})
d["customer_zipcode"] = d["customer_zipcode"].astype("Int64")
d["category_name"] = d["category_name"].str.strip()

d.to_csv(OUT + "DataCo_cleaned.csv.gz", index=False)
log.append(f"Cleaned shape: {d.shape[0]} rows x {d.shape[1]} cols  -> DataCo_cleaned.csv.gz")

# =====================================================
# 2. Access logs
# =====================================================
t = pd.read_csv(SRC + "tokenized_access_logs.csv")
tn = len(t)
for c in ["Product", "Category", "Department", "Month", "ip", "url"]:
    t[c] = t[c].str.strip()
t["Department"] = t["Department"].str.title()
t["Category"] = t["Category"].str.title()
t["Date"] = pd.to_datetime(t["Date"], format="%m/%d/%Y %H:%M")
t = t.drop_duplicates()
log.append(f"Access logs: removed {tn-len(t)} exact duplicate rows ({tn} -> {len(t)})")
t["url"] = t["url"].apply(unquote)
t["visit_date"] = t["Date"].dt.date
t["weekday"] = t["Date"].dt.day_name()
t["year_month"] = t["Date"].dt.strftime("%Y-%m")
t["Hour"] = t["Date"].dt.hour
t["Month"] = t["Date"].dt.strftime("%b")
t.columns = ["product_name", "category_name", "visit_datetime", "month", "hour", "department_name", "ip_address", "url", "visit_date", "weekday", "year_month"]
t.to_csv(OUT + "access_logs_cleaned.csv.gz", index=False)

# data dictionary
dd = pd.read_csv(SRC + "DescriptionDataCoSupplyChain.csv", encoding="latin-1")
dd["DESCRIPTION"] = dd["DESCRIPTION"].str.lstrip(": ").str.strip()
dd["FIELDS"] = dd["FIELDS"].str.strip()
dd.to_csv(OUT + "data_dictionary.csv", index=False)

open(OUT + "cleaning_log.txt", "w").write("\n".join(log))
print("\n".join(log))
