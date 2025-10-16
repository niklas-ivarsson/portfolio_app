import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt

# === Konfiguration ===
st.set_page_config(page_title="Portföljallokering", layout="wide")
st.title("💼 Portföljallokering")

# === Initiera data i sessionen ===
if "portfolio" not in st.session_state:
    st.session_state.portfolio = pd.DataFrame(columns=["Namn", "Avgift (%)", "Belåningsvärde (%)", "Andel (%)"])

# === Sidomeny ===
menu = st.sidebar.radio(
    "Navigera:",
    ["➕ Lägg till / redigera", "📊 Sammanställning"]
)

# === FLIK 1: Lägg till eller redigera ===
if menu == "➕ Lägg till / redigera":
    st.header("➕ Lägg till ny tillgång")

    with st.form("add_form"):
        col1, col2, col3, col4 = st.columns(4)

        with col1:
            name = st.text_input("ETF / Fond / Aktie-namn")

        with col2:
            fee = st.number_input("Avgift (%)", min_value=0.0, step=0.01)

        with col3:
            ltv = st.number_input("Belåningsvärde (%)", min_value=0.0, max_value=100.0, step=1.0)

        with col4:
            allocation = st.number_input("Andel i portföljen (%)", min_value=0.0, step=0.1)

        submitted = st.form_submit_button("💾 Lägg till / uppdatera")

        if submitted:
            if name.strip() == "":
                st.warning("⚠️ Ange ett namn först.")
            else:
                df = st.session_state.portfolio
                # Uppdatera om namnet redan finns
                if name in df["Namn"].values:
                    st.session_state.portfolio.loc[df["Namn"] == name, ["Avgift (%)", "Belåningsvärde (%)", "Andel (%)"]] = [fee, ltv, allocation]
                    st.success(f"🔁 {name} uppdaterad.")
                else:
                    new_row = pd.DataFrame([[name, fee, ltv, allocation]], columns=df.columns)
                    st.session_state.portfolio = pd.concat([df, new_row], ignore_index=True)
                    st.success(f"✅ {name} tillagd i portföljen.")

    # === Visa tabell och redigera ===
    st.subheader("📋 Aktuell portfölj")
    df = st.session_state.portfolio

    if not df.empty:
        edited_df = st.data_editor(df, use_container_width=True, num_rows="dynamic")
        st.session_state.portfolio = edited_df
    else:
        st.info("Ingen tillgång tillagd ännu.")

# === FLIK 2: Sammanställning ===
elif menu == "📊 Sammanställning":
    st.header("📊 Portföljsammanställning")

    df = st.session_state.portfolio

    if df.empty:
        st.info("Ingen data att visa ännu. Gå till '➕ Lägg till / redigera' för att börja.")
    else:
        total_allocation = df["Andel (%)"].sum()
        st.write(f"**Total fördelad andel:** {total_allocation:.1f} %")

        col1, col2 = st.columns([1, 2])

        # --- Tabell ---
        with col1:
            st.subheader("📋 Data")
            st.dataframe(df.style.format({
                "Avgift (%)": "{:.2f}",
                "Belåningsvärde (%)": "{:.0f}",
                "Andel (%)": "{:.1f}"
            }), use_container_width=True)

        # --- Cirkeldiagram ---
        with col2:
            st.subheader("🥧 Fördelning (andel i portföljen)")
            fig1, ax1 = plt.subplots()
            ax1.pie(df["Andel (%)"], labels=df["Namn"], autopct="%1.1f%%", startangle=90)
            ax1.axis("equal")  # Gör den rund
            st.pyplot(fig1)

        st.divider()

        # --- Stapeldiagram ---
        st.subheader("📈 Avgift och belåningsvärde")
        fig2, ax2 = plt.subplots()
        width = 0.35
        x = range(len(df))
        ax2.bar([i - width/2 for i in x], df["Avgift (%)"], width, label="Avgift (%)")
        ax2.bar([i + width/2 for i in x], df["Belåningsvärde (%)"], width, label="Belåningsvärde (%)")
        ax2.set_xticks(x)
        ax2.set_xticklabels(df["Namn"], rotation=45, ha="right")
        ax2.set_ylabel("Procent (%)")
        ax2.legend()
        st.pyplot(fig2)
