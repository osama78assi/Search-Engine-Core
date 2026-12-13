# text_parsing

This module turns a boolean search query like `(cancer OR tumor) AND treatment` into a tree you can walk. It also has the text preprocessing the rest of the project relies on (lowercase, strip punctuation, drop stop words, stem).

**It only builds the tree. It never evaluates it.** `parse_query` parses the *expression* (the string you typed) and hands you back a tree. It doesn't walk that tree, doesn't look at any documents, and doesn't know what `AND` should *do*. Evaluating a tree is different from one model to another (the Boolean model does set operations, the Extended Boolean model computes scores), so that part lives in each model's own tree class. This module stays model-agnostic on purpose.

## What's in here

| File | What it holds |
|---|---|
| `text_parser.py` | `TextParser`: preprocessing and `parse_query` |
| `abstract_syntax_tree.py` | `TokenNode` (one node) and `AbstractSyntaxTree` (the tree, with `pretty_print`) |
| `helper.py` | `Operations` enum, `InvalidExpression` error (+ `InvalidExpressionCodes`) and `ParenthesesStack` |

## Installing just the parser

You don't need the whole project to play with this. The parser only depends on `nltk`, and a sparse checkout lets you pull just this folder from the repo (needs git 2.25 or newer):

```bash
git clone --depth 1 --sparse https://github.com/osama78assi/Search-Engine-Core.git parser-playground
cd parser-playground
git sparse-checkout set --no-cone /information_retrieval/__init__.py /information_retrieval/text_parsing/
pip install nltk
```

You'll end up with only this:

```
parser-playground/
└── information_retrieval/
    ├── __init__.py
    └── text_parsing/
```

Python 3.12 or newer is required. Create your scripts inside `parser-playground/` (next to the `information_retrieval` folder), or start `python` from there, so the imports below resolve:

```python
from information_retrieval.text_parsing.text_parser import TextParser

tree = TextParser().parse_query("cancer AND treatment")
tree.pretty_print()
```

If you'd rather not bother with git tricks, either copy the `text_parsing` folder (plus the empty `information_retrieval/__init__.py`) by hand, or `pip install git+https://github.com/osama78assi/Search-Engine-Core.git` for the whole package. The parser is inside it too.

## Examples
> **Read the sections after the examples before you start playing with the code.** They explain what the fields of a printed node mean, how `pretty_print` walks the tree, all the arguments of `parse_query`, what the parser uses from other libraries, and how the `AST` argument lets you build your own tree. You'll want that to make sense of what you see.


Everything below uses this setup, and all the outputs are real:

```python
from information_retrieval.text_parsing.text_parser import TextParser
from information_retrieval.text_parsing.helper import Operations, InvalidExpression

parser = TextParser()
```

Each printed line is one node of the tree. If the fields in it (`Parenthes`, `negated`...) aren't obvious yet, don't worry, they're explained in the sections after the examples.

### With operators

```python
parser.parse_query("cancer AND treatment").pretty_print()
```
```
(token: AND, Parenthes: , operator: AND, left node: <Node>, right node: <Node>, negated: False)
    Left: (token: cancer, Parenthes: , operator: Empty, left node: Empty, right node: Empty, negated: False)
    Right: (token: treatment, Parenthes: , operator: Empty, left node: Empty, right node: Empty, negated: False)
```

`AND` binds tighter than `OR`:

```python
parser.parse_query("cancer OR tumor AND treatment").pretty_print()
```
```
(token: , Parenthes: , operator: OR, left node: <Node>, right node: <Node>, negated: False)
    Left: (token: cancer, Parenthes: , operator: Empty, left node: Empty, right node: Empty, negated: False)
    Right: (token: AND, Parenthes: , operator: AND, left node: <Node>, right node: <Node>, negated: False)
        Left: (token: tumor, Parenthes: , operator: Empty, left node: Empty, right node: Empty, negated: False)
        Right: (token: treatment, Parenthes: , operator: Empty, left node: Empty, right node: Empty, negated: False)
```

That reads as `cancer OR (tumor AND treatment)`.

### With parentheses

Parentheses change the grouping:

```python
parser.parse_query("(cancer OR tumor) AND treatment").pretty_print()
```
```
(token: AND, Parenthes: , operator: AND, left node: <Node>, right node: <Node>, negated: False)
    Left: (token: OR, Parenthes: '(', operator: OR, left node: <Node>, right node: <Node>, negated: False)
        Left: (token: cancer, Parenthes: , operator: Empty, left node: Empty, right node: Empty, negated: False)
        Right: (token: tumor, Parenthes: ')', operator: Empty, left node: Empty, right node: Empty, negated: False)
    Right: (token: treatment, Parenthes: , operator: Empty, left node: Empty, right node: Empty, negated: False)
```

Now the `OR` is below the `AND`, so it's evaluated first. You can nest them as deep as you want, e.g. `((cancer OR tumor) AND treatment) OR NOT diabetes`.

### With NOT

`NOT` doesn't create a node. It marks the node it applies to. In the nested query above, the last leaf comes out as:

```
Right: (token: diabet, Parenthes: , operator: Empty, left node: Empty, right node: Empty, negated: True)
```

### Without operators

If you leave the operators out, the parser fills them in (`AND` by default):

```python
parser.parse_query("cancer treatment").pretty_print()
```
```
(token: AND, Parenthes: , operator: AND, left node: <Node>, right node: <Node>, negated: False)
    Left: (token: cancer, Parenthes: , operator: Empty, left node: Empty, right node: Empty, negated: False)
    Right: (token: treatment, Parenthes: , operator: Empty, left node: Empty, right node: Empty, negated: False)
```

