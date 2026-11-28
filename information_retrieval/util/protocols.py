from abc import abstractmethod, ABC
from typing import Protocol

from information_retrieval.text_parsing.text_parser import TextParser

# Functional Interface for all Trees that have an evaluator
class Evaluatable(Protocol):
  # The parent method of evaluation process
  # Some models return a set of document IDs but some return document IDs and rank with it
  @abstractmethod
  def evaluate(self, inverted_index: dict[str, set[str] | set[tuple[int, str]]], doc_ids: set[str], weights_index: dict[tuple[str, str], float]) -> set[str] | list[str] | list[tuple[str, float]]:
    raise NotImplementedError


# Functional Interface for all objects that provide documents
class DocumentsProvider(Protocol):
  @abstractmethod
  def documents(self) -> dict[str, list[str]]:
    raise NotImplementedError


# Functional Interface for all objects that provide inverted index
class InvertedIndexProvider(Protocol):
  @abstractmethod
  def inverted_index(self) -> dict[str, set[str]]:
    raise NotImplementedError


# Abstract base class for all search models in the code
class SearchModel(ABC, TextParser, DocumentsProvider):
  # Store the documents internally
  # a map between id: preprocessed document content
  # You can remove only the value later and store 1 in it.
  # Be careful it will be used to know if there is no two documents share the same id in the model
  _docs = None  # type: dict[str, list[str]]


  def __init__(self, documents: list[str] | dict[str, str], ids: list[str] | None = None):
    self._docs = {}

    super().__init__()

    # If the user passed dict
    if type(documents) == dict:
      for id in documents:
        if type(id) != str:
          raise ValueError("The IDs must be string")
        if id in self._docs:
          raise KeyError(f"Conflict key. There is a document with id {id}")

        self.add_document(id, documents[id])


    # In case lists map between them simply
    elif type(documents) == list and type(ids) == list and len(documents) == len(ids):
      for i in range(len(documents)):
        if type(ids[i]) != str:
          raise ValueError("The IDs must be string")
        self.add_document(ids[i], documents[i])

    else:
      raise ValueError("The documents and ids are either not the same length. Or they are not lists.")


  # Add document to the dict
  def add_document(self, id: str, document: str):
    if type(id) != str:
      raise ValueError("The ID must be a string")


    # Preprocess the document
    preprocessed = self.preprocess(document)

    # Skip if the text was empty
    # ex. 'The other', '', '   '...
    if len(preprocessed) == 0:
      print("Warning: an empty document (after prepreocessing) has been discarded")
      return

    self._docs[id] = preprocessed

    # Index the document
    self._index_document(id)


  # Getter for documents
  def documents(self) -> dict[str, list[str]]:
    return self._docs


  # The core method to search in using the X model
  @abstractmethod
  def search(self, query: str, warn: bool, friendly_query: bool) -> list[str]:
    raise NotImplementedError


  # The indexing stage is different from a model to another
  @abstractmethod
  def _index_document(self, id: str):
    raise NotImplementedError
