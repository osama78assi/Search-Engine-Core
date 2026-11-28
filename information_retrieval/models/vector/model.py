from queue import PriorityQueue

from information_retrieval.text_parsing.text_parser import TextParser
from information_retrieval.util.protocols import InvertedIndexProvider, DocumentsProvider
from information_retrieval.models.weighings.TF_IDF import TFIDF
from information_retrieval.models.vector.vector import Vector
from information_retrieval.models.vector.pair import Pair


# For later use. to support Query reformaing
# using Rocchio relevance feedback.
# It will decompose the formula into two sides
# Q0 and sum(The relevant document vector) / n1 - sum(non relevant document vector) /n2
# The second part will be called as Ri_Si for short
class FeedbackResult:
  # Beta
  BETA = 0.5 # type: float

  # Gamma
  GAMMA = 0.25 # type: float

  # It will store the reference to vecotr model which call it
  __vector_model = None # type: VectorModel

  # Store the inner preprocessed query
  __query = None # type: list[str]

  # Store the last documents result ids in a dict
  # we care only about the keys to prevent feedback for documents
  # that didn't match in the first place
  # NOTE: it will have values after search. To calculate Ri_Si
  __last_result = None # type: dict[str, bool]


  # This is the shared part in Rocchio formula
  # sum(The relevant document vector) / n1 - sum(non relevant document vector) /n2
  # NOTE: It will had values when calling feedback
  __Ri_Si = None # type: Vector

  # Just to store the search result
  __search_result = None # type: list[str] | list[list[str, float]]

  def __init__(self, vector_model: "VectorModel", query: list[str]):
    self.__query = query
    self.__vector_model = vector_model
    self.__last_result = {}
    self.__search_result = []


  # Setter method for last result
  def __set_last_result(self):
    last_result = {}

    for key in self.__search_result:
      document_id = None

      # When the search result had the weight
      if type(self.__search_result[0]) == list:
        document_id = key[0]
      else:
        document_id = key

      # Store the id
      last_result[document_id] = True

    self.__last_result = last_result


  # To calculate Ri - Si
  # It will receive the indexes for relevant and non relevant
  # NOTE: if the document id isn't in the last query result an error will be thrown
  def __calc_Ri_Si(self, relevant_ids: set[str] | None = None, irrelevant_ids: set[str] | None = None):
    if ((relevant_ids is not None) and type(relevant_ids) != set):
      raise TypeError("The relevant_ids should be a set")

    if ((irrelevant_ids is not None) and type(irrelevant_ids) != set):
      raise TypeError("The irrelevant_ids should be a set")

    # When both is None. Nothing will happen
    if relevant_ids == None == irrelevant_ids:
      return

    # When there is no search result then skip
    if len(self.__last_result) == 0:
      return

    # Build the base vector for sum part
    ri = Vector()

    # Build the base vector for sub part
    si = Vector()

    # When there is relevant documents
    if relevant_ids is not None:
      # Sum the relevant first
      for document_id in relevant_ids:
        # Check if the document exists in the last result before
        if document_id not in self.__last_result:
          raise Exception(f"The document with id `{document_id}` isn't in the last query matched documents")

        # Take the document vector from the model cache
        doc_vec = self.__vector_model.doc_vecs_cache()[document_id]

        # Make them share the same space
        ri = ri.merge_with_space_of(doc_vec) + doc_vec.merge_with_space_of(ri)

      # Multiply by BETA
      ri *= FeedbackResult.BETA

      # Divide the final vector by how many documents relevants
      ri /= len(relevant_ids)

    # Same for irrelevant documents but this time subtraction
    if irrelevant_ids is not None:
      # Subtract the irrelevant first
      for document_id in irrelevant_ids:
        # Check if the document exists in the last result before
        if document_id not in self.__last_result:
          raise Exception(f"The document with id `{document_id}` isn't in the last query matched documents")

        # Take the document vector from the model cache
        doc_vec = self.__vector_model.doc_vecs_cache()[document_id]

        # Make them share the same space
        si = si.merge_with_space_of(doc_vec) - doc_vec.merge_with_space_of(si)

      # Multiply by GAMMA
      si *= FeedbackResult.GAMMA

      # Divide the final vector by how many documents irrelevant
      si /= len(irrelevant_ids)

    # Don't remove the negative value now. they need to be removed after adding
    # This vector to the query vecotr and before finding the cosine similarity
    # With the documents
    self.__Ri_Si = (ri.merge_with_space_of(si) - si.merge_with_space_of(ri))


  # This is the function that will be called when you want to give
  # feedback about the results
  # The arguments are pretty much the same as search in the vector model
  def feedback(self, relevant_ids: set[str] | None = None, irrelevant_ids: set[str] | None = None, match_threshold: float = 0, return_weights: bool = False, limit: int | None = None, expand_query: bool = False) -> "FeedbackResult":
    # Recalculate the Ri_Si if possible. And if the user want
    # In inital query this will be skipped
    self.__calc_Ri_Si(relevant_ids, irrelevant_ids)

    # Get search results
    self.__search_result = self.__vector_model.search(self.__query, match_threshold=match_threshold, return_weights=return_weights, limit=limit, expand_query=expand_query, vector_to_add=None if self.__Ri_Si is None else self.__Ri_Si)

    # Store the last result
    self.__set_last_result()

    # Return same instance in case he want to give more feedbacks about it
    return self


  # As it's a result. the better for str to return the str of the inner search result
  def __str__(self):
    return str(self.__search_result)


  def __repr__(self):
    return str(self.__search_result)


  # Some getters
  def search_result(self) -> list[str] | list[list[str, float]]:
    return self.__search_result


  def last_result(self) -> dict[str, bool]:
    return self.__last_result


