# import pandas as pd
# from mlxtend.preprocessing import TransactionEncoder
# from mlxtend.frequent_patterns import apriori, association_rules


# def load_and_merge_data(movies_path, ratings_path, filter_adult=True):
#     # Load datasets
#     movies = pd.read_csv(movies_path, low_memory=False)
#     # ratings = pd.read_csv(ratings_path)
#     ratings = pd.read_csv(ratings_path, usecols=["userId", "movieId", "rating"])


#     # Fix data types
#     movies["id"] = pd.to_numeric(movies["id"], errors="coerce")

#     # Merge on 'movieId' and 'id'
#     merged = pd.merge(ratings, movies[["id", "title", "adult"]], left_on="movieId", right_on="id", how="inner")

#     # Optional: filter out adult content
#     if filter_adult:
#         merged = merged[merged["adult"] == "False"]

#     # Filter for ratings > 3.0 to indicate 'liked' movies
#     merged = merged[merged["rating"] > 3.0]

#     return merged


# def prepare_transactions(merged_df):
#     # Group by user and aggregate titles
#     user_movies = merged_df.groupby('userId')['title'].apply(list)
#     transactions = user_movies.tolist()

#     # Transform into one-hot encoded DataFrame
#     te = TransactionEncoder()
#     te_array = te.fit(transactions).transform(transactions)
#     df = pd.DataFrame(te_array, columns=te.columns_)

#     return df


# def generate_rules(df, min_support=0.02, min_lift=1.0):
#     frequent_itemsets = apriori(df, min_support=min_support, use_colnames=True)
#     rules = association_rules(frequent_itemsets, metric="lift", min_threshold=min_lift)

#     # Convert frozensets to regular sets for readability
#     rules["antecedents"] = rules["antecedents"].apply(lambda x: set(x))
#     rules["consequents"] = rules["consequents"].apply(lambda x: set(x))

#     return rules

import pandas as pd
from mlxtend.frequent_patterns import apriori, association_rules
from mlxtend.preprocessing import TransactionEncoder
import os

ratings = pd.read_csv("C:/Users/atwin/Desktop/movie_recommender/mrsd/ratings_small.csv")
movies = pd.read_csv("C:/Users/atwin/Desktop/movie_recommender/mrsd/movies_metadata.csv", low_memory=False)

ratings['movieId'] = pd.to_numeric(ratings['movieId'], errors='coerce')
movies['id'] = pd.to_numeric(movies['id'], errors='coerce')

ratings = ratings.dropna(subset=['movieId'])
movies = movies.dropna(subset=['id'])

top_movie_ids = ratings['movieId'].value_counts().head(100).index
ratings = ratings[ratings['movieId'].isin(top_movie_ids)]

sampled_users = ratings['userId'].drop_duplicates().sample(n=50, random_state=42)
ratings = ratings[ratings['userId'].isin(sampled_users)]

ratings = ratings[ratings['rating'] > 3.0]

ratings = pd.merge(ratings, movies[['id', 'title']], left_on='movieId', right_on='id')

transactions = ratings.groupby("userId")["title"].apply(list).tolist()

te = TransactionEncoder()
te_array = te.fit(transactions).transform(transactions)
df = pd.DataFrame(te_array, columns=te.columns_)

frequent_itemsets = apriori(df, min_support=0.1, use_colnames=True)

rules = association_rules(frequent_itemsets, metric="lift", min_threshold=0.8)

rules["antecedents"] = rules["antecedents"].apply(lambda x: ', '.join(list(x)))
rules["consequents"] = rules["consequents"].apply(lambda x: ', '.join(list(x)))

os.makedirs("outputs", exist_ok=True)
rules.to_csv("outputs/association_rules.csv", index=False)
print(f"[INFO] Saved {len(rules)} rules to outputs/association_rules.csv")
