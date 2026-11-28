from io import UnsupportedOperation
from math import sqrt
from functools import reduce
from nltk.corpus import wordnet
from nltk import download as nltk_download

from information_retrieval.text_parsing.text_parser import TextParser


# It's a special class of vector to serve the requirements
# I will add expandable here for later use in the next part
class Vector:
  # The postion of the terms in the vector. Something like lookup table
  # This will only be used in order to maintain the space transformation. don't use it for other purposes
  # But it's same as axes like axis of term 'word' is at index 3 in the vecotr
  lookup_table = None # type: dict[str, int]

  # The actual vector. It's a list in the end
  vector = None # type: list[float]


  # The document terms might be a query. or a document
  # But the weight index must be your inverted index
  def __init__(self, document_id: str | None = None, document_terms: list[str] | set[str] | None=None, weight_index: dict[tuple[str, str], float] | None = None, fill_missing_weight=True):
    self.lookup_table = {}
    self.vector = []

    # If document id is given but not weight index. or the other way around. Throw an error
    if (document_id is None) ^ (weight_index is None):
      raise ValueError("Can't build vector. Either weight index is missing or document id")

    if (document_terms is not None):
      i = 0
      # Loop over the document_terms
      for term in document_terms:
        # Store the term with the index of it
        self.lookup_table[term] = i

        # Increase the index by one
        i += 1

        # Store the actual weight for T-axis
        # If he wants to fill the missing weight fill it by 0
        # This will be used when the query terms are not existed in the document
        weight = weight_index.get((term, document_id), -1)
        if weight == -1:
          if fill_missing_weight:
            weight = 0
          else:
            raise Exception(f"The term {term} doesn't have a weight in the index for the document with id {document_id}")

        self.vector.append(weight)


  # A method to make the query in the same space of the document
  # It's immutable meaning it won't affect the query by reference
  def transform_space(self, destination_vec: "Vector") -> "Vector":
    # Immutable
    new_vec = Vector()

    # Loop over the given vector lookup table
    for term in destination_vec.lookup_table:
      # If the term is exsits
      if term in self.lookup_table:
        # Same the term
        new_vec.lookup_table[term] = self.lookup_table[term]

        # Save the weight. as this term is exsits you will take the current weight
        new_vec.vector.append(self.vector[self.lookup_table[term]])

      # In case not exists. Set the weight of this is zero
      else:
        new_vec.vector.append(0)

    # Return the new vector
    return new_vec


  # When we want to perform vector addition, subtraction, multiplication or division
  # We need to make sure both vectors live in the same space
  # For that we need a merge space function. That will replace the missing axis (term) with 0
  # In case they share the same space then nothing will happen (same space not dimension counts)
  # This one will affect the reference
  # NOTE: It's not like transform space at all. becasue that one remove the unshared
  # axis (term) if not exists in the destination vector space
  def merge_with_space_of(self, vector: "Vector") -> "Vector":
    # Loop over the terms in the given vector
    for term in vector.lookup_table:
      # If we have the term skip. otherwise add it with weight 0
      if term not in self.lookup_table:
        self.__add_axis(term, len(self), 0)

    return self


  # Expand the query from WordNet corpus
  def expand(self) -> "Vector":
    # Install wordnet if not exists
    nltk_download('wordnet', quiet=True)

    # The idea is simple. I will reconstruct the vector
    # But in a new instance I will not affect this one
    vec = Vector()

    # The term might produce more terms. It's better to keep the counter here
    i = 0

    for term in self.lookup_table:
      # Add this new term
      vec.__add_axis(term, i, self[self.lookup_table[term]])

      # Increament the index
      i += 1

      # Check more terms in WordNet
      for synset in wordnet.synsets(term):
        # Check all terms
        for eq_term in synset.lemma_names():
          # If the term is exists skip. Otherwise add it
          if eq_term not in self.lookup_table:
            # It might have _ instead of space
            for t in eq_term.split("_"):
              # Add it with the same weight as the original term. It it's not empty
              # After preprocessing
              preprocessed_t = TextParser.preprocess_text(t)
              if len(preprocessed_t) > 0:
                # Add it with the same weight as the original term
                vec.__add_axis(preprocessed_t[0], i, self[self.lookup_table[term]])

                # Increament the counter
                i += 1

    # Return the new expanded query vector
    return vec


  # This function will be used to construct the vector from another one
  # Or add a new axis with value for it
  # It will be very handy when expanding the query
  def __add_axis(self, term: str, index: int, weight: float):
    # Add the term first
    self.lookup_table[term] = index

    # Take the weight from the current vector
    self.vector.append(weight)


  # the numerator of cosine similarity function
  def __sum_of_mul(self, vec2: "Vector") -> float:
    # Check if both have the same dimentions
    # it's NOT living in the same space
    # This might be naive a little bit. Because it doesn't check the space but dimension counts
    if self.dimension_counts() != vec2.dimension_counts():
      raise Exception("The vectors don't have the same dimension counts")

    # Loop over them. multiple and sum
    total = 0
    for i in range(len(self)):
      total += (self[i] * vec2[i])

    return total


  # The cosine similarity method
  # It will be used between document and query
  # doc_vec.sim(query_vec) -> floating value
  def sim(self, q_vector: "Vector") -> float:
    # Transform the query first
    transformed_query = q_vector.transform_space(self)

    denumerator = (self.magnitude() * transformed_query.magnitude())

    if denumerator == 0:
      return 0

    # Calculate the formula
    return self.__sum_of_mul(transformed_query) / denumerator


  # Sometimes you need to remove the negative values and replace them with 0
  # in case of feedback algorithm that might happen
  def clip_negative(self):
    for i in range(len(self)):
      self[i] = max(0, self[i])


  # Getters
  def dimension_counts(self) -> int:
    return len(self)


  def magnitude(self) -> float:
    return sqrt(reduce(lambda acc, curr: acc + (curr * curr), self.vector, 0))


  # Operator overloading
  # NOTE: All of mul, add and div. if the other is a vector then
  # they must have the same space

  # Element wise multiplication
  # This if the user made vector * other
  # Simply x*x, y*y, z*z
  def __mul__(self, other):
    if type(other) == Vector and len(self) != len(other):
      raise ValueError("Can't perform multiplication. Two vectors are not in the same space")

    if type(other) in [int, float]:
      for term in self.lookup_table:
        # Take the index of the term (the axis in another word)
        self[self.lookup_table[term]] *= other

      return self

    if type(other) == Vector:
      term = None # type: str
      try:
        for term in self.lookup_table:
          # NOTE: They both must have the SAME space
          self[self.lookup_table[term]] *= other[self.lookup_table[term]]
      except KeyError as e:
        raise TypeError(f"the other vector doesn't have the term {term}. what about merging the space before performing this operation ?")

      return self

    raise UnsupportedOperation(f"The multiplication of vector with type {type(other)} is not supported")


  # When lefthand doesn't support *
  def __rmul__(self, other):
    return self.__mul__(other)


  # Support *=
  def __imul__(self, other):
    return self.__mul__(other)


  # Same for division. only / as I won't support //
  def __truediv__(self, other):
    if type(other) == Vector and len(self) != len(other):
      raise ValueError("Can't perform division. Two vectors are not in the same space")

    if type(other) in [int, float]:
      for term in self.lookup_table:
        # Take the index of the term (the axis in another word)
        self[self.lookup_table[term]] /= other

      return self

    if type(other) == Vector:
      term = None # type: str
      try:
        for term in self.lookup_table:
          # NOTE: They both must have the SAME space
          self[self.lookup_table[term]] /= other[self.lookup_table[term]]
      except KeyError as e:
        raise TypeError(f"the other vector doesn't have the term {term}. what about merging the space before performing this operation ?")

      return self

    raise UnsupportedOperation(f"The division of vector with type {type(other)} is not supported")


  # When lefthand doesn't support /
  def __rtruediv__(self, other):
    return self.__truediv__(other)


  # Support /=
  def __itruediv__(self, other):
    return self.__truediv__(other)


  # Same for sum
  def __add__(self, other):
    if type(other) == Vector and len(self) != len(other):
      raise ValueError("Can't perform summation. Two vectors are not in the same space")

    if type(other) in [int, float]:
      for term in self.lookup_table:
        # Take the index of the term (the axis in another word)
        self[self.lookup_table[term]] += other

      return self

    if type(other) == Vector:
      term = None # type: str
      try:
        for term in self.lookup_table:
          # NOTE: They both must have the SAME space
          self[self.lookup_table[term]] += other[self.lookup_table[term]]
      except KeyError as e:
        raise TypeError(f"the other vector doesn't have the term {term}. what about merging the space before performing this operation ?")

      return self

    raise UnsupportedOperation(f"The summation of vector with type {type(other)} is not supported")


  # When the left hand doesn't support +
  def __radd__(self, other):
    return self.__add__(other)


  # Support +=
  def __iadd__(self, other):
    return self.__add__(other)


  # Same for subtract
  def __sub__(self, other):
    if type(other) == Vector and len(self) != len(other):
      raise ValueError("Can't perform subtraction. Two vectors are not in the same space")

    if type(other) in [int, float]:
      for term in self.lookup_table:
        # Take the index of the term (the axis in another word)
        self[self.lookup_table[term]] -= other

      return self

    if type(other) == Vector:
      term = None # type: str
      try:
        for term in self.lookup_table:
          # NOTE: They both must have the SAME space
          self[self.lookup_table[term]] -= other[self.lookup_table[term]]
      except KeyError as e:
        raise TypeError(f"the other vector doesn't have the term {term}. what about merging the space before performing this operation ?")

      return self

    raise UnsupportedOperation(f"The subtraction of vector with type {type(other)} is not supported")


  # When the left hand doesn't support -
  def __rsub__(self, other):
    return self.__sub__(other)


  # Support -=
  def __isub__(self, other):
    return self.__sub__(other)


  def __len__(self):
    return len(self.vector)


  # This will support either get the value of the axis (which is the term)
  # Or the index which is error prone
  def __getitem__(self, key: str | int):
    if type(key) == int and not (-len(self) <= key < len(self)):
      raise IndexError(f"Index {key} out of range")

    # Support slicing in get
    if type(key) in [slice, int]:
      return self.vector[key]

    if type(key) == str and key in self.lookup_table:
      return self.vector[self.lookup_table[key]]

    if type(key) == str and key not in self.lookup_table:
      return 0

    raise TypeError("The type of the key isn't supported")


  def __setitem__(self, key, val):
    if type(key) == int and (-len(self) <= key < len(self)) and type(val) in [int, float, slice]:
      self.vector[key] = float(val)
      return

    # When update by axis
    if type(key) == str and type(val) in [int, float]:
      # When the axis isn't existed
      if key not in self.lookup_table:
        self.vector.append(float(val))
        self.lookup_table[key] = (len(self) - 1)
      else:
        self.vector[self.lookup_table[key]] = val

      return

    if type(key) == slice:
      raise TypeError("Slicing isn't supported in the vecotr")

    elif type(val) not in [int, float]:
      raise ValueError("The value type isn't supported. Only int and float")

    elif not (-len(self) <= key < len(self)):
      raise IndexError(f"Index {key} out of range")

    raise TypeError("The type of the key isn't supported")


  def __str__(self) -> str:
    return str(self.vector)


  def __repr__(self) -> str:
    return self.__str__()
