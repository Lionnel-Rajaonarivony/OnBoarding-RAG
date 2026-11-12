# Project: CCLAS RAG Prototype

We are going to implement a simple but extensible **Retrieval-Augmented Generation (RAG)** prototype using Python, Ollama, and CCLAS documentation.

## 1. Current Environment

The following tools are already installed:

- Python
- Ollama

The following models are already available locally:

| Model | Purpose | Size |
|---|---|---|
| `llama3.1:8b` | LLM for generating answers | 4.7 GB |
| `nomic-embed-text` | Text embedding model | 274 MB |

Do not download or install these models again unless necessary.

## 2. Initial Knowledge Sources

For the initial prototype, we will use two knowledge sources related to CCLAS.

### Source 1: CCLAS Brochure

Local PDF:

`@data/CCLAS-Brochure_EN_250227.pdf`

This brochure contains general information about CCLAS, its functionalities, and its capabilities.

### Source 2: Official CCLAS Documentation

Official documentation website:

https://docs.dataminesoftware.com/CCLAS-EL/Latest/Index.htm

This documentation contains more detailed technical information about CCLAS.

We need to retrieve relevant information from both sources and make it available to the RAG system.

The website should not simply be treated as a single URL. Explore its structure and determine how to extract its documentation pages, including relevant textual content and navigation structure.

Respect the website's accessibility constraints and avoid unnecessary requests.

## 3. Project Objective

Build a functional RAG prototype capable of answering questions about CCLAS using only the information available in its knowledge base.

The system should:

1. Ingest the CCLAS PDF brochure.
2. Extract and clean its textual content.
3. Crawl and ingest relevant pages from the official CCLAS documentation.
4. Split documents into appropriate chunks.
5. Generate embeddings using `nomic-embed-text` through Ollama.
6. Store embeddings and metadata in a vector database.
7. Retrieve the most relevant chunks when a user asks a question.
8. Provide the retrieved context to `llama3.1:8b`.
9. Generate an answer grounded in the retrieved documentation.
10. Display source references so users can verify the information.

The assistant must not invent product capabilities or technical details.

If the knowledge base does not contain sufficient information to answer a question, it must explicitly state that the available documentation is insufficient.

## 4. Implementation Philosophy

This is an educational prototype, not a production application.

Priorities:

- Simplicity
- Readability
- Modular architecture
- Clear separation of responsibilities
- Easy debugging
- Minimal dependencies
- Extensibility

Avoid unnecessary complexity, advanced frameworks, microservices, or premature optimization.

However, do not implement everything in a single Python file.

The architecture should be modular enough to support future improvements without rewriting the entire application.

## 5. Future Evolution

The initial implementation focuses exclusively on CCLAS.

However, the architecture must anticipate the following evolution:

### Phase 1: CCLAS Prototype
- CCLAS brochure
- CCLAS official documentation
- Local Ollama models
- Basic document retrieval
- Answer generation with citations

### Phase 2: Improved RAG
- Better document parsing
- Improved chunking strategies
- Metadata filtering
- Better retrieval mechanisms
- Reranking
- Evaluation of retrieval quality
- Improved prompts and answer accuracy

### Phase 3: Multi-Product Knowledge Base
We will eventually expand the system to support multiple Datamine products, including:

- CCLAS
- AssayNet
- Fusion
- MineMarket
- Production Accounting
- Reconcilor
- Other Datamine solutions

The system must be designed so that adding a new product primarily requires adding its knowledge sources and configuration, rather than modifying the core RAG pipeline.

Each document and chunk should have appropriate metadata, such as:

- Product
- Source type
- Source URL or file path
- Document title
- Section title
- Page number, when applicable
- Chunk identifier

The initial implementation must remain focused on CCLAS. Do not implement the entire multi-product system prematurely.

## 6. Technical Requirements

Use the following technologies initially:

- Python
- Ollama
- `llama3.1:8b`
- `nomic-embed-text`

For the vector database, evaluate a lightweight option such as ChromaDB or FAISS and select the most appropriate one for this prototype.

Prefer a persistent local vector database.

The application should support:

- Document ingestion
- Embedding generation
- Persistent vector storage
- Semantic search
- Context construction
- Answer generation
- Source citations

The ingestion process should be separated from the question-answering process.

We should not regenerate all embeddings every time the application starts.

Implement a basic strategy to avoid unnecessarily reprocessing unchanged documents.

## 7. Expected User Experience

Initially, a simple command-line interface is sufficient.

Example:

```text
CCLAS RAG Assistant

Ask a question about CCLAS:
> What is CCLAS used for?

Answer:
CCLAS is ...

Sources:
- CCLAS Brochure, page X
- Official Documentation: [section title](URL)

Ask a question about CCLAS:
>
```

The answer should be readable, concise, and grounded in the retrieved context.

The system should also expose enough information to understand its retrieval behavior, including:

- Retrieved chunks
- Similarity scores
- Source metadata

This will help us evaluate and improve the RAG pipeline.

## 8. Development Workflow

Before implementing the application:

1. Inspect the existing project directory.
2. Verify Python and Ollama availability.
3. Verify that the required Ollama models are installed.
4. Inspect the PDF and determine the best extraction approach.
5. Analyze the structure of the official CCLAS documentation.
6. Propose a simple architecture.
7. Explain the main components and dependencies.
8. Identify potential challenges, especially documentation crawling, chunking, and source attribution.

Then implement the project incrementally.

For each implementation step:

- Explain what is being implemented.
- Explain why the component is necessary.
- Write clean and readable code.
- Test the component before moving forward.
- Avoid modifying unrelated files.
- Keep the implementation aligned with the initial architecture.

Do not merely generate code without validating whether it works.

## 9. Important RAG Principles

The system must distinguish between:

- Information contained in the knowledge base
- Information retrieved from the knowledge base
- Information generated by the LLM

The LLM should receive explicit instructions to answer using the retrieved context only.

Use a prompt that:

- Prevents unsupported claims
- Encourages precise technical answers
- Allows the model to acknowledge missing information
- Preserves source references
- Avoids confusing different Datamine products

We should also be able to inspect the retrieved context independently of the generated answer.

## 10. First Task

**Do not immediately generate the entire application.**

Start by analyzing the existing environment, the PDF, and the official CCLAS documentation.

Then provide:

1. A proposed architecture.
2. A recommended project structure.
3. A recommended dependency list.
4. An explanation of how PDF and website ingestion will work.
5. An explanation of the retrieval and generation pipeline.
6. A step-by-step implementation plan.
7. The main technical limitations of using `llama3.1:8b` and `nomic-embed-text` for this prototype.

Once the architecture is validated, we will implement the prototype step by step.

Keep the implementation practical and understandable. The objective is not simply to make a chatbot work, but to understand how a RAG system works and progressively improve its accuracy.