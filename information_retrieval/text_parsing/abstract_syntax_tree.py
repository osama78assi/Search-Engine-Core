from math import log2
from copy import deepcopy

from information_retrieval.text_parsing.helper import Operations


# Node to reprsent the parsed search token
class TokenNode:
  # The internal token
  token = None # type: str

  # The supported operation. In case it was an operataion
  operator = None # type: Operations | None

  # Pointer to right node
  right_node = None # type: TokenNode | None

  # Pointer to left node
  left_node = None # type: TokenNode | None

  # If the token should be negative. NOT operation
  # Unary operators should be kept inside the token
  is_negated = None # type: bool

  # For representational purposes only
  open_parenthes = None
  closed_parenthes = None

  def __init__(self, token: str, operator: Operations, right_node: "TokenNode | None" = None, left_node: "TokenNode  | None"= None, is_negated: bool = False, open_parenthes = None, closed_parenthes = None):
    self.token = token
    self.operator = operator
    self.right_node = right_node
    self.left_node = left_node
    self.is_negated = is_negated
    self.open_parenthes = open_parenthes
    self.closed_parenthes = closed_parenthes


  # It will prove useful for later :)
  @staticmethod
  def copy(node: 'TokenNode') -> 'TokenNode':
    if not isinstance(node, TokenNode):
      raise ValueError('The passed node isn\'t of type TokenNode')

    return deepcopy(node)


  def __str__(self):
    return f'(token: {self.token}, Parenthes{'es' if self.open_parenthes is not None and self.closed_parenthes is not None else ''}: {f'\'{self.open_parenthes}\'' if self.open_parenthes is not None else ""}{f'\'{self.closed_parenthes}\'' if self.closed_parenthes is not None else ""}, operator: {self.operator.name if self.operator is not None else 'Empty'}, left node: {"<Node>" if self.left_node is not None else "Empty"}, right node: {"<Node>" if self.right_node is not None else "Empty"}, negated: {self.is_negated})'


# Tree to represent the parsed query
# I implemented in a way to parse any boolean query and respecting the parentheses.
# With supported operations Which is AND, OR, NOT currently and it's easy to add more in the future
# It's nearly like any expression parsing in compilers " I hope to :) " but I handle the search query parsing specifically where
# some tokens might reshape the tree enitrely.
# I used recursion and indirect recursion to build the tree
# NOTE: The abstract syntax tree is just a name helps you understand how you have to traverse it. But internally it's just a binary tree :3
# TODO: The tree builder is now at Inverted Index but it must be at dedicated class called ExpressionParser and any search model will inherit from that class
# to be able to parse the queries
class AbstractSyntaxTree:
  # Root token to start with
  __root = None # type: TokenNode | None
  __height = None # type: float
  __nodes_count = None # type: int


  def __init__(self, root_node: TokenNode | None):
    self.__root = root_node

    # Get the nodes count
    self.__nodes_count = self.__count_nodes()

    # Get the estimated height
    self.__height = log2(self.__nodes_count)


  # To count the nodes
  def __count_nodes(self) -> int:
    return self.__traversal(self.__root)


  # Recursive traversal to count
  def __traversal(self, node: TokenNode) -> int:
    # Base case no nodes left
    if node.left_node is None and node.right_node is None:
      return 1

    # Start the counter by one representing the current node
    count = 1

    if node.left_node is not None:
      count += self.__traversal(node.left_node)

    if node.right_node is not None:
      count += self.__traversal(node.right_node)

    return count


  def pretty_print(self, node: None | TokenNode = None, indent=0, position=0) -> None:
    node_to_print = node if  node is not None else self.__root

    # Print \n
    # Print the indentation
    print(indent * '  ' + ("Right: " if position == 1 else "Left: " if position == - 1 else ""), end='')
    # Print the node
    print(node_to_print, end='')
    print()

    # Search for the left node
    if node_to_print is not None and node_to_print.left_node is not None:
      self.pretty_print(node_to_print.left_node, indent + 2, -1) # Position -1 means left

    # Search for the right node
    if node_to_print is not None and node_to_print.right_node is not None:
      self.pretty_print(node_to_print.right_node, indent + 2, 1) # Position one means right


  # Getter methods
  def nodes_count(self):
    return self.__nodes_count


  def root(self) -> TokenNode:
    return self.__root


  def hight(self) -> float:
    return self.__height
