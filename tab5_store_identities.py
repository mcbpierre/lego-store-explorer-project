import folium
import matplotlib.pyplot as plt
import streamlit as st
import streamlit.components.v1 as components


def get_store_identity(store_name):
    """Returns the identity label for a store name."""
    cleaned_name = str(store_name).strip().lower()

    if "mall" in cleaned_name:
        return "Mall"
    if "center" in cleaned_name or "centre" in cleaned_name:
        return "Center"
    if "tc" in cleaned_name or "towne" in cleaned_name:
        return "Town Center"
    return "Other"


#[FUNCRETURN2]
def classify_store_identities(dataframe):
    """Adds identity categories based on store names and return data and counts."""
    identity_df = dataframe.copy()

    #[LAMBDA]
    identity_df["Identity"] = identity_df["Store Name"].apply(lambda name: get_store_identity(name))

    counts = identity_df["Identity"].value_counts().reset_index()
    counts.columns = ["Identity", "Store Count"]
    return identity_df, counts


def create_identity_map(dataframe):
    """Creates a Folium map with markers styled by store identity."""
    if dataframe.empty:
        return None

    color_map = {
        "Mall": "blue",
        "Center": "green",
        "Town Center": "green",
        "Other": "orange",
    }

    icon_map = {
        "Mall": "shopping-cart",
        "Center": "tag",
        "Town Center": "tag",
        "Other": "question-sign",
    }

    center_lat = dataframe["Latitude"].mean()
    center_lon = dataframe["Longitude"].mean()
    fmap = folium.Map(location=[center_lat, center_lon], zoom_start=4, tiles="OpenStreetMap")

    for _, row in dataframe.iterrows():
        identity_name = row["Identity"]
        marker_color = color_map.get(identity_name, "gray")
        marker_icon = icon_map.get(identity_name, "question-sign")
        folium.Marker(
            location=[row["Latitude"], row["Longitude"]],
            tooltip=f"{row['Store Name']} ({identity_name})",
            popup=f"Click me<br>{row['Store Name']}<br>{row['City']}, {row['State']}<br>{row['Country']}<br>{identity_name}",
            icon=folium.Icon(color=marker_color, icon=marker_icon, prefix="glyphicon"),
        ).add_to(fmap)

    return fmap


