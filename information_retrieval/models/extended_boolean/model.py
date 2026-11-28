from typing import override

from information_retrieval.text_parsing.helper import Operations
from information_retrieval.util.protocols import SearchModel, InvertedIndexProvider
from information_retrieval.models.weighings.TF_IDF import TFIDF


# The extended boolean model allows you to choose the weighting method
class WeightingMethods:
  BOOLEAN = 0
  TF_IDF = 1


# NOTE: imported after WeightingMethods on purpose. The tree imports WeightingMethods from this
# file, so it has to exist before the tree module gets loaded (circular import)
from information_retrieval.models.extended_boolean.abstract_syntax_tree import ExtendedBoolModelAST


# This extends TF_IDF but it only uses it in case you chose that from the constructor
# Meaning the weighting method can't be changed during runtime
class ExtendedBoolModel(SearchModel, TFIDF, InvertedIndexProvider):
  # The actual index. Word points to punch of IDs
  _inverted_index = None # type: dict[str, set[str]]

  # Set of document IDs It's just some kind of optimization
  _doc_ids = None # type: set[str]

  # specify the weighting method
  __weighting_method = None # type: WeightingMethods

  # For optimization purposes only. I will stop the calculation for the weightings on the fly. When the weighting
  # is TF-IDF as we can run it only once when the constructor finishes preprocessing the documents
  __skip_calc_weights = None


  def __init__(self, documents: list[str] | dict[str, str], ids: list[str] | None = None, weighting_method: WeightingMethods = WeightingMethods.BOOLEAN):
    if weighting_method is None:
      raise ValueError(f"Unrecognized weighting method {weighting_method}")

    # Init properties
    self._inverted_index = {}
    self._doc_ids = set()

    self.__weighting_method = weighting_method

    # Stop the calculation
    self.__skip_calc_weights = True

    # Init properties
    super().__init__(documents=documents, ids=ids)

    self.__skip_calc_weights = False

    # Calc the weights in one go
    if self.__weighting_method == WeightingMethods.TF_IDF:
      self._recalc_weights()


  # Override the method just to set the type of the returned tree
  @override
  def parse_query(self, query, warn=True, friendly_query=True, operator_to_fill=Operations.AND, AST=ExtendedBoolModelAST) -> ExtendedBoolModelAST | None:
    return super().parse_query(query, warn, friendly_query, operator_to_fill, AST)


  # Search in the index
  # Either return the set of document IDs.
  # The sort if for ranked documents (result of evaluation)
  @override
  def search(self, query, warn=True, friendly_query=True, operator_to_fill=Operations.AND) -> list[str]:
    # Parse the query and build the AST
    ast = self.parse_query(query, warn, friendly_query, operator_to_fill)
    
    if ast is None:
      return []
    
    ast.set_weighting_method(self.__weighting_method)

    # Evaluate
    return ast.evaluate(self._inverted_index, self._doc_ids, self._weight_index if (self.__weighting_method == WeightingMethods.TF_IDF) else None)


  # You can customize the P value (don't make it very high we all know why XD )
  def search_adjusted(self, query, warn=True, friendly_query=True, p=2, return_weights=False, operator_to_fill=Operations.AND) -> list[str|tuple[str, float]]:
    ast = self.parse_query(query, warn, friendly_query, operator_to_fill)

    if ast is None:
      return []

    ast.set_p(p)
    ast.set_weighting_method(self.__weighting_method)

    if return_weights or (self.__weighting_method == WeightingMethods.TF_IDF):
      return ast.evaluate_adjusted(self._inverted_index, self._doc_ids, weights_index=self._weight_index, return_weights=return_weights)

    return ast.evaluate(self._inverted_index, self._doc_ids)


  # Index the document
  @override
  def _index_document(self, id: str):
    # Update the stored documentss
    self._doc_ids.add(id)

    # Loop over the tokens
    # Add them to the index
    # Token -> set of documents
    for token in self._docs[id]:
      # When weighing is TF_IDF then use its features
      if self.__weighting_method == WeightingMethods.TF_IDF:
        self._check_term_doc(token, id)

      # If it's not exists create the set
      if token not in self._inverted_index:
        self._inverted_index[token] = set([id])
      else:
        # Or just add :]
        self._inverted_index[token].add(id)

    # When finish recalculate the weightings in case you use TF_IDF
    if self.__weighting_method == WeightingMethods.TF_IDF and not self.__skip_calc_weights:
      self._recalc_weights()


  @override
  def inverted_index(self):
    return self._inverted_index
