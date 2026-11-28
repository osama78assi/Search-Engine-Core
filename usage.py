"""
Usage examples for the information_retrieval package. It is only here to try the models by hand,
it is not part of the library.

It runs the three models on the BeIR/scifact corpus (loaded with the `datasets` library):

  - Boolean model:          build it and run some queries
  - Extended boolean model: build it with TF-IDF weighting (default arguments) and run some queries
  - Vector model:           build it, run simple queries, queries with expansion and queries with feedback

Run it from this folder:

    python usage.py                 # whole corpus (~5k documents, takes a few minutes)
    python usage.py --limit 1000    # only the first 1000 documents. Much faster
"""
import argparse
import random
from copy import deepcopy

import pandas as pd
from datasets import load_dataset

from information_retrieval.models.boolean.model import BoolModel
from information_retrieval.models.extended_boolean.model import ExtendedBoolModel, WeightingMethods
from information_retrieval.models.vector.model import VectorModel


# Show the whole tables instead of the "..." version of pandas
pd.set_option("display.max_columns", None)
pd.set_option("display.width", 250)
pd.set_option("display.max_colwidth", 60)


def title(text):
  print("\n" + "=" * 100)
  print(text)
  print("=" * 100)


# ----------------------------------------------------------------------------------------------
# Data
# ----------------------------------------------------------------------------------------------
def load_corpus(limit=None):
  # Load the dataset
  dataset = load_dataset(
    "BeIR/scifact",
    "corpus",
    split="corpus"
  )

  print("Number of documents:", len(dataset))

  # Prepare the documents
  docs = []

  doc_ids = []

  for item in dataset:
    text = (
      item["title"] + " " +
      item["text"]
    )

    docs.append(text)
    doc_ids.append(item["_id"])

  if limit is not None:
    dataset = dataset.select(range(min(limit, len(dataset))))
    docs = docs[:limit]
    doc_ids = doc_ids[:limit]

  print("Total documents:", len(docs))

  return dataset, docs, doc_ids


# Saving the testing queries
testing_queries = pd.DataFrame([
  {
    "Number": 1,
    "Research Area": "Medicine",
    "Query": "cancer treatment immunotherapy"
  },
  {
    "Number": 2,
    "Research Area": "Medicine",
    "Query": "diabetes insulin resistance"
  },
  {
    "Number": 3,
    "Research Area": "Medicine",
    "Query": "cardiovascular disease prevention"
  },
  {
    "Number": 4,
    "Research Area": "Biology",
    "Query": "gene expression regulation"
  },
  {
    "Number": 5,
    "Research Area": "Biology",
    "Query": "protein structure prediction"
  },
  {
    "Number": 6,
    "Research Area": "Biology",
    "Query": "genetic mutation disease"
  },
  {
    "Number": 7,
    "Research Area": "Neuroscience",
    "Query": "brain neural activity"
  },
  {
    "Number": 8,
    "Research Area": "Neuroscience",
    "Query": "memory learning neurons"
  },
  {
    "Number": 9,
    "Research Area": "Neuroscience",
    "Query": "Alzheimer disease progression"
  },
  {
    "Number": 10,
    "Research Area": "Immunology",
    "Query": "immune response infection"
  },
  {
    "Number": 11,
    "Research Area": "Immunology",
    "Query": "vaccine antibody production"
  },
  {
    "Number": 12,
    "Research Area": "Immunology",
    "Query": "inflammation immune cells"
  },
  {
    "Number": 13,
    "Research Area": "Biomedical Research",
    "Query": "clinical trial drug effectiveness"
  },
  {
    "Number": 14,
    "Research Area": "Biomedical Research",
    "Query": "disease diagnosis biomarkers"
  },
  {
    "Number": 15,
    "Research Area": "Biomedical Research",
    "Query": "medical treatment patient outcomes"
  },
])


# ----------------------------------------------------------------------------------------------
# Boolean model
# ----------------------------------------------------------------------------------------------
def boolean_model_usage(docs, doc_ids):
  title("Boolean model")

  # Init the model once. This operation takes time
  boolean_model = BoolModel(documents=docs, ids=doc_ids)

  # Without OR, AND, NOT
  # One from each category

  queries = testing_queries[testing_queries["Number"].isin([1, 4, 7, 10, 15])].copy()

  # Search result
  search_result = queries.loc[:,"Query"].apply(boolean_model.search)

  # Add the document IDs
  queries.loc[queries.index, "Retrieved Document IDs"] = (search_result)

  # Add the matching count
  queries.loc[queries.index, "Matching Count"] = (search_result.map(lambda val: len(val)))

  print("\n[Without OR, AND, NOT]")
  print(queries)

  # With OR, AND, NOT
  # One from each category
  sample_queries = pd.DataFrame([
    {
      "Query": "treatment cancer AND treatment immunotherapy AND immunotherapy"
    },
    {
      "Query": "insulin diabetes OR insulin OR resistance"
    },
    {
      "Query": "expression gene AND expression AND regulation"
    },
    {
      "Query": "(cancer AND genetic AND treatment) OR (cell AND RNA)"
    },
    {
      "Query": "(cancer AND genetic AND treatment) OR (NOT cell)"
    }
  ])

  # Search result
  search_result = sample_queries.loc[:,"Query"].apply(boolean_model.search)

  # Add the document IDs
  sample_queries.loc[sample_queries.index, "Retrieved Document IDs"] = (search_result)

  # Add the matching count
  sample_queries.loc[sample_queries.index, "Matching Count"] = (search_result.map(lambda val: len(val)))

  print("\n[With OR, AND, NOT]")
  print(sample_queries)


