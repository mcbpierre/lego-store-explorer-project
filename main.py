"""
Name: MC Pierre
CS230: Section 005
Data: Lego Stores in the USA and Canada
URL: https://lego-store-explorer-project-kudhybqkstj9rxcboeyyn2.streamlit.app/
Description:
This program is an interactive Streamlit data explorer for LEGO store distribution in
the U.S. and Canada. It uses only the provided spreadsheet data and organizes the app
into five sidebar tabs: Homepage, About Legos, Edge of the LEGO World, Zip Code
Clusters, and Store Identities. The application includes filters, charts, detailed maps,
and multiple-choice questions to tell a location based story with the data.

References:
- Streamlit documentation: https://docs.streamlit.io/develop/api-reference
- Pandas documentation: https://www.youtube.com/watch?v=2uvysYbKdjM
- Matplotlib documentation: https://seaborn.pydata.org/examples/grouped_barplot.html
- Folium documentation: https://python-visualization.github.io/folium/latest/getting_started.html
"""

from pathlib import Path

import pandas as pd
import streamlit as st

from tab3_edge_world import edge_world_section
from tab4_zip_clusters import zip_clusters_section
from tab5_store_identities import store_identities_section


st.set_page_config(page_title="LEGO Store Explorer", page_icon="woodenlego.jpg", layout="wide")

"""Constant used for repeated use throughout the coding program"""
BASE_DIR = Path(__file__).resolve().parent # To make sure the data needed is being taken from the specified file with no mistakes or disruptions
CSV_FILE = BASE_DIR / "LegoUSACanada(in).csv"

# file 'requirements.txt' is there for the purpose of streaming the files from Github to Streamlit.io/cloud

@st.cache_data
# [FUNCCALL2]
def load_data(file_path=CSV_FILE):
    """Loads and cleans the LEGO store CSV file."""
    df = pd.read_csv(file_path)

    # [COLUMNS]
    df["Country"] = df["Country"].astype(str).str.strip()
    df["Country"] = df["Country"].replace({"CAN": "Canada", "US": "USA"})
    df["State"] = df["State"].astype(str).str.strip()
    df["City"] = df["City"].astype(str).str.strip()
    df["Store Name"] = df["Store Name"].astype(str).str.strip()
    df["Zip"] = df["Zip"].astype(str).str.strip()
    df["Latitude"] = pd.to_numeric(df["Latitude"])
    df["Longitude"] = pd.to_numeric(df["Longitude"])
    df = df.dropna(subset=["Latitude", "Longitude"]).copy()
    df["Store Label"] = (
        df["Store Name"] + "<br>" + df["City"] + ", " + df["State"] + "<br>" + df["Full Address"]
    )
    return df


#[FUNC2P]
def filter_data(dataframe, country_name, state_list=None):
    """Filters the data by country and optionally by state/province list."""
    # [FILTER1]
    filtered = dataframe[dataframe["Country"] == country_name].copy()
    if state_list:
        # [FILTER2]
        filtered = filtered[(filtered["State"].isin(state_list)) & (filtered["Latitude"].notna())].copy()
    return filtered


#[FUNCRETURN2]
def get_summary_stats(dataframe):
    """Returns summary metrics for a given dataframe."""
    total_stores = len(dataframe)
    total_cities = dataframe["City"].nunique()
    total_states = dataframe["State"].nunique()
    return total_stores, total_cities, total_states


#[FUNCCALL2]
def build_country_dict(dataframe):
    """Creates a dictionary of store counts by country."""
    counts = dataframe["Country"].value_counts().to_dict()
    # [DICTMETHOD]
    counts.setdefault("USA", 0)
    counts.setdefault("Canada", 0)
    return counts