Stop words are dropped, so `parser.parse_query("the longest river")` gives the same shape with `longest` and `river`.

### Choosing the operator that gets inserted

```python
from information_retrieval.text_parsing.helper import Operations

parser.parse_query("cancer treatment immunotherapy", operator_to_fill=Operations.OR).pretty_print()
```
```
(token: , Parenthes: , operator: OR, left node: <Node>, right node: <Node>, negated: False)
    Left: (token: cancer, Parenthes: , operator: Empty, left node: Empty, right node: Empty, negated: False)
    Right: (token: OR, Parenthes: , operator: OR, left node: <Node>, right node: <Node>, negated: False)
        Left: (token: treatment, Parenthes: , operator: Empty, left node: Empty, right node: Empty, negated: False)
        Right: (token: immunotherapi, Parenthes: , operator: Empty, left node: Empty, right node: Empty, negated: False)
```

Note `immunotherapi`: that's what the Porter stemmer does to `immunotherapy`.

### Turning the insertion off

With `friendly_query=False` the query has to be written exactly, and a missing operator is an error:

```python
from information_retrieval.text_parsing.helper import InvalidExpression

try:
    parser.parse_query("cancer treatment", friendly_query=False)
except InvalidExpression as e:
    print(e.code().name)    # MISSING_OPERATOR
    print(e.message)        # Invalid expression near index 0.
                            #  Did you forget to add an operator ?
```

Handy when you want to validate queries strictly. Other mistakes are reported the same way, with a code from `InvalidExpressionCodes` (the full list is in `helper.py`). For example `"cancer AND"` with insertion off gives `OPERATOR_AT_END`, and `"(cancer AND treatment"` gives `INVALID_PARENTHESES`.

### Stemming and stop words

```python
parser.parse_query("Running AND dogs")     # leaves: 'run' and 'dog'
parser.parse_query("cancer AND the")       # 'the' is a stop word, so the tree is a single 'cancer' node
```


## What it uses from other libraries

- **`nltk.stem.PorterStemmer`**: every term in a query goes through the Porter stemmer, so `Running` becomes `run` and `dogs` becomes `dog`. This is the only thing parsing needs.

One heads up: `text_parser.py` also imports `nltk.corpus.wordnet` for `expand_query` (synonym expansion). That import is lazy and costs nothing, and `parse_query` never touches it. Only if you call `expand_query` will NLTK download WordNet (once, needs internet).

## Parsing a query

```python
from information_retrieval.text_parsing.text_parser import TextParser

parser = TextParser()
tree = parser.parse_query("cancer AND treatment")

tree.pretty_print()     # print the tree
tree.nodes_count()      # 3
tree.root()             # the root TokenNode
```

One `TextParser` can be reused for as many queries as you like.

`parse_query(query, warn=True, friendly_query=True, operator_to_fill=Operations.AND, AST=AbstractSyntaxTree)`

| Argument | What it does |
|---|---|
| `warn` | Print a warning when the query is empty or only has stop words. |
| `friendly_query` | Insert an operator between words that don't have one. On by default. |
| `operator_to_fill` | Which operator to insert (an `Operations` member). `AND` by default. |
| `AST` | The tree class to build. See the end of this file. |

An empty query returns `None` (and prints a warning if `warn` is on).

## How `pretty_print` works

You can read it in `abstract_syntax_tree.py`. It's a small recursive pre-order walk:

```python
def pretty_print(self, node=None, indent=0, position=0):
    node_to_print = node if node is not None else self.__root

    print(indent * '  ' + ("Right: " if position == 1 else "Left: " if position == -1 else ""), end='')
    print(node_to_print, end='')
    print()

    if node_to_print.left_node is not None:
        self.pretty_print(node_to_print.left_node, indent + 2, -1)   # -1 means left

    if node_to_print.right_node is not None:
        self.pretty_print(node_to_print.right_node, indent + 2, 1)   # 1 means right
```

(Trimmed a bit to show the idea.) So:

1. It starts at the root when you don't pass a node.
2. It prints the indentation, then `Left: ` or `Right: ` depending on which side of its parent the node is. The root has no label.
3. It prints the node, which uses `TokenNode.__str__`.
4. It goes into the left child first, then the right one. Every level is indented two more steps of two spaces, so four spaces per level.

Each node prints like this:

```
(token: cancer, Parenthes: , operator: Empty, left node: Empty, right node: Empty, negated: False)
```

- `token`: the (stemmed) term for a leaf.
- `Parenthes`: shows `'('` and/or `')'` on the nodes where a parenthesised group starts and ends. It's only there so you can see the grouping in the printout. The shape of the tree is what actually carries it.
- `operator`: `AND` / `OR` for an operator node, `Empty` for a leaf. To know if a node is an operator, look at this field. The `token` text of an operator node can be the operator's name or empty, don't rely on it.
- `left node` / `right node`: `<Node>` if there's a child, `Empty` if not.
- `negated`: `True` when a `NOT` applies to this node.

## Building a different tree (the `AST` argument)

`TextParser` is a factory. By default you get the plain `AbstractSyntaxTree`, which can print itself and give you its nodes, and that's all. If you pass a class that inherits from `AbstractSyntaxTree` through `AST=`, `parse_query` builds that class from the same parsed nodes:

```python
tree = parser.parse_query("cancer AND (gene OR treatment)", AST=MyTree)
```

This is how each search model gets a tree that knows how to evaluate itself: `BoolModelAST` and `ExtendedBoolModelAST` are just `AbstractSyntaxTree` subclasses with their own evaluation methods. A class that doesn't inherit from `AbstractSyntaxTree` raises a `ValueError`. There's a full `MyTree` example in the main README.
