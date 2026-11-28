from typing import override

from information_retrieval.text_parsing.abstract_syntax_tree import AbstractSyntaxTree, TokenNode
from information_retrieval.text_parsing.helper import Operations
from information_retrieval.util.protocols import Evaluatable


# AST made specifically for boolean model
class BoolModelAST(AbstractSyntaxTree, Evaluatable):
  # The parent method for evaluation
  @override
  def evaluate(self, inverted_index: dict[str, set[str]], doc_ids: set[str], weights_index:None = None) -> set[str]:
    # When the query is empty or consists of stop words
    if self.root() is None:
      return []

    # Evaluate from the root token
    is_negated, result = self.__evaluate(inverted_index, doc_ids, self.root())

    # In some cases the negated state may reaches here
    # 'NOT Osama', 'NOT (Ali OR Osama)' so just handle it
    if is_negated:
      return self.__evaluate_NOT(doc_ids, result)

    # Otherwise return
    return result


  # Recursive function to evaluate the tree
  def __evaluate(self, inverted_index: dict[str, set[str]], doc_ids: set[str], node: TokenNode) -> tuple[bool, set[str]]:
    # Base case. The TokenNode has an operand
    if (node.operator) is None:
      return node.is_negated, self.__evaluate_operand(node.token, inverted_index)

    # Otherwise it's 100% an operator
    # While finding a node that doesn't have right or left is impossible because the tree building
    # Was very smooth but in case happened it won't cause any problem to avoid maximum stack limit exceeded

    # Evaluate the left side
    left_side = set() # set[str]
    is_left_negated = False

    if node.left_node is not None:
      is_left_negated, left_side = self.__evaluate(inverted_index, doc_ids, node.left_node)

    # Evaluate the right side
    right_side = set() # set[str]
    is_right_negated = False

    if node.right_node is not None:
      is_right_negated, right_side = self.__evaluate(inverted_index, doc_ids, node.right_node)

    # Now as the current is an operator
    # There is only one optimization step is where we handled the 'AND'
    # For that it might move the NOT outside
    # So if there is NOT here in this token (careful it happen with parentheses) then take XOR
    # 'Osama AND NOT (NOT Ali AND NOT Ahmad)' it will be 'Osama AND NOT NOT (Ali AND Ahmad)'
    # While in this 'Osama AND NOT (Ahmad OR Ali)' it will be the set where 'Osama' match diffirence the set where Ahmad Or Ali match
    is_negated, result = self.__evaluate_operator(doc_ids, node.operator, left_side, is_left_negated, right_side, is_right_negated)

    # Return to the previous evaluator
    return is_negated ^ node.is_negated, result


  # Implement the evaluate_operand. Simply access the index
  def __evaluate_operand(self, operand: str, inverted_index: dict[str, set[str]]) -> set[str]:
    # Just access the index here it's very simple
    return inverted_index.get(operand, set())


  # Implement the evaluate operator
  def  __evaluate_operator(self, doc_ids: set[str], operator: Operations, left_set: set[str], is_left_negated: bool, right_set: set[str], is_right_negated: bool) -> tuple[bool, set[str]]:
    result = None # type: set[str]

    if operator == Operations.AND:
      # When both are negated return both and negated. Meaning find all documents that contains one of them at least
      # 'NOT Osama AND NOT Ali' is the same as 'NOT (Ali OR Osama)'
      if is_left_negated and is_right_negated:
        return True, self.__evaluate_OR(left_set, right_set)

      # When normal case
      result = self.__evaluate_AND(left_set, right_set)

      # When some set is negated take the difference from result with it
      if is_left_negated:
        return False, self.__evaluate_NOT(result, left_set)

      if is_right_negated:
        return False, self.__evaluate_NOT(result, right_set)

      return False, result


    if operator == Operations.OR:
      result = self.__evaluate_OR(left_set, right_set)

      # When both are negated. (NOT Osama OR NOT Ali)
      if is_left_negated and is_right_negated:
        # we need those documents which doesn't contain first set
        not_left = self.__evaluate_NOT(doc_ids, left_set)

        # we need those documents which doesn't contain second set
        not_right = self.__evaluate_NOT(doc_ids, right_set)

        # Return the union of them
        return False, self.__evaluate_OR(not_left, not_right)

      # When one is negated
      if is_left_negated:
        return False, self.__evaluate_OR(right_set, self.__evaluate_NOT(left_set))

      if is_right_negated:
        return False, self.__evaluate_OR(left_set, self.__evaluate_NOT(right_set))

      return False, self.__evaluate_OR(left_set, right_set)


  # Dedicated method to evaluate AND expressions
  def __evaluate_AND(self, left_set: set[str], right_set: set[str]) -> set[str]:
    return left_set.intersection(right_set)


  # Dedicated method to evaluate OR expressions
  def __evaluate_OR(self, left_set: set[str], right_set: set[str]) -> set[str]:
    return left_set.union(right_set)


  # Dedicated method to evalaute NOT
  def __evaluate_NOT(self, in_hand: set[str], negated_set: set[str]) -> set[str]:
    return in_hand.difference(negated_set)
