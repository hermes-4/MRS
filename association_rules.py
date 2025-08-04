import pandas as pd
from mlxtend.frequent_patterns import apriori, association_rules
from mlxtend.preprocessing import TransactionEncoder
import os

ratings = pd.read_csv("mrsd/ratings_small.csv")
movies = pd.read_csv("mrsd/movies_metadata.csv", low_memory=False)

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

frequent_itemsets = apriori(df, min_support=0.2, use_colnames=True)

rules = association_rules(frequent_itemsets, metric="lift", min_threshold=1.2)

rules = rules[rules["confidence"] > 0.4] 

rules = rules.sample(n=min(len(rules), 1000), random_state=42)

rules["antecedents"] = rules["antecedents"].apply(lambda x: ', '.join(list(x)))
rules["consequents"] = rules["consequents"].apply(lambda x: ', '.join(list(x)))

os.makedirs("outputs", exist_ok=True)
rules.to_csv("outputs/association_rules.csv", index=False)
print(f"[INFO] Saved {len(rules)} rules to outputs/association_rules.csv")
