import matplotlib.pyplot as plt
import pandas as pd
import streamlit as st


def get_zip_zone(zip_code, country_name):
    """Creates a regional code from the zip/postal value."""
    zip_text = str(zip_code).strip().upper().replace(" ", "")
    if country_name == "USA":
        return zip_text[:2]
    return zip_text[:3]


#[FUNCRETURN2]
def prepare_zip_cluster_data(dataframe, country_name):
    """Returns detailed data and a pivot table for zip/postal clusters."""
    subset = dataframe[dataframe["Country"] == country_name].copy()
    if subset.empty:
        return pd.DataFrame(), pd.DataFrame()

    # [LISTCOMP]
    subset["Region Zone"] = [get_zip_zone(zip_code, country_name) for zip_code in subset["Zip"]]

    # [PIVOTTABLE]
    pivot = pd.pivot_table(
        subset,
        index="Region Zone",
        values="Store Name",
        aggfunc="count",
    ).reset_index()
    pivot.columns = ["Region Zone", "Store Count"]

    # [SORT]
    pivot = pivot.sort_values(by="Store Count", ascending=False)
    return subset, pivot


def zip_clusters_section(dataframe):
    """Renders the zip/postal cluster section."""
    st.header("Zip Code Clusters")
    st.write(
        "This section looks beyond states and provinces to see which regional zip or postal zones contain the most stores."
    )
    st.write(
        "The pivot table organizes stores into broader regional zones based on the first part of each zip or postal code. The bar chart then shows which zones have the highest concentration of LEGO stores."
    )

    st.info("""The Story on Clusters: 
            Retailers under LEGO often cluster stores  in high traffic economic zones. Especailly, where enthusiasts would come to find new experiences and are willing to pay the extra dollar.
            By looking at the first 2 characters of a Zip or Postal code for the U.S. and first character for the Canadian Postal code, we can identify these LEGO hub areas that , we with no respect, cross city lines. Use the filters below to see which regions dominate the market within both the U.S. and Canada""")
    # [ST1]
    country_choice = st.selectbox("Choose a country to study zip/postal clusters", ["USA", "Canada"])
    bar_color = st.color_picker("Choose a color for the bar chart", "#1f77b4")
    subset, pivot = prepare_zip_cluster_data(dataframe, country_choice)

    if subset.empty:
        st.warning("No data available for this selection.")
        return

    st.subheader("Pivot table of regional zones")
    st.dataframe(pivot.head(10), use_container_width=True, hide_index=True)
    st.write("This pivot table ranks the top regional zones so the reader can quickly identify the densest store clusters.")

    st.subheader("Code used for the pivot table")
    st.code("""# [LISTCOMP]
subset["Region Zone"] = [get_zip_zone(zip_code, country_name) for zip_code in subset["Zip"]]

# [PIVOTTABLE]
pivot = pd.pivot_table(
    subset,
    index="Region Zone",
    values="Store Name",
    aggfunc="count",
).reset_index()

# [SORT]
pivot = pivot.sort_values(by="Store Count", ascending=False)""", language="python")

    # [CHART1]
    fig, ax = plt.subplots(figsize=(10, 5))
    top_ten = pivot.head(10)
    ax.bar(top_ten["Region Zone"], top_ten["Store Count"], color=bar_color)
    ax.set_title(f"Top 10 {country_choice} regional zip/postal clusters")
    ax.set_xlabel("Regional Zone")
    ax.set_ylabel("Number of Stores")
    st.subheader("Bar chart of cluster strength")
    st.pyplot(fig)
    st.write(
        "This bar chart tells the story of regional concentration. Taller bars represent zones where LEGO stores cluster more heavily, which helps show whether a few regions dominate the retail footprint."
    )
    with st.expander("Show Python Logic for Clusters & Bar Chart"):
        st.subheader("Code used for the bar chart")
        st.code("""# [CHART1]
    fig, ax = plt.subplots(figsize=(10, 5))
    top_ten = pivot.head(10)
    ax.bar(top_ten["Region Zone"], top_ten["Store Count"], color=bar_color)
    ax.set_title(f"Top 10 {country_choice} regional zip/postal clusters")
    ax.set_xlabel("Regional Zone")
    ax.set_ylabel("Number of Stores")""", language="python")
