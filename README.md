# Search Engine Core. Information Retrieval

A small search library I wrote for learning purposes. It has three retrieval models (`Boolean`, `Extended Boolean`, `Vector Space`), a `query parser` that turns a query into an `Abstract Syntax Tree (AST)`, and a TF-IDF weighting class the last two models share.

> `usage.py` is only there to try the models by hand on a real corpus. It is not part of the library, don't import from it.

## Installation

You can clone the repo directly. You need **Python 3.12 or newer**.

```bash
git clone https://github.com/osasamaa78assi/Search-Engine-Core.git
cd Search-Engine-Core
```

The library only depends on `nltk`, and `pip` installs it for you. To also run `usage.py` you need `datasets`, `pandas` and `numpy`:

```bash
pip install -r requirements.txt
python usage.py --limit 1000
```

Query expansion downloads the WordNet corpus the first time you use it, so that step needs internet.

## Project layout

```
├── usage.py                  demo script
├── requirements.txt          packages for usage.py
├── pyproject.toml
└── information_retrieval/
    ├── requirements.txt      packages for the library itself
    ├── text_parsing/
    │   ├── text_parser.py            TextParser
    │   ├── abstract_syntax_tree.py   TokenNode, AbstractSyntaxTree
    │   └── helper.py                 Operations, InvalidExpression, InvalidExpressionCodes, ParenthesesStack
    ├── util/
    │   └── protocols.py              SearchModel, DocumentsProvider, InvertedIndexProvider, Evaluatable
    ├── models/
    │   ├── boolean/                  model.py, abstract_syntax_tree.py
    │   ├── extended_boolean/         model.py (also WeightingMethods), abstract_syntax_tree.py
    │   ├── vector/                   model.py (VectorModel, FeedbackResult), vector.py, pair.py
    │   └── weighings/TF_IDF.py       TFIDF
    └── tests/
```

## How it works

#### TextParser

it preprocesses text (lowercase, strip punctuation, drop stop words, Porter stemming) and parses queries into an AST (Abstract Syntax Tree). The operators are `AND`, `OR` and `NOT`, and parentheses are supported. If you write two words with no operator between them, an operator is added for you (`AND` by default) and only if applicable (`Word Word` will be `Word AND Word` while `Word AND Word` will remain as it is). Invalid queries raise `InvalidExpression` with a code such as `OPERATOR_AT_END`.

**`TextParser` is a factory.** `parse_query` takes an `AST` argument: any class that inherits from `AbstractSyntaxTree`, and it builds that class for you. The plain `AbstractSyntaxTree` only gives you the tree. It can't evaluate anything. The reason for the argument is that every model evaluates the tree in its own way and needs its own methods, so each model passes its own tree class: `BoolModelAST` for the Boolean model, `ExtendedBoolModelAST` for the Extended Boolean model. Passing a class that doesn't inherit from `AbstractSyntaxTree` raises a `TypeError`.

#### SearchModel
it's the base class of the search models. It preprocesses and stores the documents and calls `_index_document` for each one. The other protocols only say what an object provides: `documents()`, `inverted_index()` or `evaluate()`. The `VectorModel` doesn't inherit from it, the reason is `VectorModel` represent the query and documents as `Vector`

#### Boolean model
The very basic version of the search models. It do strict matching between the query terms and document terms (using the inverted index)

#### Extended Boolean model
Same as boolean model, but it support partial matching and gives a rank for each document against a query between 0 and 1. `p` controls how strict it is (a bigger `p` is closer to strict Boolean). You pick the term weighting in the constructor: plain boolean (no weighting alogrithm) or TF-IDF.

**`TFIDF`:** It's a very famous weighting alogrithm. It keeps term frequencies, document frequencies and the normalized weights. The Extended Boolean and Vector models inherit from it. as they support sorting the results by most relevant first

#### Vector model
It represents the documents and queries as vectors in high dimensional space. In addition to that, the values that get used in vector axes are `TF-IDF` weight for the term (axis). It uses `cosine similarity` to find relevant documents from a given query. It supports query expansion with WordNet and Rocchio relevance feedback. It's the only model that support limiting the result and for order with limit it uses `Top-n heap sort` algorithm to achieve that.

## Examples

Documents need string ids. Pass two lists (texts and ids) or one dict of `id -> text`.

```python
docs = {
    "1": "Cancer treatment with immunotherapy",
    "2": "Insulin resistance and diabetes",
    "3": "Cancer cells and gene expression",
    "4": "Treatment of diabetes patients",
}
ids = list(docs.keys())
texts = list(docs.values())
```