# Vector model implementation it much easier. It doesn't need an AST in the first place
# Secondly we already have the weighting class
class VectorModel(TFIDF, InvertedIndexProvider, DocumentsProvider):
  # We still need this to weight the terms in the document
  _docs = None  # type: dict[str, list[str]]

  # It's pretty much the same as previous one but the main benefit is it will reduce the count of duplicated
  # terms in order to make search faster.
  # NOTE: This WON'T be used to WEIGHT the terms. instead it will be used as the haystack to search on it
  _doc_sets = None # type: dict[str, list[str]]

  # It will just be used to calculate the IDF
  _inverted_index = None # type: dict[str, set[str]]

  __skip_calc_weights = None

  # Decomposition
  # We need this for preprocessing
  __text_parser = None # type: TextParser

  # To store the cached vector documents
  # It will store a map between document id and the vector of the document
  __doc_vecs_cache = None # type: dict[str, Vector]


  def __init__(self, documents: list[str] | dict[str, str], ids: list[str] | None = None):
    self._docs = {}

    self._doc_sets = {}

    self._inverted_index = {}

    self.__doc_vecs_cache = {}

    # Stop the calculation
    self.__skip_calc_weights = True

    self.__text_parser = TextParser()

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

    self.__skip_calc_weights = False

    # Calc the weights in one go
    self._recalc_weights()

    # Update the cached vectors in one go
    self.__update_cache()

  # Add document to the dict
  def add_document(self, id: str, document: str):
    if type(id) != str:
      raise ValueError("The ID must be a string")

    # Preprocess the document
    preprocessed = self.__text_parser.preprocess(document)

    # Skip if the text was empty
    # ex. 'The other', '', '   '...
    if len(preprocessed) == 0:
      print("Warning: an empty document (after prepreocessing) has been discarded")
      return

    self._docs[id] = preprocessed

    # Add the set of it
    self._doc_sets[id] = set(preprocessed)

    # Index the document
    self.__index_document(id)


  # The core method to search in using the vector model
  def search(self, query: str, match_threshold: float = 0, return_weights: bool = False, limit: int | None = None, expand_query: bool = False, vector_to_add: Vector | None = None) -> list[str] | list[list[str, float]]:
    # Check if query empty show a warning
    if query == "":
      print("Warning: empty query. Search skipped")
      return []

    if type(query) != str:
      raise TypeError("The query type must be a string")

    # When the vector that we want to add to the vector query is not None and not instance of Vector. Throw
    if (vector_to_add is not None) and type(vector_to_add) != Vector:
      raise TypeError("The vector_to_add must be of type vector.")

    # When the limit is zero then don't search
    if (limit is not None) and limit == 0:
      return []

    # When the limit is negative or float. Throw
    if (limit is not None) and limit < 0:
      raise ValueError("The limit can't be negative")


    if (limit is not None) and type(limit) != int:
      raise TypeError("The limit type must be integer")

    # It's pretty much similar to top-N heap sort algorithm
    result = PriorityQueue()

    # To know how many elements in the min heap
    ele_counts = 0

    # Prepare the query
    preprocessed_q = self.__text_parser.preprocess(query)

    # Loop over the set of the documents
    for document_id in self._doc_sets:
      # Build the query vector. The weights of the term will be taken based on the document
      query_vector = Vector(document_id, preprocessed_q, self._weight_index)

      # When the user want to add a vector to the query
      if (vector_to_add is not None):
        # Reshape the query vector to the same space of the given vector
        # Then add it
        query_vector = (query_vector.merge_with_space_of(vector_to_add) + vector_to_add.merge_with_space_of(query_vector))

        # Remove the negative values
        query_vector.clip_negative()

      # Check the document vector from the cache
      document_vector = self.__doc_vecs_cache[document_id]
      # document_vector = Vector(document_id, self._doc_sets[document_id], self._weight_index, False)

      # Run cosine similarity
      # If expanded then expand before calculating similarity
      cos = document_vector.sim(query_vector if not expand_query else query_vector.expand())

      if cos > match_threshold:
        # Define the pair
        curr_pair = Pair(document_id, cos)

        # Pop the minimum element from the heap in case the limit hit
        if (limit is not None) and (ele_counts == limit):
          # When the element is less than the smallest one. Then skip
          if result.queue[0] < curr_pair:
            # Remove the smallest and add this one
            result.get()
            result.put(curr_pair)

        # When there is no limit. Then add normally
        else:
          # Add the pair of document_id and score in the min-heap
          result.put(curr_pair)
          ele_counts += 1


    # When the result is empty but query is not of course
    if len(result.queue) == 0:
      print("Warning: The query is either consist of stop words. Or the terms in the query are repeated in every document so it considered as stop word")

    if not return_weights:
      result = sorted(result.queue, reverse=True)
      result = [pair.parse(keep_second=False) for pair in result]
      return result

    # Retrun the matched result
    return sorted(
      (pair.parse(keep_second=True) for pair in result.queue),
      key=lambda pair: pair[1],
      reverse=True
    )


  # This will return a feedback result not a normal result
  def feedback_search(self, query: str, match_threshold: float = 0, return_weights: bool = False, limit: int | None = None, expand_query: bool = False):
    # Create instance of FeedbackResult
    feedback_result = FeedbackResult(self, query)

    return feedback_result.feedback(match_threshold=match_threshold, return_weights=return_weights, limit=limit, expand_query=expand_query)

  # This method is used from my for testing. It might come in handy
  # It will build the query vector and take weights from the given document
  def parse_query_based_on(self, query: str, document_id: str) -> Vector:
    preprocessed_q = self.__text_parser.preprocess(query)

    return Vector(document_id, preprocessed_q, self._weight_index)


  # Call the expand from TextParser
  def expand_query(self, query: str, preprocess=False) -> str:
    return self.__text_parser.expand(query, preprocess)

  # Getter for documents
  def documents(self):
    return self._docs


  def __update_cache(self):
    # Loop over the doc_sets
    for document_id in self._doc_sets:
      # Build the query vector. The weights of the term will be taken based on the document
      # Update the cache at that document
      self.__doc_vecs_cache[document_id] = Vector(document_id, self._doc_sets[document_id], self._weight_index, False)


  # Index the document
  def __index_document(self, id: str):
    # Loop over the tokens
    # Add them to the index
    # Token -> set of documents
    for token in self._docs[id]:
      # When weighing is TF_IDF then use its features
      self._check_term_doc(token, id)

      # If it's not exists create the set
      if token not in self._inverted_index:
        self._inverted_index[token] = set([id])
      else:
        # Or just add :]
        self._inverted_index[token].add(id)

    # When finish recalculate the weightings in case you use TF_IDF
    if not self.__skip_calc_weights:
      self._recalc_weights()
      self.__update_cache()


  # Getters
  def doc_vecs_cache(self) -> dict[str, Vector]:
    return self.__doc_vecs_cache

  def inverted_index(self) -> dict[str, set[str]]:
    return self._inverted_index
