import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import os

st.set_page_config(page_title="Sugan Store", page_icon="👑", layout="wide")

st.markdown("""
<style>
div[data-testid="metric"] { background-color: white; padding: 15px; border-radius: 12px; box-shadow: 0 2px 8px rgba(0,0,0,0.08); border-left: 5px solid #FF1493; }
.stButton>button { background-color: #FF1493; color: white; border-radius: 20px; width: 100%; }
</style>
""", unsafe_allow_html=True)

def load_data():
    df = pd.read_csv("sales.csv")
    # Pazhaya file la Year illana, thana 2026 nu add pannidum
    if "Year" not in df.columns:
        df["Year"] = 2026
        # Month la year irundha (Eg: Jan 2027) adha pirichidum
        for i, m in enumerate(df["Month"]):
            parts = str(m).split()
            if len(parts) == 2 and parts[1].isdigit():
                df.loc[i, "Month"] = parts[0]
                df.loc[i, "Year"] = int(parts[1])
        df[["Month","Year","Sales","Expenses"]].to_csv("sales.csv", index=False)
    for col in ["Sales", "Expenses", "Year"]:
        df[col] = pd.to_numeric(df[col], errors="coerce").fillna(0)
    df["Month"] = df["Month"].astype(str).str.strip()
    df["Profit"] = df["Sales"] - df["Expenses"]
    df["Profit %"] = (df["Profit"] / df["Sales"] * 100).round(1)
    df["MonthYear"] = df["Month"] + " " + df["Year"].astype(int).astype(str)
    return df

def save_data(df):
    df[["Month","Year","Sales","Expenses"]].to_csv("sales.csv", index=False)

df = load_data()

# --- SIDEBAR ---
st.sidebar.image("https://cdn-icons-png.flaticon.com/512/3081/3081559.png", width=70)
st.sidebar.title("👑 Sugan Store")
st.sidebar.write("---")
target = st.sidebar.number_input("🎯 Monthly Target (Rs.)", min_value=10000, value=100000, step=10000)
# YEAR FILTER - Idhu thaan pudhusu
all_years = sorted(df["Year"].unique().tolist())
selected_year = st.sidebar.selectbox("📅 Year Filter", ["All Years"] + [int(y) for y in all_years])
menu = st.sidebar.radio("Go To", ["📊 Dashboard", "➕ Add New Sale", "✏️ Edit / Delete", "📋 Full Data"])
st.sidebar.write("---")
st.sidebar.success(f"Total Months: {len(df)}")

# Year filter apply
if selected_year != "All Years":
    df_filtered = df[df["Year"] == selected_year].copy()
else:
    df_filtered = df.copy()

best_row = df_filtered.loc[df_filtered["Sales"].idxmax()] if len(df_filtered) > 0 else df.iloc[0]
worst_row = df_filtered.loc[df_filtered["Sales"].idxmin()] if len(df_filtered) > 0 else df.iloc[0]

if menu == "📊 Dashboard":
    st.write(f"Hello **Sugan** 👋, Your business is growing!")
    if selected_year != "All Years":
        st.info(f"Showing data for Year: **{selected_year}**")
    total_sales = df_filtered["Sales"].sum()
    total_profit = df_filtered["Profit"].sum()
    if len(df_filtered) >= 2:
        growth = ((df_filtered["Sales"].iloc[-1] - df_filtered["Sales"].iloc[-2]) / df_filtered["Sales"].iloc[-2] * 100)
    else:
        growth = 0
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("💰 Total Sales", f"Rs.{total_sales:,}", f"{growth:.1f}% vs last month")
    c2.metric("📈 Net Profit", f"Rs.{total_profit:,}")
    c3.metric(f"🎯 Target ({target/1000:.0f}K)", "Achieved! 🎉" if len(df_filtered)>0 and df_filtered["Sales"].iloc[-1] >= target else f"{(df_filtered['Sales'].iloc[-1]/target*100 if len(df_filtered)>0 else 0):.0f}%")
    c4.metric("🏆 Best Month", f"{best_row['Month']} {int(best_row['Year'])}")

    col_b, col_w = st.columns(2)
    col_b.success(f"🏆 **Best:** {best_row['Month']} {int(best_row['Year'])} - Rs.{best_row['Sales']:,}")
    col_w.error(f"📉 **Lowest:** {worst_row['Month']} {int(worst_row['Year'])} - Rs.{worst_row['Sales']:,}")

    st.write("**Monthly Target Progress (Last Month)**")
    last_sales = df_filtered["Sales"].iloc[-1] if len(df_filtered)>0 else 0
    st.progress(min(int(last_sales/target*100), 100))
    st.caption(f"Last Month Sales: Rs.{last_sales:,} / Target Rs.{target:,}")
    st.write("---")
    col1, col2 = st.columns(2)
    with col1:
        st.subheader("Sales vs Expenses")
        fig, ax = plt.subplots()
        ax.bar(df_filtered["MonthYear"], df_filtered["Sales"], label="Sales", color="#FF1493")
        ax.bar(df_filtered["MonthYear"], df_filtered["Expenses"], label="Expenses", color="#E0E0E0")
        ax.legend()
        plt.xticks(rotation=45)
        ax.grid(axis="y", linestyle=":", alpha=0.5)
        st.pyplot(fig)
    with col2:
        st.subheader("Profit Trend 💹")
        fig2, ax2 = plt.subplots()
        ax2.plot(df_filtered["MonthYear"], df_filtered["Profit"], marker="o", color="green", linewidth=3)
        ax2.fill_between(df_filtered["MonthYear"], df_filtered["Profit"], alpha=0.15, color="green")
        plt.xticks(rotation=45)
        ax2.grid(axis="y", linestyle=":", alpha=0.5)
        st.pyplot(fig2)
    st.write("---")
    st.subheader("📅 Year-wise Total Sales")
    year_summary = df.groupby("Year")["Sales"].sum()
    st.bar_chart(year_summary)

