from typing import override
from math import pow
from operator import itemgetter

from information_retrieval.text_parsing.abstract_syntax_tree import AbstractSyntaxTree, TokenNode
from information_retrieval.text_parsing.helper import Operations
from information_retrieval.util.protocols import Evaluatable
from information_retrieval.models.extended_boolean.model import WeightingMethods


# The tree for Extended boolean model has a huge differences between the boolean model tree
# but it's an AST in the end
class ExtendedBoolModelAST(Evaluatable, AbstractSyntaxTree):
  # The default P value
  __P = 2

  # specify the weighting method
  __weighting_method = WeightingMethods.BOOLEAN # type: WeightingMethods

  # The parent method for evaluation
  @override
  def evaluate(self, index: dict[str, set[str]], doc_ids: set[str], weights_index: dict[tuple[str, str], float] = None) -> list[str]:
    # When the query is empty or consist of stop words
    if self.root() is None:
      return []

    # Call the inner evaluate function
    term_counts, weights = self.__evaluate(index, doc_ids, self.root(), weights_index=weights_index)

    # When the returned term_counts is larger than 1 that means the operation is not fully completed
    if term_counts > 1:
      weights = self.__evaluate_operataor(self.root().operator, term_counts, weights)

    # Sort based on the weight
    sorted_result = list(map(lambda item: item[0], sorted(weights.items(), key=itemgetter(1), reverse=True)))

    return sorted_result


  # Same as before but this gives the user more flexbility
  # First it allows you to see the weights
  # Second it accepts the weighting index
  @override
  def evaluate_adjusted(self, index: dict[str, set[str]], doc_ids: set[str], weights_index: dict[tuple[str, str], float], return_weights=False) -> list[tuple[str, float]]:
    # When the query is empty or consist of stop words
    if self.root() is None:
      return []

    # Call the inner evaluate function
    term_counts, weights = self.__evaluate(index, doc_ids, self.root(), weights_index=weights_index)

    # When the returned term_counts is larger than 1 that means the operation is not fully completed
    if term_counts > 1:
      weights = self.__evaluate_operataor(self.root().operator, term_counts, weights)

      # When the node is negated. Well negate :)
      if self.root().is_negated:
        weights = self.__evaluate_NOT(doc_ids, weights, None)

    # Sort based on the weight
    sorted_result = sorted(weights.items(), key=itemgetter(1), reverse=True)

    if return_weights:
      return sorted_result

    return list(map(lambda item: item[0], sorted_result))


  # Some Setters
  def set_p(self, p):
    self.__P = p


  def set_weighting_method(self, weighting_method: WeightingMethods):
    self.__weighting_method = weighting_method


  # Some getters
  def p(self) -> int:
    return self.__P


  def weighting_method(self) -> WeightingMethods:
    return self.__weighting_method


  # This method will pick the appropriate weightings
  def __weight_of(self, term: str, document_id: str, weights_index: dict[str, float]) -> int | float:
    # When the weighting method. Then it will return 1
    # For not existing the normal value will be 0 wheather it's weighted or not
    # Meaning this method won't be called except if the term exists in the document
    if self.__weighting_method == WeightingMethods.BOOLEAN:
      return 1

    if self.__weighting_method == WeightingMethods.TF_IDF:
      return weights_index[(term, document_id)]

    raise ValueError(f"Unrecognized weighting method {self.__weighting_method}")


  # Recursive function to evaluate the tree
  # The dict here will either points to a weight meaning the document has specific weight
  # Or it will point to multiple weights meaning there is a missing operation
  def __evaluate(self, index: dict[str, set[tuple[int, str]]], doc_ids: set[str], node: TokenNode, parent_operator: None | TokenNode = None, weights_index: dict[tuple[str, str], float] = None) -> tuple[int, dict[str, float | list[float]]]:
    # Base case. When the token is an operand
    if node.operator is None:
      # Evaluate. This has only one term
      return 1, self.__evaluate_operand(node.token, node.is_negated, parent_operator, index, doc_ids, weights_index)

    # Parse the left first
    left_term_counts, left_weights = self.__evaluate(index, doc_ids, node.left_node, node.operator, weights_index)

    # Parse the right one too
    right_term_counts, right_weights = self.__evaluate(index, doc_ids, node.right_node, node.operator, weights_index)

    # When the left operator is not the same as current operator. Finish the left operation before contiuning in the code
    # Note that the left could be completed already in case it was parentheses expression. We need to avoid this case
    if (node.left_node.open_parenthes is None) and (node.left_node.operator is not None) and node.left_node.operator != node.operator:
      # The result term_counts is now 1
      left_term_counts, left_weights = 1, self.__evaluate_operataor(node.left_node.operator, left_term_counts, left_weights)

      # Now you need to scale the values. In case you got AND and current is OR for example
      # You need to make every term in the AND weights be (term)^p.
      self.__tune_scalars(left_weights, node.operator)


    # Same thing for the right node
    if (node.right_node.open_parenthes is None) and (node.right_node.operator is not None) and node.right_node.operator != node.operator:
      right_term_counts, right_weights = 1, self.__evaluate_operataor(node.right_node.operator, right_term_counts, right_weights)

      # Same thing here
      self.__tune_scalars(right_weights, node.operator)

    # Fill the missisng weights before passing them
    # And let it know what is the operator in hand to be able to tune it
    self.__fill_missing_weights(left_weights, left_term_counts, right_weights, right_term_counts, node.operator)

    # General case. Merge weights first for both left and right
    # The operation here is only merging the numerator nothing more nothing less
    term_counts, weights = left_term_counts + right_term_counts, self.__merge_numerator(node.operator, left_weights, right_weights)

    # If the token has an open parenthes then it must be completed before return
    # When the parent operator is None that means the expression is all about parentheses
    # (Word Operator Word...)
    if (node.open_parenthes is not None) and (parent_operator is not None):
      # Pass the total coming terms count from left and right
      # After completing the operation it will be one term. Then it either passed to different operator
      # Or returned to the user as the entire query
      term_counts, weights = 1, self.__evaluate_operataor(node.operator, term_counts, weights)

      # In case negated calculate that
      if node.is_negated:
        # You need to be careful here. As NOT will tune based on the operator. But here the owner isn't this operator
        # it's the parent
        # Something like `Word1 OR NOT ( Word2 AND Word3 )` you see you need to pass the OR not the AND :3
        weights = self.__evaluate_NOT(doc_ids, weights, parent_operator)

      # The weights should be tuned according to the parent operator here
      # Something like `Word1 Operator (Expression)` the expression should be either expression^p or (1-expression)^p
      # But this should run when there is no negation. Because if there. The negation will handle it
      else: self.__tune_scalars(weights, parent_operator)
    # Return the final result to the previous caller
    # That will delegate the complete operation to the previous caller in case not finished here
    # That will make the general formula for AND, OR possible when there is many terms with same operator consecutively
    return term_counts, weights


  # Implement the evaluate_operand.
  # It returns the main data structure here. {doc_id1: weight, doc_id2: weight}
  # Based on the parent operator received you will parse the weight
  def __evaluate_operand(self, operand: str, is_negated: bool, operator: Operations, index: dict[str, set[str]], doc_ids: set[str], weights_index: dict[tuple[str, str], float]) -> dict[str, float]:
    # Access the index and take document IDs
    matched_docs = index.get(operand, set())

    # The result is normal index where the key are the document id and the value is the weight
    doc_weights = {} # type: dict[str, float]

    for doc_id in matched_docs:
      # Tune the weight dirctly based on the given operator
      # Either find (1)^p or (1-1)^P
      # in case there was no passed operator take 1 (or weight in case weighted)
      # There is a small case here. If the operand is negated we don't need to apply the __tune_scalar as
      # The __evaluate_NOT  will handle that
      weight = self.__weight_of(operand, doc_id, weights_index)
      if not is_negated:
        doc_weights[doc_id] = self.__tune_scalar(weight, operator) if (operator is not None) else weight
      else:
        doc_weights[doc_id] = weight


    # When it's negated you need to evaluate that
    if is_negated:
      # The negation will be corresponding to the operator. in case the operator is None then it will be only 1 - score
      # Otherwise it will be __tune_scalar(1 - score) and that will respect the operator too
      doc_weights = self.__evaluate_NOT(doc_ids, doc_weights, operator)

    return doc_weights


  # This method will merge the given two weight dictionaries
  # And fill the missing with weight 0 and scale it based on the given operator
  def __fill_missing_weights(self, left_weights: dict[str, float], left_term_counts: int, right_weights: dict[str, float], right_term_counts: int, operator: Operations) -> tuple[dict[str, float]]:
    # Every weight dictionary represent a document and its weight according to unknown term
    # But the most important part is known here. if the document is shared between them that means they have both terms
    # Otherwise it's not
    for doc_id in left_weights:
      # If the document id isn't in the right weights then it's weight is zero there
      if doc_id not in right_weights:
        # The right weights is missing terms as many as he have. For example as a left I have 2 terms
        # And the right have one term. I couldn't find the current term in the right then he is missing one term in that document
        # Because he matched the documents against one term
        right_weights[doc_id] = right_term_counts * self.__tune_scalar(0, operator)

    # Same for the other side :]
    for doc_id in right_weights:
      if doc_id not in left_weights:
        left_weights[doc_id] = left_term_counts * self.__tune_scalar(0, operator)

    return left_weights, right_weights


  # Dedicated method to evaluate the operator expressions. This must be called when you need
  # to pass the result to another operator (from OR to AND or the other way around). or when the entire
  # expression is all about
  # NOTE: The passed weights must be coming from __merge_numerator
  # as the weights that get passed here are just the multiple numerator fractions
  # (they just need sum operation) without the power 1/p
  def __evaluate_operataor(self, operator: Operations, terms_count: int, weights: dict[str, float]) -> dict[str, float]:
    # Update the weights and return the dict. It's by reference but returns here make it
    # More readable
    for key in weights:
      # The value is already the numerator here
      weights[key] = self.__core_operation(operator, terms_count, weights[key])

    # Return the weight after filtering
    return self.__filter_empty(weights)


  # Function to scale weights basesd on the operator
  # It will find the appropirate value of the term X in the numerator
  def __tune_scalar(self, scalar: float, operator: Operations):
    if operator == Operations.OR:
      return pow(scalar, self.__P)
    if operator == Operations.AND:
      return pow(1 - scalar, self.__P)

    raise ValueError(f"Unrecognized operator detected: {operator}")


  # Same as previous one but to update collection of scalars
  # If you have weights as a result from completing an operator and before passing it to another
  # operator you should call this
  def __tune_scalars(self, scalars: dict[str, float], operator: Operations) -> dict[str, float]:
    # Again update the reference but return same reference
    for key in scalars:
      scalars[key] = self.__tune_scalar(scalars[key], operator)

    return scalars

  # This will do a portion of the operator formula which only small part
  # If meaning it will sum the terms because every item in the left_hand_weights or right one
  # is either one or more from this form (x)^p for OR. (1-x)^P for AND
  # NOTE: The passed weigths must be tuned and filled from the missing parts to make this operational
  def __merge_numerator(self, operator: Operations, left_hand_weights: dict[str, float], right_hand_weights: dict[str, float]) -> dict[str, float]:
    tuned_weights = {}

    # Both will have the same keys but different values
    for key in right_hand_weights:
      tuned_weights[key] = right_hand_weights[key] + left_hand_weights[key]

    # Return the final tuned weights
    return tuned_weights


  # When the query for example (Word1 AND NOT Word2) the final operation could have some documents with 0 weights.
  # We need to filter them. Again this affect the reference but make it return makes the code more readable
  def __filter_empty(self, weights: dict[str, float]) -> dict[str, float]:
    to_del = set()

    for key in weights:
      if weights[key] == 0:
        to_del.add(key)

    for key in to_del:
      del weights[key]

    return weights


  # The core operation. The fully formula. You need to pass the numerator to it
  def __core_operation(self, operator: Operations, terms_count: int, numerator: float):
    if operator == Operations.AND:
      return 1.0 - pow((numerator / terms_count), (1 / self.__P))

    if operator == Operations.OR:
      return pow((numerator / terms_count), (1 / self.__P))

    raise ValueError(f"Unrecognized operator detected: {operator}")


  # Dedicated method to evalaute NOT
  # In extended boolean it's all about similarity. Meaning here we need to scan the entire index
  def __evaluate_NOT(self, doc_ids: set[str], negated_doc_weights: dict[str, float], operator: Operations | None) -> dict[str, float]:
    # The new doc weights
    doc_weights = {} # type: dict[str, float]

    # Now the weights that are in given weights will get 1 - it's value. Otherwise 1
    for doc_id in doc_ids:
      if doc_id in negated_doc_weights:
        # Only add it when it don't get weight 0
        # For example NOT (Word1 AND Word2) documents that have
        # Word1 alone or Word2 alone must be included with small weight of course
        complement = (1 - negated_doc_weights[doc_id])
        if complement != 0:
          # doc_weights[doc_id] = complement
          doc_weights[doc_id] = self.__tune_scalar(complement, operator) if operator is not None else complement
      else:
        # In case it was an operator involved with operand dirctly you need to make sure
        # To resepect the operator evaluation process. for that we need to tune to preserve
        # The wights. For example 1 in AND operation means document is missing the term
        # While in OR it means it has the term. That in case the term isn't shared
        # But be careful from this case `Word1` :3
        doc_weights[doc_id] = self.__tune_scalar(1, operator) if operator is not None else 1

    return doc_weights
