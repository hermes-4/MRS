# Load movies.csv
# @st.cache_data
# def load_data():
#     movies = pd.read_csv("movies.csv")
#     movies["genres"] = movies["genres"].fillna("")  # handle missing
#     return movies

# # Create similarity matrix
# @st.cache_resource
# def create_similarity(movies_df):
#     tfidf = TfidfVectorizer(stop_words="english")
#     tfidf_matrix = tfidf.fit_transform(movies_df["genres"])
#     cosine_sim = cosine_similarity(tfidf_matrix, tfidf_matrix)
#     return cosine_sim

# # Recommendation function
# def recommend(movie_title, movies, cosine_sim):
#     indices = pd.Series(movies.index, index=movies["title"]).drop_duplicates()
#     if movie_title not in indices:
#         return []
#     idx = indices[movie_title]
#     sim_scores = list(enumerate(cosine_sim[idx]))
#     sim_scores = sorted(sim_scores, key=lambda x: x[1], reverse=True)[1:6]
#     movie_indices = [i[0] for i in sim_scores]
#     return movies.iloc[movie_indices][["title", "genres"]]

# # App UI
# st.set_page_config(page_title="🎬 Movie Recommender", layout="centered")
# st.title("🎥 Movie Recommender App")

# movies = load_data()
# cosine_sim = create_similarity(movies)

# movie_list = movies["title"].sort_values().tolist()
# selected_movie = st.selectbox("Select a movie you like:", movie_list)

# if st.button("Get Recommendations"):
#     results = recommend(selected_movie, movies, cosine_sim)
#     if not results.empty:
#         st.subheader("You might also like:")
#         for _, row in results.iterrows():
#             st.markdown(f"**{row['title']}** — _{row['genres']}_")
#     else:
#         st.warning("No recommendations found.")



# import streamlit as st
# import pandas as pd

# # Load association rules
# rules = pd.read_csv("outputs/association_rules.csv")

# # Convert stringified sets to actual sets
# rules["antecedents"] = rules["antecedents"].apply(eval)
# rules["consequents"] = rules["consequents"].apply(eval)

# # Get all unique movies from antecedents
# all_movies = sorted({movie for antecedent in rules["antecedents"] for movie in antecedent})

# # Sidebar: Multiselect input
# st.sidebar.title("Movie Recommender")
# selected_movies = st.sid ebar.multiselect("Select one or more movies you’ve watched", all_movies)

# st.title("🎬 Recommended Movies")

# if selected_movies:
#     # Filter rules where ALL selected movies are in the antecedent
#     matching_rules = rules[rules["antecedents"].apply(lambda antecedent: all(movie in antecedent for movie in selected_movies))]

#     if not matching_rules.empty:
#         # Flatten and deduplicate consequents
#         recommended_movies = sorted({movie for consequent in matching_rules["consequents"] for movie in consequent})
#         # Exclude movies already selected
#         recommended_movies = [movie for movie in recommended_movies if movie not in selected_movies]

#         if recommended_movies:
#             st.write(f"Because you watched: {', '.join(selected_movies)}")
#             st.subheader("You might also like:")
#             for movie in recommended_movies:
#                 st.markdown(f"- {movie}")
#         else:
#             st.info("No new recommendations found. Try selecting different movies.")
#     else:
#         st.warning("No rules match the selected combination.")
# else:
#     st.info("Select at least one movie from the sidebar to get recommendations.")


import streamlit as st
import pandas as pd
from ast import literal_eval

rules = pd.read_csv("outputs/association_rules.csv")

if isinstance(rules["antecedents"].iloc[0], str) and rules["antecedents"].iloc[0].startswith("{"):
    rules["antecedents"] = rules["antecedents"].apply(lambda x: literal_eval(x))
    rules["consequents"] = rules["consequents"].apply(lambda x: literal_eval(x))
else:
    rules["antecedents"] = rules["antecedents"].apply(lambda x: set([x]))
    rules["consequents"] = rules["consequents"].apply(lambda x: set([x]))

unique_movies = sorted(set(movie for s in rules["antecedents"] for movie in s))

st.title("🎬 Market Basket Movie Recommender")
st.markdown("Select one or more movies you like and get recommendations based on association rules.")

selected_movies = st.multiselect("📽️ Pick movies you’ve watched and liked:", unique_movies)

if selected_movies:
    selected_set = set(selected_movies)

    matching_rules = rules[rules["antecedents"].apply(lambda ant: selected_set.issubset(ant))]

    if matching_rules.empty:
        st.warning("No recommendations found for the selected combination. Try fewer or different movies.")
    else:
        recommended = set()
        for consequents in matching_rules["consequents"]:
            recommended.update(consequents)

        final_recommendations = sorted(recommended - selected_set)

        st.markdown("### 🎥 Because you watched:")
        st.write(", ".join(selected_movies))

        st.markdown("### 🎯 You might also like:")
        for rec in final_recommendations:
            st.write(f"- {rec}")
else:
    st.info("Please select at least one movie to get recommendations.")