elif menu == "➕ Add New Sale":
    st.title("➕ Add New Sale Entry")
    with st.form("add_form"):
        new_month = st.selectbox("Month", ["Jan","Feb","Mar","Apr","May","Jun","Jul","Aug","Sep","Oct","Nov","Dec"])
        new_year = st.number_input("Year", min_value=2020, max_value=2035, value=2026)
        new_sales = st.number_input("Sales Amount", min_value=0)
        new_exp = st.number_input("Expenses Amount", min_value=0)
        submit = st.form_submit_button("Save Sale ✅")
        if submit:
            with open("sales.csv", "r") as f:
                content = f.read()
            with open("sales.csv", "a") as f:
                if content and not content.endswith("\n"):
                    f.write("\n")
                f.write(f"{new_month},{int(new_year)},{int(new_sales)},{int(new_exp)}\n")
            st.success(f"{new_month} {new_year} Saved!")
            st.balloons()

elif menu == "✏️ Edit / Delete":
    st.title("✏️ Edit / Delete Entry")
    df["Display"] = df["Month"] + " " + df["Year"].astype(int).astype(str)
    month_to_edit = st.selectbox("Edha Month-a maatha pora?", df["Display"].tolist())
    sel_month, sel_year = month_to_edit.split()
    sel_year = int(sel_year)
    row = df[(df["Month"] == sel_month) & (df["Year"] == sel_year)].iloc[0]
    new_sales_e = st.number_input("New Sales", value=int(row["Sales"]), min_value=0)
    new_exp_e = st.number_input("New Expenses", value=int(row["Expenses"]), min_value=0)
    c1, c2 = st.columns(2)
    if c1.button("Update ✅"):
        df.loc[(df["Month"] == sel_month) & (df["Year"] == sel_year), ["Sales","Expenses"]] = [new_sales_e, new_exp_e]
        save_data(df)
        st.success(f"{month_to_edit} Updated!")
        st.rerun()
    if c2.button("Delete 🗑️"):
        df = df[~((df["Month"] == sel_month) & (df["Year"] == sel_year))]
        save_data(df)
        st.success(f"{month_to_edit} Deleted!")
        st.rerun()

else:
    st.title("📋 Full Data")
    search = st.text_input("🔍 Search Month (Eg: Jan)", "")
    min_sales = st.slider("Minimum Sales Filter", 0, int(df["Sales"].max()), 0)
    filtered_df = df.copy()
    if selected_year != "All Years":
        filtered_df = filtered_df[filtered_df["Year"] == selected_year]
    if search:
        filtered_df = filtered_df[filtered_df["Month"].str.contains(search, case=False)]
    filtered_df = filtered_df[filtered_df["Sales"] >= min_sales]
    st.write(f"Showing {len(filtered_df)} rows")
    def highlight_row(row):
        if row["Month"] == best_row["Month"] and row["Year"] == best_row["Year"]:
            return ["background-color: #d4edda"] * len(row)
        if row["Month"] == worst_row["Month"] and row["Year"] == worst_row["Year"]:
            return ["background-color: #f8d7da"] * len(row)
        return [""] * len(row)
    st.dataframe(filtered_df[["Month","Year","Sales","Expenses","Profit","Profit %"]].style.apply(highlight_row, axis=1), use_container_width=True)