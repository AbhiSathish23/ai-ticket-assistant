from app.config import client, collection


def get_embeddings(text):
    result = client.models.embed_content(
        model="gemini-embedding-001",
        contents=text
    )
    return result.embeddings[0].values

# Seed data if empty
tickets = [
    {"problem": "My laptop won't turn on",
     "solution": "Check power adapter, try removing battery and replugging"},
    {"problem": "Internet connection keeps dropping",
     "solution": "Restart router, update network drivers"},
    {"problem": "Cannot login to my account",
     "solution": "Reset password, clear browser cache and cookies"},
    {"problem": "Screen is flickering badly",
     "solution": "Update display drivers, check monitor cable connection"},
    {"problem": "Keyboard keys are not working",
     "solution": "Clean keyboard, check USB connection or replace batteries"}
]


def seed_tickets():
    if collection.count() == 0:
        for i, ticket in enumerate(tickets):
            collection.add(
                ids=[str(i)],
                embeddings=[get_embeddings(ticket["problem"])],
                documents=[ticket["problem"]],
                metadatas=[{"solution": ticket["solution"]}]
            )
        print("✅ Tickets seeded!")

def save_upload(contents, filename):
    with open(filename,"wb") as f:
        f.write(contents)
    return filename

def chunk_text(text, chunk_size, overlap):
    start = 0
    list_of_chunks = []
    while (text[start:start + chunk_size]):
        list_of_chunks.append(text[start:start + chunk_size])
        start += chunk_size - overlap
    return list_of_chunks