# ----------------------------------------------------------------------------------------------
# Extended boolean model
# ----------------------------------------------------------------------------------------------
def extended_boolean_model_usage(docs, doc_ids):
  title("Extended boolean model (TF-IDF weighting)")

  # The weighting is picked once in the constructor. Everything else is the default (p = 2)
  extended_bool_model = ExtendedBoolModel(documents=docs, ids=doc_ids, weighting_method=WeightingMethods.TF_IDF)

  # Without OR, AND, NOT
  # One from each category

  queries = testing_queries[testing_queries["Number"].isin([2, 5, 8, 11, 13])].copy()

  # Search result
  search_result = queries.loc[:,"Query"].apply(extended_bool_model.search)

  # Add the document IDs
  queries.loc[queries.index, "Retrieved Document IDs"] = (search_result)

  # Add the matching count
  queries.loc[queries.index, "Matching Count"] = (search_result.map(lambda val: len(val)))

  print("\n[Without OR, AND, NOT]")
  print(queries)

  # With OR, AND, NOT
  sample_queries = pd.DataFrame([
    {
      "Query": "treatment cancer AND treatment immunotherapy AND immunotherapy"
    },
    {
      "Query": "insulin diabetes OR insulin OR resistance"
    },
    {
      "Query": "expression gene AND expression AND regulation"
    },
    {
      "Query": "(cancer AND genetic AND treatment) OR (cell AND RNA)"
    },
    {
      "Query": "(cancer AND genetic AND treatment) OR (NOT cell)"
    }
  ])

  # Search result
  search_result = sample_queries.loc[:,"Query"].apply(extended_bool_model.search)

  # Add the document IDs
  sample_queries.loc[sample_queries.index, "Retrieved Document IDs"] = (search_result)

  # Add the matching count
  sample_queries.loc[sample_queries.index, "Matching Count"] = (search_result.map(lambda val: len(val)))

  print("\n[With OR, AND, NOT]")
  print(sample_queries)


# ----------------------------------------------------------------------------------------------
# Vector space model
# ----------------------------------------------------------------------------------------------
def vector_model_usage(dataset, docs, doc_ids):
  title("Vector space model")

  # Initialize the model
  vector_model = VectorModel(docs, doc_ids)

  # Search for every query

  queries = testing_queries.copy()

  # Search result. Top 15 for each query only
  search_result = queries.loc[:,"Query"].apply(lambda query: vector_model.search(query, limit=15, return_weights=True))

  # Add the document IDs
  queries.loc[queries.index, "Retrieved Document IDs"] = (search_result)


  # Make line for each query result
  queries = queries.explode("Retrieved Document IDs", ignore_index=True).copy()

  # Add cosine similarity
  queries.loc[queries.index, "Cosine Similarity"] = queries["Retrieved Document IDs"].apply(lambda pair: pair[1])

  # The Rank is ordered lists from 1-15 because documents are
  queries.loc[queries.index, "Rank"] = (list(range(1, 15)) * len(testing_queries))

  # Add document id
  queries.loc[queries.index, "Document ID"] = queries["Retrieved Document IDs"].apply(lambda pair: pair[0])

  # Drop some unwanted columns like number
  queries = queries.drop(columns=["Number", "Retrieved Document IDs"]).copy()

  # Extract page title
  titles = {}
  search_area = list(queries["Document ID"])

  for item in dataset:
    if item["_id"] in search_area:
      titles[item["_id"]] = item["title"]

  # Add paper title
  queries.loc[queries.index, "Paper Title"] = queries['Document ID'].apply(lambda x: titles[x])

  queries = queries[["Query", "Research Area", "Rank", "Document ID", "Paper Title", "Cosine Similarity"]]

  print("\n[Top 15 documents for each one of the 15 queries]")
  print(queries)

  return vector_model


# Helper function to merge them in order. Like first with first. Second with Second and so on
def merge_in_order(li1: list[any], li2: list[any]) -> list[list[any]]:
  final = []

  # loop over the longest one
  longest = li1 if len(li1) >= len(li2) else li2
  smallest = li2 if longest == li1 else li1

  for i in range(len(longest)):
    res = []
    # Put the first term
    res.append(longest[i])

    # In case the smallest had less items. Add None
    if i >= len(smallest):
      res.append(None)

    # Otherwise add it
    else:
      res.append(smallest[i])

    # Add the res to the final
    final.append(res)

  return final


