from math import log2
from abc import ABC

from information_retrieval.util.protocols import InvertedIndexProvider, DocumentsProvider


# This abstract class will allow the model to store and maintain TF-IDF weighting
# You see that the children classes should have inverted index and documents
class TFIDF(ABC, InvertedIndexProvider, DocumentsProvider):
  # Store the frequency count for each term in a document
  # (term, doc_id) -> TF
  _TF_index = None # type: dict[tuple[str, str], int]

  # To store the maximum ferquent term count in a document
  # (doc_id) -> maximum TF
  _max_TF_index = None # type: dict[str, int]

  # The final weights
  # It's a map between terms, document ID and weight of term at that document
  _weight_index = None # type: dict[tuple[str, str], float]

  def __init__(self, **kwargs):
    self._TF_index = dict()
    self._max_TF_index = dict()
    self._weight_index = dict()
    # Call the super class to not break the MRO
    super().__init__(**kwargs)


  # Method to re-calculate the weights when a new document get added
  # You will call this method after you update. doc_counts, max_TF_index, TF_index, DFt_counts
  # And this method will loop over the weight_index and update that for you
  # But you need to give it an inverted index (term -> set[doc_ids])
  # NOTE: The parent class should have an inverted index
  def _recalc_weights(self):
    # Store the maximum TF-IDF found for normalization
    max_TF_IDF = None

    for term in self.inverted_index():
      for doc_id in self.inverted_index()[term]:
        key = (term, doc_id)
        # Weight = TF + IDF
        # TF = tf / max(tf) + log2(N/dfi)

        # How many document has the term
        dfi = len(self.inverted_index()[term])

        # Total document counts
        n = len(self.documents())

        # Frequency of the term in the document
        tf = self._TF_index[key]

        # Maximum frequency in the document
        max_tf = self._max_TF_index[doc_id]

        self._weight_index[key] = (tf / max_tf) * log2(n / dfi)

        if (max_TF_IDF is None) or self._weight_index[key] > max_TF_IDF:
          max_TF_IDF = self._weight_index[key]

    # Normalize the weights
    for key in self._weight_index:
      # Be careful from the case where the term weight is 0
      if max_TF_IDF != 0:
        self._weight_index[key] /= max_TF_IDF


  # Method to update or insert the TF count
  def __upsert_TF(self, term: str, document_id: str):
    key = (term, document_id)

    if key not in self._TF_index:
      self._TF_index[key] = 1
      return

    self._TF_index[key] += 1


  # Method to either update or insert the maximum TF weight for a document or skip
  def __upsert_max_TF(self, document_id: str, tf: int):
    if document_id not in self._max_TF_index:
      self._max_TF_index[document_id] = tf
      return

    if self._max_TF_index[document_id] < tf:
      self._max_TF_index[document_id] = tf


  # Only method you care about when you index a document
  # You need to call it for every term while indexing
  def _check_term_doc(self, term: str, document_id: str):
    # Update the TF index
    self.__upsert_TF(term, document_id)

    # Check the maximum
    self.__upsert_max_TF(document_id, self._TF_index[(term, document_id)])


  def TF_index(self) -> dict[tuple[str, str], float]:
    return self._TF_index


  # Getters
  def max_TF_index(self) -> dict[str, int]:
    return self._max_TF_index


  def weight_index(self) -> dict[tuple[str, str], float]:
    return self._weight_index


  def DF_index(self) -> list[tuple[str, int]]:
    return list(map(lambda term: (term, len(self.inverted_index()[term])), self.inverted_index()))


  def IDF_index(self) -> list[tuple[str, int]]:
    return list(map(lambda term: (term, log2(len(self.documents()) / len(self.inverted_index()[term]))), self.inverted_index()))
