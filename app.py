import streamlit as st
import pandas as pd

rules = pd.read_csv("outputs/association_rules.csv")

if isinstance(rules["antecedents"].iloc[0], str) and rules["antecedents"].iloc[0].startswith("{"):
    rules["antecedents"] = rules["antecedents"].apply(lambda x: set(item.strip() for item in literal_eval(x)))
    rules["consequents"] = rules["consequents"].apply(lambda x: set(item.strip() for item in literal_eval(x)))
else:
    rules["antecedents"] = rules["antecedents"].apply(lambda x: set(item.strip() for item in str(x).split(",")))
    rules["consequents"] = rules["consequents"].apply(lambda x: set(item.strip() for item in str(x).split(",")))

all_items = [item for movie_set in rules["antecedents"].tolist() + rules["consequents"].tolist() for item in movie_set]
unique_movies = sorted(set(all_items))

st.title("🎬 Movie Recommender System")
st.markdown("Select one or more movies you like and get recommendations based on association rules.")

selected_movies = st.multiselect("📽️ Pick movies you’ve watched and liked:", unique_movies)

if selected_movies:
    selected_set = set(selected_movies)

    matching_rules = rules[rules["antecedents"].apply(lambda ant: selected_set.issubset(ant))]

    if matching_rules.empty:
        st.warning("No recommendations found for the selected combination. Try fewer or different movies.")
    else:
        all_recommended = [movie for conseq in matching_rules["consequents"] for movie in conseq]
        final_recommendations = sorted(set(all_recommended) - selected_set)
        final_recommendations = final_recommendations[:10]

        st.markdown("### Because you watched:")
        st.write(", ".join(selected_movies))

        st.markdown("### You might also like:")
        for rec in final_recommendations:
            st.write(f"- {rec}")
else:
    st.info("Please select at least one movie to get recommendations.")