### Boolean model

```python
from information_retrieval.models.boolean.model import BoolModel

model = BoolModel(documents=texts, ids=ids)   # or BoolModel(documents=docs)

model.search("cancer AND treatment")           # ['1']
model.search("cancer OR diabetes")
model.search("(cancer AND gene) OR insulin")
model.search("cancer treatment")               # no operator, so AND is added: ['1']
```

When you leave out the operator, you can choose which one gets plugged in instead of `AND`. Pass a member of the `Operations` enum:

```python
from information_retrieval.text_parsing.helper import Operations

model.search("cancer treatment", operator_to_fill=Operations.OR)   # ['1', '4', '3']
```

### Parsing a query into an AST

Every model has a `parse_query` that returns its own tree type:

```python
tree = model.parse_query("(cancer AND treatment) OR NOT diabetes")   # a BoolModelAST

tree.pretty_print()
tree.nodes_count()      # 5
tree.root().operator    # Operations.OR
```

Without a model, use `TextParser` directly. It gives you the plain `AbstractSyntaxTree`:

```python
from information_retrieval.text_parsing.text_parser import TextParser

tree = TextParser().parse_query("cancer AND treatment")
tree.root().token       # 'AND'
```

To get your own tree, subclass `AbstractSyntaxTree` and pass the class:

```python
from information_retrieval.text_parsing.abstract_syntax_tree import AbstractSyntaxTree

class MyTree(AbstractSyntaxTree):
    def leaves(self, node=None):
        node = node or self.root()
        if node.left_node is None and node.right_node is None:
            return [node.token]
        return [t for n in (node.left_node, node.right_node) if n for t in self.leaves(n)]

tree = TextParser().parse_query("cancer AND (gene OR treatment)", AST=MyTree)
tree.leaves()           # ['cancer', 'gene', 'treatment']
```

### Extended Boolean model

```python
from information_retrieval.models.extended_boolean.model import ExtendedBoolModel, WeightingMethods

# boolean weighting (the default)
model = ExtendedBoolModel(documents=texts, ids=ids)

# TF-IDF weighting
model = ExtendedBoolModel(documents=texts, ids=ids, weighting_method=WeightingMethods.TF_IDF)

model.search("cancer AND treatment")                   # ranked ids, p = 2
model.search_adjusted("cancer AND treatment", p=5)     # choose p yourself
model.search_adjusted("cancer OR diabetes", p=2, return_weights=True)   # [(id, score), ...]
```

The weighting is fixed when you create the model. With TF-IDF you can inspect the indexes with `model.TF_index()`, `model.DF_index()`, `model.IDF_index()` and `model.weight_index()`.

### Vector model

```python
from information_retrieval.models.vector.model import VectorModel

model = VectorModel(texts, ids)

model.search("cancer treatment")                                  # every match, best first
model.search("cancer treatment", limit=3)                         # top 3
model.search("cancer treatment", limit=3, return_weights=True)    # [['1', 0.57], ['4', 0.40], ...]
```

Query expansion:

```python
model.expand_query("cancer treatment")     # the expanded query text, to look at it

model.search("cancer treatment", limit=5, expand_query=True)   # expand, then rank
```

Relevance feedback (Rocchio):

```python
# first search, no feedback yet
result = model.feedback_search("cancer treatment", limit=3, return_weights=True)
result.search_result()                 # the ranked results
list(result.last_result().keys())      # the ids you can give feedback about

# mark some results as relevant and search again
result.feedback(relevant_ids={"1"}, return_weights=True, limit=3)
result.search_result()                 # the new ranking
```

`relevant_ids` and `irrelevant_ids` must be sets of ids taken from the previous result. You can call `.feedback()` as many times as you want on the same object.

## Tests

The tests are plain scripts that print a the results of the test cases:
as you can see note

```bash
python -m information_retrieval.tests.text_parser_tests
python -m information_retrieval.tests.text_parser_parentheses_tests
python -m information_retrieval.tests.extended_boolean_model_tests
```

## usage.py

`python usage.py` loads the `SciFact` corpus, builds each model and runs example queries: Boolean search, Extended Boolean search with TF-IDF weighting, and Vector search with query expansion and relevance feedback. Use `--limit 1000` to only use the first 1000 documents.


# Bug Reports & Feature Requests

Found a bug or have an idea to improve this project?

Feel free to [open an issue](../../issues/new) on GitHub. Please include a clear description of the problem, steps to reproduce it, and the expected behavior whenever possible.

## License
This project is open source and licensed under the [MIT License](LICENSE).