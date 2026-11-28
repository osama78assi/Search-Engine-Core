from nltk.stem import PorterStemmer
from nltk.corpus import wordnet
from nltk import download as nltk_download
from typing import TypeVar
from inspect import isclass
from collections import OrderedDict

from information_retrieval.text_parsing.helper import (
  Operations,
  InvalidExpressionCodes,
  InvalidExpression,
  ParenthesesStack,
)
from information_retrieval.text_parsing.abstract_syntax_tree import TokenNode, AbstractSyntaxTree

# The text parser class have a factory method that let you specify what kind of AST
# you want. The default is the native AbstractSyntaxTree which only gives you the tree and no evaluation
# supported in it
T = TypeVar('T')


# Parser Class. This one will contain the necessary functions to parse and analyze
# This will parent class for all search models
class TextParser:
  __porter_stemmer = PorterStemmer()
  __stop_words = ['i',
  'me',
  'my',
  'another',
  'myself',
  'we',
  'our',
  'ours',
  'ourselves',
  'you',
  'your',
  'yours',
  'yourself',
  'yourselves',
  'he',
  'him',
  'his',
  'himself',
  'she',
  'her',
  'hers',
  'herself',
  'it',
  'its',
  'itself',
  'they',
  'them',
  'their',
  'theirs',
  'themselves',
  'what',
  'which',
  'who',
  'whom',
  'this',
  'that',
  'these',
  'those',
  'am',
  'is',
  'are',
  'was',
  'were',
  'be',
  'been',
  'being',
  'have',
  'has',
  'had',
  'having',
  'do',
  'does',
  'did',
  'doing',
  'a',
  'an',
  'the',
  'and',
  'but',
  'if',
  'or',
  'because',
  'as',
  'until',
  'while',
  'of',
  'at',
  'by',
  'for',
  'with',
  'about',
  'against',
  'between',
  'into',
  'through',
  'during',
  'before',
  'after',
  'above',
  'below',
  'to',
  'from',
  'up',
  'down',
  'in',
  'out',
  'on',
  'off',
  'over',
  'under',
  'again',
  'further',
  'then',
  'once',
  'here',
  'there',
  'when',
  'where',
  'why',
  'how',
  'all',
  'any',
  'both',
  'each',
  'few',
  'more',
  'most',
  'other',
  'some',
  'such',
  'no',
  'nor',
  'not',
  'only',
  'own',
  'same',
  'so',
  'than',
  'too',
  'very',
  's',
  't',
  'can',
  'will',
  'just',
  'don',
  'should',
  'now']

  __punctuation_list = [
    ".", ",", "?", "!", ":", ";", "'", '"', "-", "–", "—", "(", ")", "[", "]", "...", "{", "}", "/", "\\", "*", "&", "~"
  ]

  __special_list = [
      "~", "`", "!", "@", "#", "$", "%", "^", "&", "*", "(", ")", "_", "+", "-", "=",
      "{", "}", "[", "]", "|", "\\", ":", ";", '"', "'", "<", ">", ",", ".", "?", "/"
  ]

  # Internal stack to maintain the parentheses
  __parentheses_stack = None # type: ParenthesesStack

  def __init__(self):
    # Init properties
    self.__parentheses_stack = ParenthesesStack()
    self.__index = {}
    self.__docs = {}


  # Method, used to preprocess the text.
  @staticmethod
  def preprocess_text(text: str):
    # Tokenization
    tokens = text.split(' ')

    final_tokens = []

    for token in tokens:
      # Lowercase the token.
      # Remove the punction and special characters
      final_token = TextParser.__remove_punc_and_special(token.lower())

      if final_token != '' and final_token not in TextParser.__stop_words:
        # Perform steaming
        final_tokens.append(TextParser.__porter_stemmer.stem(final_token))

    return final_tokens


  # This method will be used later in the parts
  # In order for representational purposes only
  @staticmethod
  def expand_query(query: str, preprocess=True) -> str:
    if len(query) == 0:
      return ""


    if type(query) != str:
      raise TypeError(f"The type {type(query)} isn't supported for this operation")

    # Preprocess in cases it's True
    terms = None # type: list[str]

    if preprocess:
      terms = TextParser.preprocess_text(query)
    else:
      terms = query.split(" ")

    # Install wordnet if not exists
    nltk_download('wordnet', quiet=True)

    # Store the terms in ordered dict. It's simple and get rid of duplicates
    # While remembering the insertion order
    expanded_terms = OrderedDict()

    for term in terms:
      # Add this term
      # We cares about the keys not the values
      expanded_terms[term] = None

      # Check more terms in WordNet
      for synset in wordnet.synsets(term):
        # Check all terms
        for eq_term in synset.lemma_names():
          # If the term is exists skip. Otherwise add it
          if eq_term not in expanded_terms:
            # It might have _ instead of space
            for t in eq_term.split("_"):
              # Add it with the same weight as the original term. It it's not empty
              # After preprocessing
              preprocessed_t = TextParser.preprocess_text(t) if preprocess else t
              if len(preprocessed_t) > 0:
                expanded_terms[preprocessed_t[0] if type(preprocessed_t) == list else preprocessed_t] = None

    # Return the keys of the ordered dict. separated by space
    return " ".join(expanded_terms.keys())


  # Mehod used to remove the punction and special characters from the word
  @staticmethod
  def __remove_punc_and_special(word: str) -> str:
    final = ''
    for char in word:
      if char not in TextParser.__punctuation_list or char not in TextParser.__special_list:
        final += char

    return final


  # It will call a static method
  def preprocess(self, text: str) -> list[str]:
    return TextParser.preprocess_text(text)


  def expand(self, query: str, preprocess=True):
    return TextParser.expand_query(query, preprocess)

  # Method to parse the passed query. It's a factory method by the way that allow you to sepcify how do you want to build the tree
  # The default is native AbstractSyntaxTree that isn't evaluatable tree
  def parse_query(self, query, warn=True, friendly_query=True, operator_to_fill: Operations = Operations.AND, AST: T = AbstractSyntaxTree) -> T | None:
    # The process is pipeline consist of 3 main stages:
    # 1. Make the query correctly connectable "the longest river" -> "the AND longest AND river"
    # 2. Parse the tokens 'the AND longest AND river" becomes a 3 TokenNode
    # 3. Connect the tokens to build AST (Abstract Syntax Tree) that is easy to deal with, in the program

    # Normal validation in case the user want a different implementation
    if (not isclass(AST)):
      raise TypeError("The given AST isn't a class")

    # Check the method resolution order. AbstractSyntaxTree must be in there
    if(AbstractSyntaxTree not in AST.mro()):
      raise TypeError("The given AST class must inherit from AbstractSyntaxTree")

    # When the query is not a string raise an error
    if type(query) != str:
      raise InvalidExpression('Invalid Expression: The query argument must be of type string', InvalidExpressionCodes.INVALID_QUERY)

    # When the query is empty returns None and show a warning
    if query == '' and warn:
      print("Warning: The query is empty. Ignored")
      return None

    tree_token = None # type: T
    # When you finish you need to clear the stack
    try:
      is_stop_word, root_node, _, __ = self.__parse_expression(self.__make_friendly(query, operator_to_fill) if friendly_query else query)

      # Parse and justify the node
      root_node = self.__adjust_and_verify_node(is_stop_word, root_node, warn=warn)
      if root_node is None:
        return None

      tree_token = AST(root_node)
    except Exception as e:
      raise e
    finally:
      self.__parentheses_stack.clear()

    return tree_token


  # There is some cases when you get the last node and the shape of it might be a syntax error or normal token need to be adjusted
  # And it must be verified too as it may have some errors
  def __adjust_and_verify_node(self, is_stop_word: bool, root_node: TokenNode, check_parentheses=True, warn=False) -> TokenNode | None:
    # When the root_node is None and the is_stop_word true show a warning
    if is_stop_word and root_node is None:
      if warn: print('Warning: The query contains only stop word(s). Ignored')
      return None

    # Check if there is still parentheses in the stack
    if check_parentheses and (not self.__parentheses_stack.is_valid()):
      error = InvalidExpression(f"Syntax error near index {self.__parentheses_stack.first_error_index()}.\n Did you forget to close the parentheses ?", InvalidExpressionCodes.INVALID_PARENTHESES)
      # Empty the stack
      self.__parentheses_stack.clear()

      raise error

    # When you get the is_stop_word and your root is an operator and right hand is an operand
    # It's not a syntax error, instead it's correct and happen in cases like 'StopWord AND Word'
    # You must fix the tree shape here by eliminating the operator and make the operand as the root
    if is_stop_word and root_node.operator is not None and root_node.left_node is None and root_node.right_node is not None:
      # Save the reference for the right node
      right_node = TokenNode.copy(root_node.right_node)

      # Set the root_node again
      root_node = right_node

    # Same case but the returned is not a stop word then it's a syntax error
    # some expressions like 'AND Osama'
    if not is_stop_word and root_node.operator is not None and root_node.left_node is None and root_node.right_node is not None:
      raise InvalidExpression('Syntax error near index 0.\n Did you add an operator at the start ?', InvalidExpressionCodes.OPERATOR_AT_START)

    # When the returned token is an empty handed operator and it's a stop word it's a syntax error
    # some expressions like 'AND being' so same message
    if is_stop_word and root_node.operator is not None and root_node.left_node is None and root_node.right_node is None:
      raise InvalidExpression('Syntax error near index 0.\n Did you add an operator at the start ?', InvalidExpressionCodes.OPERATOR_AT_START)

    # For parse_parentheses. While for parse_query this case is not going to do anything
    # When you hit soemthing like 'ali AND (AND) OR osama' that will not be detected as when we hit ')' we do early return

    return root_node


  def make_friendly(self, query):
    return self.__make_friendly(query)

  # Helper method just to make the search more friendly
  def __make_friendly(self, query: str, operator_to_fill: Operations = Operations.AND) -> str:
    # Tokenize
    tokens = query.split(' ') # type: list[str]

    final_query = []

    # When you need to add an operator between
    should_add = False

    # By the way when I wrote this function I thought what will happen if we eliminated the stop words here ?
    # And of course handle the spaces and parentheses. The tree building code will be less length I think and much
    # Easier to understand. However I will not rebuild :3 if you did please send a pull request
    
    # The operator is either plain as it is 'AND'
    # It also can start with '(' or multiple one like '(((((AND', '(AND'
    is_operator = lambda token: token in Operations.sup_ops.value or token.split('(')[-1].strip() in Operations.sup_ops.value

    for token in tokens:
      # When the token is not an operator we need to prepare for adding
      if token != '' and not is_operator(token) and (not token.endswith('NOT')) and not should_add:
        # A small case here. Set this in case the token was '('. To not add 'AND' here '( Assi)' nor here 'Osama AND ( Assi)'
        if token != '(':
          should_add = True

      # Skip the NOT when you there is no previous operand. for this 'Osama NOT NOT Assi'
      elif token == 'NOT' and not should_add:
        pass

      # When the token is NOT and there is an previous operand you should add and reset to avoid adding operator before another NOT
      elif token == 'NOT' and should_add:
        # Add the wanted operator. by default AND
        final_query.append(operator_to_fill.name)
        should_add = False

      # When it's normal operand and you should add an operator do that 'Osama Assi' -> 'Osama AND Assi'
      elif token != '' and not is_operator(token) and should_add:
        # When the token is a closed parenthes you shouldn't add 'Osama (Ali Assi )'
        if token != ')':
          final_query.append(operator_to_fill.name)

        # Just handle the case of single open parenthes where you should stop adding 'Osama ( Ali AND Ahmad)'
        if token == '(':
          should_add = False

      # When you hit an operator reset the should_add state.
      elif is_operator(token):
        should_add = False

      final_query.append(token)

    return " ".join(final_query)


  # Internal method to parse the query expression
  # It returns a tuple represent the following

  # [is_stop_word] whether it's a stop word or not

  # [Node] The next parsed token and it might be None

  # [index] the index where it stopped parsing last time This is useful in the case of parentheses
  # where when you hit a closed parenthes you will return current index indicating that you stopped parsing
  # and in the normal case you will return the returned one (chain).

  # [is_closed_parenthes] boolean to know if that is an end of parentheses. This will be sent True initiall in case
  # there was a stop word followed by a closed parenthes. That will help to put the closed parenthes at a valid position
  # for representational purposes only
  def __parse_expression(self, query: str, i: int = 0) -> tuple[bool, TokenNode | None, int, bool]:
    # Base case
    if i >= len(query):
      return False, None, len(query) - 1, False

    # Keep track with the NOT unary operator
    is_not = False

    # If there is one NOT encountered and there is no token it's a syntax error
    # But I calculated the count to point to the user where there is an error
    not_count = 0

    # Keep track with the token
    token = ''

    # To save the next node
    next_node = None # type: TokenNode | None
    # To know if the next node was a stop word case or not
    is_stop_word = False

    # To know if the returned token has a closed parenthes (for repersesntational purposes only)
    is_closed_parenthes = False # type: bool

    # Keep track if this is an operator
    operator = None # type: Operations

    # When there is a parentheses we have to deal with current token as a node
    current_node = None # type: TokenNode

    # Where the parser stopped parsing. In case no parentheses existed in the expression this variable is uselss
    # But when there is parentheses. They will be handled as they are dedicated block and after they get processed
    # they will send back where did they 'stop' parsing. You need to propagate that to the very first token (the one holding the
    # opening parenthes). Note that it might act unpredictably in case there is no parentheses in your expression so don't rely on its value in that case
    # Normally it will get value in two cases. When you hit ')' or get out of the query. Or at the end of the query. Otherwise just propagate it to the previous token
    stopped_parsing_at_index = None # type: int

    # 1] Parsing Stage
    # Start looping over the query
    while i < len(query):
      # When find an open parentheses call the __parse_parentheses
      if query[i] == '(':
        # Update the stack
        self.__parentheses_stack.upsert('(', i)

        # When the current token is normal Token
        if token != '' and token != 'NOT' and operator is None:
          raise InvalidExpression(f'Syntax error near index {i - len(token)}.\n Did you forget to add an operator before the parenthes ?', InvalidExpressionCodes.MISSING_OPERATOR)

        # When the current node is an operator. Let the next one handle it
        # Some expression like 'Osama AND(Ali OR Osama)' the AND token will be already taken
        if operator is not None:
          # Make sure it's with 'i' not with 'i+1' to let the next frame handle the rest
          is_stop_word, next_node, stopped_parsing_at_index, is_closed_parenthes = self.__parse_expression(query, i)

          # The current frame already took the token
          break

        # The token might be a NOT. That's fine
        if token == 'NOT':
          # The main logic
          not_count += 1
          is_not = not is_not

          # Reset the token
          token = ''

        # Now the token is 100% empty and there is no operator
        # We need to take the current node from the parentheses parser
        # And we need to update the value of 'i' as the parenthese will stop at ')'
        # And if there is more tokens to be prased this will make it easier
        # The parentheses parser will return where it ended in the query
        # TODO: The method will add '(' to the root token before it returns it'
        current_node, stopped_parsing_at_index = self.__parse_parentheses(query, i + 1)

        # When the current node is None that means it's a stop word and that is the only case where this method returns None as the node
        # Meaning you will still be able to detect the case 'Osama AND (him) OR he' normally pretty much like 'Osama AND come (now)'

        # Send to parse the next token. next to where __parse_parentheses stopped 'Osama AND (Ali OR Ahmad) AND Shokri'
        is_stop_word, next_node, stopped_parsing_at_index, is_closed_parenthes = self.__parse_expression(query, stopped_parsing_at_index + 1)

        # The current frame found the token
        break

      # When You hit closed parenthes it's an early return
      # And all the error cases of parentheses the stack will handle it
      # With that being said. This if statement is to finish building the parentheses block
      if query[i] == ')':
        self.__parentheses_stack.upsert(')', i)

        # If the current token is an operator then take it
        if token in Operations.sup_ops.value:
          operator = Operations[token]

        # # If it was an operator and there was NOT. Syntax error
        if operator is not None and not_count > 0:
          raise InvalidExpression(f'Invalid Expression near the character {i - len(operator.name)}\n. Did you add \'not\' (multiple one) before an operator ?', InvalidExpressionCodes.NOT_BEFORE_AN_OPERATOR)

        # When the current token is an operator it's syntax error
        # Something like '(Osama AND) AND Ahmad'
        if operator is not None:
          raise InvalidExpression(f"Syntax error near index {i - len(operator.name)}.\n Did you add an operator before a closed parenthes ?", InvalidExpressionCodes.OPERATOR_AT_END)

        # When the token is NOT then it's a syntax error too
        # Something like (Osama AND NOT)
        if (token == '' and not_count > 0) or token == 'NOT':
          raise InvalidExpression(f"Syntax error near index {i - len(token)}.\n Did you add a 'NOT' before a closed parenthes ?", InvalidExpressionCodes.NOT_AT_THE_END)


        # Preprocess the token
        preprocessed_token = "".join(self.preprocess(token))

        # Mark that you stopped parsing here. Return it to the previous token
        stopped_parsing_at_index = i

        # Indicate that you found closed parenthes. And handle if it was a stop word or normal token
        # When it's normal token no need to handle send the closed parenthes state as it get handled here
        # Something like '(osama)' or 'Ali OR (Osama AND Ahmad)'
        return True if preprocessed_token == '' and token != '' else False,\
          None if preprocessed_token == '' else TokenNode(preprocessed_token, None, closed_parenthes=')'),\
          stopped_parsing_at_index, True if preprocessed_token == '' else False


      # When find a space and the token is empty. Ignore
      if query[i] == ' ' and len(token) == 0:
        i += 1
        continue

      # When encounter a space and token has value it's the time for next token
      if (query[i] == ' ' and len(token) != 0):
        # If it's a NOT then negate
        if token == 'NOT':
          # The main logic
          not_count += 1
          is_not = not is_not

          # Reset the token
          token = ''

          # Keep looking
          i += 1
          # We found the token
          continue

        else:
          # If the current token is an operator then take it
          if token in Operations.sup_ops.value:
            operator = Operations[token]

          # If it was an operator and there was NOT. Syntax error
          if operator is not None and not_count > 0:
            raise InvalidExpression(f'Invalid Expression near the character {i - len(operator.name)}\n. Did you add \'not\' (multiple one) before an operator ?', InvalidExpressionCodes.NOT_BEFORE_AN_OPERATOR)


          # Search for Next node
          is_stop_word, next_node, stopped_parsing_at_index, is_closed_parenthes = self.__parse_expression(query, i + 1)

          # Break. This frame already took the token
          break

      # Normal character. Add to the token
      token += query[i]

      # Increase to get the next one
      i += 1


    # It's likely an edge case. When the query ends with operator
    # Here it must inform that because the recursion will not be called when you hit the end of the query
    # All the other cases will not be affected except this one
    if i == len(query) and token in Operations.sup_ops.value:
      operator = Operations[token]

    # When you have an expression like 'NOT (osama OR ali)' the 'NOT' token will have a current node
    # And the node will not be negated anymore
    if token == 'NOT':
      # The main logic
      not_count += 1
      is_not = not is_not

      # Reset the token
      token = ''

    # When you hit the end of the query update the value of stopped_parsing_at_index
    if i == len(query):
      stopped_parsing_at_index = len(query) - 1

    # When there is a 'NOT' at the end of the expression it's invalid. But the current node must be None (meaning there is no parentheses)
    if i == len(query) and (token == '' and not_count > 0) and current_node is None:
      raise InvalidExpression(f'Syntax error near the index {i}.\n Did you add a \'NOT\' token at the end ?', InvalidExpressionCodes.NOT_AT_THE_END)

    # When I have a query like this 'Osama  ' 'osama' will go to token, first space will be skipped as it's the end of the token. The next parser call
    # Will get only a space then it will call the index out of range of our query. Meaning it will return the empty token. And as steaming the empty string
    # Lead to get an empty string that means it's a stop word. We must handle this case right here
    if i == len(query) and token == '' and operator is None:
      # Return the indeicator of 'end of the query'
      return False, None, len(query) - 1, is_closed_parenthes

    # When the current frame has a node not a token it's because of parentheses
    # I did this logic here to reduct the length of 'if expression' length
    if current_node is not None:
      operator = current_node.operator

      # Expressions like 'Osama AND NOT (Ali OR Osama)' or 'Osama AND NOT (Ali)'
      # The not will propagate in both cases, Xor bitwise will solve this. for cases like 'Osama AND NOT (NOT Ali)' this must not be negated
      # While those must 'Osama AND NOT (Ali)', 'Osama AND (NOT Ali)'
      is_not ^= current_node.is_negated

      # Assign that to the node for later access and easier processing
      current_node.is_negated = is_not

      # Take the token also
      token = current_node.token

      # When the current token is a stop word between parentheses like '(him)' maybe 'Osama AND (him)' That is fine you will get no token as it's
      # being parsed before it reaches here. Now you might think what about '()' maybe 'Osama AND ()' well that will be handled in __parse_parentheses
      # And if that happen the parse_parentheses will return None by the way so the first detector is when you parse '(' that prevents this scope from being accessed

      # Just a side note here: When there is a current token it's only two cases exists either it's a fully handed operator or a token
      # The returned token from parentheses might hold empty token saying it's a stop word. And the logic here will get rid of it later
      # And write the complement to parse_parentheses function


    # Preprocess the token if there is no current node
    preprocessed_token = '' # type: str

    if current_node is not None:
      preprocessed_token = current_node.token
    else:
      preprocessed_token = "".join(self.preprocess(token))

    # 2] Linking Stage:
    #################################
    ### When the current token is an operand (not an operator)
    #################################
    # 1. When the current token is an operand (stop word or not) and next token is an operand there is a syntax error
    # However this won't happen as I will process the query before sending it here
    # This will cover the case when there is two tokens in a row 'Humans Mistakes' or 'the human' where none of them is an operator
    # Or the case 'of world' stop word + word or word + word
    # With parentheses '(osama) ali'. or '(here) ali'
    if (operator is None) and (next_node is not None and next_node.operator is None):
      raise InvalidExpression(f"Invalid expression near index {i - len(token)}.\n Did you forget to add an operator ?", InvalidExpressionCodes.MISSING_OPERATOR)

    # 2. And if the token was an operand (stop word or not) and the next was a stop word then it's a syntax error
    # Something like 'go now' This might not happen as we will process the query before but it's better to handle it
    # Something like 'now now' stop word + stop word. word + stop word
    # With parentheses might be '(now) now' or '(go) now'
    if (operator is None) and (next_node is None and is_stop_word):
      raise InvalidExpression(f"Invalid expression near the index {i - len(token)}\n. Did you forget to add an operator ?", InvalidExpressionCodes.MISSING_OPERATOR)


    # 3. When the current token is an operand (not a stop word) and next token is None but it's not a stop word.
    # You need to return the current token normally
    # This might happen in cases like " Osama AND Ali " Ali the case, or " Osama " Osama single token
    # Word + nothing
    # With parentheses it target something like 'Ali OR (osama)' the part (osama) here returns as it's
    # I prefer to return the current token in case exists
    # No need to propagate The state of closed parenthes it won't happen here
    # But in case there was a case like '(Osama      )' you need to link it to the current token
    if (preprocessed_token != '' and operator is None) and (next_node is None and not is_stop_word):
      return (False,
              TokenNode(preprocessed_token, operator, is_negated=is_not, closed_parenthes=')' if is_closed_parenthes else None) if current_node is None else current_node,
              stopped_parsing_at_index,
              False
            )

    # 4. When the current token is an operand (stop word) and next token is None but it's not a stop word
    # Normall return and tell the previous node that this is a stop word. Something like 'Go AND now'
    # stop word + nothing
    # With parentheses it will target something like this 'go AND (now)'. Be careful here you need to propgate the closed parenthes state
    # Here we need to propagate The state of closed parenthes as this 'go AND (Ali AND now)' will be 'go AND (Ali)'
    if (preprocessed_token == '' and operator is None) and (next_node is None and not is_stop_word):
      return True, None, stopped_parsing_at_index, is_closed_parenthes

    # 5. The current token is an operand and next one is an operator.
    # When the operator has no branches and it marked as 'not' a stop word then it's a syntax error
    # Basically something like this ' Osama AND' here you will take the AND empty handed.
    # Same here ' the AND '
    # With parentheses something like '(the) AND' or '(osama) AND'
    if (operator is None) and \
     (next_node is not None and next_node.operator is not None) and \
     (not is_stop_word and next_node.left_node is None and next_node.right_node is None):
      raise InvalidExpression(f'Invalid expression near index {i - len(token)}.\n Did you added operator at the end ?', InvalidExpressionCodes.OPERATOR_AT_END)

    # 6. The current token is an operand (stop word) and next one is an operator
    # This time the operator is empty handed. But it's marked as a stop word. Then return the current token in case it was
    # Not a stop word. Or None with stop word state
    # This might happen for example in expressions like 'rules AND of AND now' the 'now' will give nothing to operator 'AND'. Then
    # 'AND' must tell the previous token about his type to make the case 'osama AND OR' detectable. So 'of' will receive empty handed AND
    # It must ignore it
    # With parentheses something like 'osama AND (of) AND now'
    # Here we need to propagate The state of closed parenthes as this 'osama AND (ali AND him AND now)'
    # the closed parenthes state must reach the first valid term 'ali' here
    if (preprocessed_token == '' and operator is None) and \
      (next_node is not None and next_node.operator is not None) and \
      (is_stop_word and next_node.left_node is None and next_node.right_node is None):
      return True, None, stopped_parsing_at_index, is_closed_parenthes

    # 7. The same as previous case but this time the token isn't a stop word so it must be returned
    # Something like 'osama AND product OR now'
    # With parentheses something like 'osama AND (product OR now)' it's find to return another node represent the current
    # But I prefer to return the current token if exists
    # The closed parenthes state must stop here and the token 'product' must take it
    if (preprocessed_token != '' and operator is None) and \
      (next_node is not None and next_node.operator is not None) and \
      (is_stop_word and next_node.left_node is None and next_node.right_node is None):
      node_to_return = None # type: TokenNode
      # Save the closed parenthes state if applicable
      if current_node is not None:
        current_node.closed_parenthes = ')' if is_closed_parenthes else None
        node_to_return = current_node
      else:
        node_to_return = TokenNode(preprocessed_token, operator, is_negated=is_not, closed_parenthes=')' if is_closed_parenthes else None)

      return False, node_to_return, stopped_parsing_at_index, False

    # 8. When the current token is an operand and next token is a fully occupied operator. It's a syntax error
    # This will happen in expressions like 'Osama (Ali AND Ahmad)' or 'him (Ali AND Mona)'
    if operator is None and (next_node is not None) and (next_node.operator is not None) and \
      (next_node.left_node is not None) and (next_node.right_node is not None) and not is_stop_word:
      raise InvalidExpression(f'Syntax error near index {i}.\n Did you forget an operator ?', InvalidExpressionCodes.MISSING_OPERATOR)

    # 9. When the current token is an operand (not stop word) and next one is an operator. The operator's left node should be the current token
    # The token might be a stope word. we need to return the next operator and delegate the stop_word state
    # It might happen in the middle like 'rules AND of AND saying AND NO' 'of' will receive an operator 'AND --right--> say'
    # Just return the next token and inform the previous one 'AND' here or it should be an operator to return it as well
    # So the case of operator and operator we could find whether it's a syntax error or not
    # With parentheses it's like 'rules AND (of) AND saying AND NO' it's better to delete the current node if exists
    # No need to handle the closed parenthes state as it won't happen. say 'Rules AND (of AND saying AND NO) 'saying' will hold it to the end
    if (preprocessed_token == '' and operator is None) and ( next_node is not None and next_node.operator is not None):
      return True, next_node, stopped_parsing_at_index, False

    # When the current token isn't a stop word and next it an operator
    # Link them as we said. next node's left node is the current one
    # Something like 'Osama AND Ali'
    # With parentheses like '(Osama) AND Ali' it's better to return the current node if exists
    # No need to handle the closed parenthes state as it won't happen here
    if (preprocessed_token != '' and operator is None) and (next_node is not None and next_node.operator is not None):
      # The current token should be to the left of the next token
      # Link the current node if exists
      if current_node is not None:
        next_node.left_node = current_node
      else:
        next_node.left_node = TokenNode(preprocessed_token, operator, is_negated=is_not)
      # Return the next node
      return False, next_node, stopped_parsing_at_index, False

    #################################
    ### When the current token is an operator
    #################################
    # 9. When the current token is an operator and the next token is None
    # This is usually a syntax error but in the case of searching it might not
    # As the next token might be a stop word so basicaly return the operator
    # With delegating the state of stop word to the previous token
    # This might happen when the end of the query is a stop word (rules AND of AND saying AND NO) 'AND NO' is the targeted part here
    # With parentheses something like 'rules AND of AND saying (AND) NO' is a syntax error will be handled at __parse_parentheses
    # Meaning it won't reach here.
    # But '(osama AND ali) of' is a syntax error.
    # About the closed parenthes state this 'Osama AND (ali AND him)' the 'AND' must propagate the state to the previous token
    if operator is not None and is_stop_word and next_node is None:
      # The current node is none meaning there is no parentheses expression here. As that operator will be fully handed and if it was in the end
      # Like 'Osama AND (Osama OR Ali)' the next token for it is simply None
      if (current_node is not None) and (current_node.left_node is not None) and (current_node.right_node is not None):
        raise InvalidExpression(f"Syntax error near the index {i}.\n Did you forget to add an operator ?", InvalidExpressionCodes.MISSING_OPERATOR)

      return True, TokenNode(operator.name, operator), stopped_parsing_at_index, is_closed_parenthes

    # In case it was not a stop word and it was single operator it's a syntax error
    # Expressions like ' Osama AND OR '
    # With parentheses it's pretty much like the previous case it won't reach here
    if operator is not None and not is_stop_word and next_node is None:
      # When there is a parentheses at the end this isn't a syntax error
      # like 'Osama AND (Osama OR Ahmad)' instead return the current node
      if current_node is not None:
        return False, current_node, stopped_parsing_at_index, False

      raise InvalidExpression(f"Invalid expression near the index {i - len(operator.name)}.\n Did you add an operator at the end ?", InvalidExpressionCodes.OPERATOR_AT_END)

    # 10. When the current token is an operator and the next one is an operator too
    # But it has only one branch (right)

    # We need to distinguish between three cases here

    # 10.1. The comming node says it's a stop word. This isn't a syntax error and it might happen
    # In some expressions like this 'rules AND of AND say'
    # AND points to say. But 'of' will leave it as it is and tell the previous node that it was skipped
    # By a stop word. Meaning you must return the next node to the previous one without delegating the
    # State of 'stop word'
    # With parentheses this also will never happen 'rules (AND) of AND say'
    # For the is closed parenthes state no need to propagate it. 'osama AND (rules AND of AND say)' the token 'say' already hold the closed one
    if (operator is not None ) and (next_node is not None and next_node.operator is not None) and \
      ((next_node.right_node is not None and next_node.left_node is None) and is_stop_word):
      return False, next_node, stopped_parsing_at_index, False

    # 10.2. The second case is we received the same case but it wasn't a stop word
    # Expressions like ' Osama AND OR Ali ' Here the AND will receive OR --Right--> Ali and that's syntax error
    # But we need to distinguish this case '(Osama AND Ali) OR Ahmad' which is valid
    # By linking the current node to the left of the operator and return the fully occupied operator
    if (operator is not None ) and (next_node is not None and next_node.operator is not None) and \
      ((next_node.right_node is not None and next_node.left_node is None) and not is_stop_word):

      if current_node is not None:
        next_node.left_node = current_node
        return False, next_node, stopped_parsing_at_index, False

      raise InvalidExpression(f'Invalid expression near index {i - len(operator.name)}.\n Did you add an operator after another one ?', InvalidExpressionCodes.CONSECUTIVE_OPERATORS)

    # 10.3 When the current node is an operator that is fully occupied and next one is an operator that is fully
    # occupied. It's a syntax error. Missing operator. This might happen only in this case
    # '(Word Operator Word) ) (Word Operator Word)
    if (operator is not None) and (next_node is not None and next_node.operator is not None) and \
      (next_node.right_node is not None and next_node.left_node is not None) and \
      (current_node is not None and current_node.right_node is not None and current_node.left_node is not None):
      raise InvalidExpression(f'Syntax error near the index {i}.\n Did you forget to add an operator ?', InvalidExpressionCodes.MISSING_OPERATOR)

    # 10.4. When the current token is an operator and the next token is an operator that is fully occupied then
    # The current operator's right node is the received node
    # It happen in expressions like 'Osama AND Ali OR Ahmad'. the token AND will receive
    # AND --Left--> Ali, AND --Right--> Ahmad.
    # Just a friendly reminder. Don't pass the NOT to the constructor here as if there will be no
    # 'NOT operator' that will be catched eariler in the code :)
    # With parentheses something like '(Osama AND Ali) osama OR ...' meaning this case won't happen
    if (operator is not None) and (next_node is not None and next_node.operator is not None) and \
      (next_node.right_node is not None and next_node.left_node is not None):
      return False, TokenNode(preprocessed_token, operator, next_node), stopped_parsing_at_index, False

    # 11. When the current token is an operator and the next token is an operand
    # Here You need to link the received node to the right of the current node
    # Some expressions like 'Osama AND Ali' AND here will receive Ali
    # With parentheses we need to handle the case '(osama AND ali) osama OR ...' When there is a current node and it's an operator
    # that's mean it's fully handed and that's a syntax error
    if (operator is not None) and (next_node is not None and next_node.operator is None):
      if current_node is not None:
        raise InvalidExpression(f"Syntax error near the index {i}.\n Did you forget to add an operator ?", InvalidExpressionCodes.MISSING_OPERATOR)

      return False, TokenNode(operator.name, operator, next_node), stopped_parsing_at_index, False



  # Internal method to parse parnetheses
  # It will be called when the parser finds open parenthes and this method
  # Will call the parser and return the same as parser
  # The main point of this function is to deal with parentheses as concrete block (atomicity)
  # This will be more like 'When I find an open parenthes I will keep parsing till I hit a closed one then build a sub-tree and return it'
  def __parse_parentheses(self, query, index) -> tuple[TokenNode | None, int]:
      # Parse the expression by calling the __parse_expression
      try:
        is_stop_word, node, i, is_closed_parenthes =  self.__parse_expression(query, index)

        if (node is None) and not is_stop_word:
          raise InvalidExpression(f'Syntax error near index {index}.\n Did you add an empty parentheses ?', InvalidExpressionCodes.EMPTY_PRAENTHESES)

        # Verify and Adjust
        node = self.__adjust_and_verify_node(is_stop_word, node, check_parentheses=False)

        if node is not None:
          node.open_parenthes = '('

        return node, i
      except Exception as e:
        raise e
