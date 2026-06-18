import faiss
import numpy as np

class VectorStore:

    def __init__(self, dimension):

        self.index = faiss.IndexFlatL2(dimension)

        self.chunks = []

    def add(self, embeddings, chunks):

        vectors = np.array(
            embeddings,
            dtype="float32"
        )

        self.index.add(vectors)

        self.chunks.extend(chunks)

    def search(self, query_embedding, k=3):

        query = np.array(
            [query_embedding],
            dtype="float32"
        )

        distances, indices = self.index.search(
            query,
            k
        )

        results = []

        for idx in indices[0]:
            results.append(
                self.chunks[idx]
            )

        return results