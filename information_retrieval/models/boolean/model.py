from typing import override

from information_retrieval.text_parsing.helper import Operations
from information_retrieval.util.protocols import SearchModel, InvertedIndexProvider
from information_retrieval.models.boolean.abstract_syntax_tree import BoolModelAST


class BoolModel(SearchModel, InvertedIndexProvider):
  # The actual index. Word points to punch of IDs
  _inverted_index = None # type: dict[str, set[str]]

  # Set of document IDs It's just some kind of optimization
  _doc_ids = None # type: set[str]


  def __init__(self, documents: list[str] | dict[str, str], ids: list[str] | None = None):
    # Init properties
    self._inverted_index = {}
    self._doc_ids = set()

    super().__init__(documents, ids)


  # Override the method just to set the type of the returned tree
  @override
  def parse_query(self, query, warn=True, friendly_query=True, operator_to_fill=Operations.AND,  AST=BoolModelAST) -> BoolModelAST | None:
    return super().parse_query(query, warn, friendly_query, operator_to_fill, AST)


  # Search in the index
  # Either return the set of document IDs.
  @override
  def search(self, query, warn=True, friendly_query=True, operator_to_fill=Operations.AND) -> list[str]:
    # Parse the query and build the AST
    ast = self.parse_query(query, warn, friendly_query, operator_to_fill)

    if ast is None:
      return []

    return list(ast.evaluate(self._inverted_index, self._doc_ids))


  # Index the document
  @override
  def _index_document(self, id: str):
    self._doc_ids.add(id)
    # Loop over the tokens
    # Add them to the index
    # Token -> set of documents
    for token in self._docs[id]:
      # If it's not exists create the set
      if token not in self._inverted_index:
        self._inverted_index[token] = set([id])

      else:
        # Or just add :]
        self._inverted_index[token].add(id)


  @override
  def inverted_index(self):
    return self._inverted_index
