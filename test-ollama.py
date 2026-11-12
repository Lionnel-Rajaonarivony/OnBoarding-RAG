
import ollama

# Test embedding model
result = ollama.embed(
    model="nomic-embed-text",
    input="What is a System Analyst?"
)
embedding = result["embeddings"][0]
print(f"Vector dimensions: {len(embedding)}")   # should print 768
print(f"First 5 values:    {embedding[:5]}")

# Test LLM
response = ollama.chat(
    model="llama3.1:8b",
    messages=[{"role": "user", "content": "Say hello in one sentence."}]
)
print(f"\nLLM response: {response['message']['content']}")