def query_expansion_usage(vector_model):
  title("Vector space model: query expansion (WordNet)")

  # Search for every query

  queries = testing_queries[testing_queries["Number"].isin([8, 1, 2, 11, 13])].copy()

  # Show the expanded query
  queries.loc[queries.index, "Expanded Query"] = queries["Query"].apply(lambda q: vector_model.expand_query(q))

  # Search result. Top 5 for each query only. One time normal and other time expanded to be easier when exploading the dataframe
  # The first one is the normal. The second one is the expanded
  queries.loc[queries.index, "Retrieved_docs"] = queries.loc[:,"Query"].apply(lambda query: merge_in_order(vector_model.search(query, limit=5, return_weights=True), vector_model.search(query, limit=5, return_weights=True, expand_query=True)))


  # Explode the dataframe for column Retrieved_docs
  queries = queries.explode(column=["Retrieved_docs"], ignore_index=True).copy()

  # Adding the normal query matched document
  queries.loc[queries.index, "Normal Query Document ID"] = queries["Retrieved_docs"].apply(lambda pair: pair[0][0])

  # Add the cosine similarity result for normal queries
  queries.loc[queries.index, "Normal Query Document Cosine"] = queries["Retrieved_docs"].apply(lambda pair: pair[0][1])

  # Add the Rank for normal query
  queries.loc[queries.index, "Normal Query Document Rank"] = list(range(1, 6)) * 5

  # Same for expanded query
  queries.loc[queries.index, "Expanded Query Document ID"] = queries["Retrieved_docs"].apply(lambda pair: pair[1][0])

  queries.loc[queries.index,"Expanded Query Document Cosine"] = queries["Retrieved_docs"].apply(lambda pair: pair[1][1])

  queries.loc[queries.index, "Expanded Query Document Rank"] = list(range(1, 6)) * 5

  # Drop some columns
  queries = queries.drop(columns=["Number", "Retrieved_docs"]).copy()

  print(queries)


def relevance_feedback_usage(vector_model):
  title("Vector space model: Rocchio relevance feedback")

  # Search for every query

  queries = testing_queries[testing_queries["Number"].isin([8, 1, 2, 11, 13])].copy()

  # Search result. Top 5 for each query only. One time normal and other time feedback to be easier when exploding
  def get_feedback_results(query):

    # Feedback search without applying feedback
    feedback_result = vector_model.feedback_search(query, limit=5, return_weights=True)

    # Copy the original search results
    normal_results = deepcopy(feedback_result.search_result())

    # Get the available documents
    available_docs = list(feedback_result.last_result().keys())

    # Pick random two document ids and consider them relevant
    relevant_docs = random.sample(available_docs, 2)

    # Apply feedback
    feedback_result.feedback(relevant_ids=set(relevant_docs), return_weights=True, limit=5)

    # Get the feedback search results
    feedback_results = feedback_result.search_result()

    return merge_in_order(normal_results, feedback_results), relevant_docs


  # Store the search results and relevant documents
  feedback_data = queries["Query"].apply(get_feedback_results)

  # Show the feedback query results
  queries.loc[queries.index, "Retrieved_docs"] = feedback_data.apply(lambda result: result[0])

  # Show the relevant documents selected randomly
  queries.loc[queries.index, "Relevant Documents"] = feedback_data.apply(lambda result: result[1])

  # Explode the dataframe for column Retrieved_docs
  queries = queries.explode(column=["Retrieved_docs"], ignore_index=True).copy()

  # Adding the normal query matched document
  queries.loc[queries.index, "Normal Query Document ID"] = queries["Retrieved_docs"].apply(lambda pair: pair[0][0])

  # Add the cosine similarity result for normal queries
  queries.loc[queries.index, "Normal Query Document Cosine"] = queries["Retrieved_docs"].apply(lambda pair: pair[0][1])

  # Add the Rank for normal query
  queries.loc[queries.index, "Normal Query Document Rank"] = list(range(1, 6)) * 5

  # Same for feedback query
  queries.loc[queries.index, "Feedback Query Document ID"] = queries["Retrieved_docs"].apply(lambda pair: pair[1][0])

  # Add the cosine similarity result for feedback queries
  queries.loc[queries.index, "Feedback Query Document Cosine"] = queries["Retrieved_docs"].apply(lambda pair: pair[1][1])

  # Add the Rank for feedback query
  queries.loc[queries.index, "Feedback Query Document Rank"] = list(range(1, 6)) * 5

  # Drop some columns
  queries = queries.drop(columns=["Number", "Retrieved_docs"]).copy()

  print(queries)


# ----------------------------------------------------------------------------------------------
def main():
  parser = argparse.ArgumentParser(description="Run every retrieval model on the BeIR/scifact corpus")
  parser.add_argument("--limit", type=int, default=None, help="only use the first N documents of the corpus")
  args = parser.parse_args()

  dataset, docs, doc_ids = load_corpus(args.limit)

  boolean_model_usage(docs, doc_ids)
  extended_boolean_model_usage(docs, doc_ids)
  vector_model = vector_model_usage(dataset, docs, doc_ids)
  query_expansion_usage(vector_model)
  relevance_feedback_usage(vector_model)


if __name__ == "__main__":
  main()