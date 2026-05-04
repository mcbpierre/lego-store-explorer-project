import folium
import pandas as pd
import streamlit as st
import streamlit.components.v1 as components


#[FUNC2P]
def get_edge_and_center(dataframe, country_name, label_prefix="Store"):
    """Returns edge stores and the center point for a country subset."""
    country_df = dataframe[dataframe["Country"] == country_name].copy()
    if country_df.empty:
        return None, None, None, None, None

    north_row = country_df.loc[country_df["Latitude"].idxmax()]
    south_row = country_df.loc[country_df["Latitude"].idxmin()]
    west_row = country_df.loc[country_df["Longitude"].idxmin()]
    east_row = country_df.loc[country_df["Longitude"].idxmax()]

    center_lat = country_df["Latitude"].mean()
    center_lon = country_df["Longitude"].mean()
    center_data = {
        "name": f"{label_prefix} Center",
        "Latitude": center_lat,
        "Longitude": center_lon,
    }
    return north_row, south_row, west_row, east_row, center_data


#[FUNCRETURN2]
def get_country_view(country_name):
    """Returns map center and zoom level for the selected country."""
    if country_name == "USA":
        return (39.8283, -98.5795), 4
    return (56.1304, -106.3468), 4


def create_country_map(dataframe, country_name):
    """Creates a Folium map with store markers and highlighted edge markers."""
    country_df = dataframe[dataframe["Country"] == country_name].copy()
    if country_df.empty:
        return None

    north_row, south_row, west_row, east_row, center_data = get_edge_and_center(
        dataframe, country_name, country_name
    )
    center_coords, zoom_level = get_country_view(country_name)

    fmap = folium.Map(location=center_coords, zoom_start=zoom_level, tiles="OpenStreetMap")

    for _, row in country_df.iterrows():
        folium.CircleMarker(
            location=[row["Latitude"], row["Longitude"]],
            radius=5,
            color="crimson",
            fill=True,
            fill_color="crimson",
            fill_opacity=0.75,
            tooltip=row["Store Name"],
            popup=f"Click me<br>{row['Store Name']}<br>{row['City']}, {row['State']}<br>{row['Full Address']}",
        ).add_to(fmap)

    edge_rows = [
        (north_row, "blue", "Northernmost"),
        (south_row, "green", "Southernmost"),
        (west_row, "purple", "Westernmost"),
        (east_row, "orange", "Easternmost"),
    ]

    for edge_row, color_name, label in edge_rows:
        folium.Marker(
            location=[edge_row["Latitude"], edge_row["Longitude"]],
            tooltip=f"{label}: {edge_row['Store Name']}",
            popup=f"Click me<br>{label}: {edge_row['Store Name']}<br>{edge_row['City']}, {edge_row['State']}",
            icon=folium.Icon(color=color_name, icon="info-sign"),
        ).add_to(fmap)

    folium.Marker(
        location=[center_data["Latitude"], center_data["Longitude"]],
        tooltip=f"{country_name} center",
        popup="Click me<br>Center of distribution network",
        icon=folium.Icon(color="red", icon="star"),
    ).add_to(fmap)

    return fmap


def build_edge_table(dataframe, country_name):
    """Returns a labeled table summarizing extreme stores for one country."""
    north_row, south_row, west_row, east_row, center_data = get_edge_and_center(dataframe, country_name, country_name)
    rows = [
        {"Measure": "Northernmost", "Store": north_row["Store Name"], "City": north_row["City"], "State": north_row["State"]},
        {"Measure": "Southernmost", "Store": south_row["Store Name"], "City": south_row["City"], "State": south_row["State"]},
        {"Measure": "Westernmost", "Store": west_row["Store Name"], "City": west_row["City"], "State": west_row["State"]},
        {"Measure": "Easternmost", "Store": east_row["Store Name"], "City": east_row["City"], "State": east_row["State"]},
        {"Measure": "Center Point", "Store": center_data["name"], "City": f"{center_data['Latitude']:.2f}", "State": f"{center_data['Longitude']:.2f}"},
    ]
    return pd.DataFrame(rows)


def edge_world_section(dataframe):
    """Renders the map and edge analysis section."""
    st.header("Edge of the LEGO World")
    st.write(
        "This section shows how far the LEGO network stretches in each country. The maps highlight the northernmost, southernmost, easternmost, and westernmost stores, plus the average center of the network."
    )
    st.write(
        "Use the latitude slider to focus on a narrower part of the network. The goal is to help the reader see how store placement changes from north to south in both the USA and Canada."
    )

    min_lat = float(dataframe["Latitude"].min())
    max_lat = float(dataframe["Latitude"].max())

    # [ST2]
    latitude_range = st.slider(
        "Adjust the latitude range to filter stores before mapping",
        min_value=min_lat,
        max_value=max_lat,
        value=(min_lat, max_lat),
    )

    lat_filtered = dataframe[
        (dataframe["Latitude"] >= latitude_range[0]) & (dataframe["Latitude"] <= latitude_range[1])
    ].copy()

    usa_col, canada_col = st.columns(2)
    with usa_col:
        st.subheader("USA Map")
        usa_map = create_country_map(lat_filtered, "USA")
        if usa_map is not None:
            # [MAP]
            components.html(usa_map._repr_html_(), height=500)
            st.dataframe(build_edge_table(lat_filtered, "USA"), use_container_width=True, hide_index=True)
            st.write("The USA map helps show where the retail network reaches its farthest edges and where its average center sits.")
        else:
            st.warning("No USA stores match the current latitude filter.")

    with canada_col:
        st.subheader("Canada Map")
        canada_map = create_country_map(lat_filtered, "Canada")
        if canada_map is not None:
            components.html(canada_map._repr_html_(), height=500)
            st.dataframe(build_edge_table(lat_filtered, "Canada"), use_container_width=True, hide_index=True)
            st.write("The Canada map shows whether stores are concentrated in a narrower corridor or spread more widely across the country.")
        else:
            st.warning("No Canada stores match the current latitude filter.")

    st.subheader("Code used for the map and edge calculations")
    st.code("""#[FUNC2P]
def get_edge_and_center(dataframe, country_name, label_prefix="Store"):
    country_df = dataframe[dataframe["Country"] == country_name].copy()
    north_row = country_df.loc[country_df["Latitude"].idxmax()]
    south_row = country_df.loc[country_df["Latitude"].idxmin()]
    west_row = country_df.loc[country_df["Longitude"].idxmin()]
    east_row = country_df.loc[country_df["Longitude"].idxmax()]
    center_lat = country_df["Latitude"].mean()
    center_lon = country_df["Longitude"].mean()
    return north_row, south_row, west_row, east_row, {"Latitude": center_lat, "Longitude": center_lon}

# [MAP]
usa_map = create_country_map(lat_filtered, "USA")
canada_map = create_country_map(lat_filtered, "Canada")""", language="python")