def store_identities_section(dataframe):
    """Renders the store identity analysis section."""
    st.header("Store Identities")
    st.markdown("""The Branding Story\n
                Does a name define a store or the location?\nI classified stores into 'Malls', 'Centers',and 'Others' based on keywords taken from the names of the stores in the data set. This allows us to see if LEGO prefers traditional Malls or other styles that incorporates an outdoor lifestyle to bring in customers.""")
    st.write(
        "This section checks whether LEGO store names suggest different identities such as mall, center, or town center."
    )
    st.write(
        "The maps help the reader see where each identity appears, while the pie chart summarizes how common each naming style is across the filtered set of stores."
    )

    identity_df, identity_counts = classify_store_identities(dataframe)
    identity_options = sorted(identity_df["Identity"].unique().tolist())

    # [ST1]
    selected_identities = st.multiselect(
        "Select Identities to Compare",
        identity_options,
        default=identity_options,
    )

    # [FILTER2]
    filtered_identity_df = identity_df[
        (identity_df["Identity"].isin(selected_identities))
        & (identity_df["Country"].isin(["USA", "Canada"]))
    ].copy()

    filtered_counts = filtered_identity_df["Identity"].value_counts().reset_index()
    filtered_counts.columns = ["Identity", "Store Count"]

    st.subheader("Identity table")
    st.dataframe(
        filtered_identity_df[["Store Name", "City", "State", "Country", "Identity"]],
        use_container_width=True,
        hide_index=True,
    )
    st.caption("This table shows the exact stores behind each identity category so the reader can connect the map markers to real locations.")

    st.subheader("Store identity maps")
    st.write("Marker & Color Representation")
    st.write("| Mall = Blue |", "| Center & Town Center = Green |", "| Other = Orange |")
    st.write("| Mall = Shopping Cart |", "| Center & Town Center = Tag |", "| Other = Question Sign |")
    
    usa_identity_df = filtered_identity_df[filtered_identity_df["Country"] == "USA"].copy()
    canada_identity_df = filtered_identity_df[filtered_identity_df["Country"] == "Canada"].copy()

    usa_col, canada_col = st.columns(2)

    with usa_col:
        st.markdown("### USA identity map")
        usa_identity_map = create_identity_map(usa_identity_df)
        if usa_identity_map is not None:
            components.html(usa_identity_map._repr_html_(), height=930)
        else:
            st.warning("No USA stores match the selected identity filters.")

    with canada_col:
        st.markdown("## Canada identity map")
        canada_identity_map = create_identity_map(canada_identity_df)
        if canada_identity_map is not None:
            components.html(canada_identity_map._repr_html_(), height=930)
        else:
            st.warning("No Canada stores match the selected identity filters.")

    st.subheader("Code used for the identity map")
    st.code("""#[LAMBDA]
identity_df["Identity"] = identity_df["Store Name"].apply(lambda name: get_store_identity(name))

# [FILTER2]
filtered_identity_df = identity_df[
    (identity_df["Identity"].isin(selected_identities))
    & (identity_df["Country"].isin(["USA", "Canada"]))
].copy()

usa_identity_map = create_identity_map(usa_identity_df)
canada_identity_map = create_identity_map(canada_identity_df)""", language="python")

    st.subheader("Final Question")
    identity_question = st.radio(
        "Based on the map, which identity store of LEGO is the most predominant?",
        ("Mall", "Center", "Other")
    )

    if identity_question == "Mall":
        st.write("You selected Mall as an answer")
    if identity_question == "Center":
        st.write("You selected Center as an answer")
    if identity_question == "Other":
        st.write("You selected Other as an answer")

    # [CHART2]
    fig, ax = plt.subplots(figsize=(7, 7))
    ax.pie(
        filtered_counts["Store Count"],
        labels=filtered_counts["Identity"],
        autopct="%1.1f%%",
        startangle=90,
    )
    ax.set_title("Market Share of Store Identities")
    st.subheader("Pie chart of identity distribution")
    if st.checkbox("Click Me!!!"):

        st.write("Keep in mind when looking at the pie chart, both Town Center and Center are one in the same so they are counted as one category despite the illustration shown below. The category other is an aggregation of stores with no distinct names or <identities> to make them unique. " \
    "Then there are some with a different <identity>, such as 'Plaza' for example.")
    
    st.pyplot(fig)
    with st.expander("Show Python Logic for Identity Classification"):
        st.write(
            "This pie chart shows which naming style is most common. The larger the slice, the more often that store identity appears in the current filtered view." \
            " I used a Lambda function to categorize stores based on strings in their names." \
            "If Malls take the largest slice, it tells us LEGO still relies heavily on traditional, high traffic indoor retail spaces to their targeted audience which includes families. However, a significant slice for Centers suggests a move towards modern 'lifestyle' outdoor walkables that blend well with shopping, dining, and entertainment. And stores categorized as 'other' are seen to be unique flagship locations or standalone buildings that don't fit the current standard and may end up closing in the foreseeable future possibly."
        )

        st.subheader("Code used for the pie chart")
        st.code("""#[LAMBDA] classification
    identity_df["Identity"] = identity_df["Store Name"].apply(lambda name: get_store_identity(name))
                #[CHART2] Pie Chart Logic
    fig, ax = plt.subplots(figsize=(7, 7))
    ax.pie(
        filtered_counts["Store Count"],
        labels=filtered_counts["Identity"],
        autopct="%1.1f%%",
        startangle=90,
    )
    ax.set_title("Distribution of LEGO store identities")""", language="python")