def homepage_section(dataframe):
    """Renders the homepage section."""
    st.header("Homepage")
    total_stores, total_cities, total_states = get_summary_stats(dataframe)
    country_dict = build_country_dict(dataframe)

    col1, col2, col3 = st.columns(3)
    col1.metric("Total stores", total_stores)
    col2.metric("Cities", total_cities)
    col3.metric("States/Provinces", total_states)

    st.markdown(
        "This project explores where LEGO stores are located in the U.S. and Canada and uses only the spreadsheet data to tell a story about distribution, edges, clusters, and naming patterns."
    )

    """Video on a high traffic location as an example to give the user an idea on what's typically in a Lego store"""
    st.video("https://youtu.be/CG4CAaoxEUs?si=d-AanYaW-PWNYfJZ")

    video_quiz = st.radio(
        "What can be found in these LEGO stores as shown in the video?",
        ("bricks", "toys", "food", "legos")
    )
    if video_quiz == "bricks":
        st.write("You are partially correct, but that's not the answer I'm looking for.")
        st.write("You selected the correct answer.")
    if video_quiz == "toys":
        st.write("These are more than toys!!!")
    if video_quiz == "food":
        st.write("Get out, because your completely wrong.")

    real_quiz = st.radio(
        "Which large scale LEGO model does Brad mention to have 10,000 pieces?",
        ("The Statue of Liberty", "The Eiffel Tower", "The World Wonder Liner", "The LEGO Tree")
    )
    if real_quiz == "The Statue of Liberty":
        st.write("Wrong")
    if real_quiz == "The Eiffel Tower":
        st.write("Correct")
    if real_quiz == "The World Wonder Liner":
        st.write("Wrong")
    if real_quiz == "The LEGO Tree":
        st.write("Wrong")

    guess_state = st.text_input(
        "Type the state or province abbreviation where you think a LEGO store is most likely to be found"
    )
    st.multiselect(
        "Which broad region do you think has more LEGO stores?",
        ["North", "South", "West", "East"],
    )
    st.radio("Have you ever entered a LEGO store before?", ["Yes", "No"])

    if guess_state:
        state_counts = dataframe["State"].value_counts()
        guessed_total = int(state_counts.get(guess_state.upper(), 0))
        st.write(f"Your guess: {guess_state.upper()} appears {guessed_total} time(s) in the data.")

    st.write(f"Country totals from the spreadsheet: USA = {country_dict['USA']}, Canada = {country_dict['Canada']}")
    st.caption("| Project: LEGO Store Explorer |")
    print()
    st.caption("| Course: CS230 Section 005 |")
    print()
    st.caption("| Name: MC Pierre |")


def about_legos_section(dataframe):
    """Renders the About Legos section using only dataset-based framing."""
    st.header("How They Came About")
    st.write("This section introduces the idea behind the project, while going over a bit of the history of LEGO the company.")

    st.write("The picture illustrates what Lego use to be in contrast to what they are now.")
    if st.checkbox("Click to display image of history."):
        st.image("woodenlego.jpg")

    st.write(
        "Background: Lego began in 1932 as a Danish wooden toy company producing wooden ducks and cars. In 1949, the company introduced early interlocking bricks, and in 1958 the coupling system was patented."
    )
    st.write("Question")
    st.radio("When do you think LEGO became the first company in Denmark to use a plastic injection-molding machine for toys?", ["1945", "1957", "1947", "1938"])
    print()

    print()
    st.subheader("The Different Types of Lego Pieces in General")
    st.image("generalpieces.jpg")
    st.write("Think to yourself, which piece do you think is the most common?")
    st.slider(
        "What level of proficiency do you think you have when putting these pieces together to create something.",
        max_value=10,
        value=10,
    )

    st.subheader("City Themed Legos")
    st.image("citylego.jpg")
    st.subheader("Star Wars Themed Legos")
    st.image("starlego.jpg")
    st.subheader("Harry Potter Themed Legos")
    st.image("harrylego.jpg")
    st.subheader("Marvel's Themed Legos")
    st.image("marvellego.jpg")

    themes = ["City", "Star Wars", "Harry Potter", "Marvel"]
    favorite_theme = st.multiselect("Which LEGO themes do you prefer?", themes)
    if favorite_theme:
        st.write("Selected theme(s):", ", ".join(favorite_theme))


def main():
    """Main function for the Streamlit app."""
    df = load_data()

    st.title("🧱 LEGO Store Explorer: U.S. and Canada")
    st.caption("Built from the spreadsheet only, with charts, maps, and interactive filters.")

    st.sidebar.title("LEGO Store Explorer")
    st.sidebar.markdown("Use the menu below to move through the project.")

    page = st.sidebar.radio(
        "Choose a sidebar tab to learn",
        [
            "Homepage",
            "About Legos",
            "Edge of the LEGO World",
            "Zip Code Clusters",
            "Store Identities",
        ],
    )

    if page == "Homepage":
        homepage_section(df)
    elif page == "About Legos":
        about_legos_section(df)
    elif page == "Edge of the LEGO World":
        edge_world_section(df)
    elif page == "Zip Code Clusters":
        zip_clusters_section(df)
    elif page == "Store Identities":
        store_identities_section(df)


if __name__ == "__main__":
    main()
