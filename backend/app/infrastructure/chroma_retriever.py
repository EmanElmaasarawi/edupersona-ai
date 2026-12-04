"""استرجاع دلالي بـ ChromaDB. يعمل فقط مع requirements-chroma.txt."""
import hashlib

from domain.entities import Chunk, Lesson


class ChromaRetriever:
    def __init__(self, directory: str, model_name: str, max_distance: float = 0.75):
        import chromadb
        from chromadb.utils import embedding_functions

        self._client = chromadb.PersistentClient(path=directory)
        self._embed = embedding_functions.SentenceTransformerEmbeddingFunction(model_name=model_name)
        self._max_distance = max_distance
        self._collections: dict = {}

    def _collection(self, lesson: Lesson):
        if lesson.id not in self._collections:
            # الاسم يتغير عند تعديل المحتوى فيعاد الفهرس تلقائيا
            digest = hashlib.sha256(repr(lesson).encode("utf-8")).hexdigest()[:16]
            collection = self._client.get_or_create_collection(
                name=f"lesson-{digest}",
                embedding_function=self._embed,
                metadata={"hnsw:space": "cosine"},
            )
            collection.upsert(
                ids=[s.id for s in lesson.sections],
                documents=[f"{s.title}\n{s.content}" for s in lesson.sections],
            )
            self._collections[lesson.id] = collection
        return self._collections[lesson.id]

    def retrieve(self, lesson: Lesson, query: str, section_id: str, top_k: int) -> list[Chunk]:
        result = self._collection(lesson).query(
            query_texts=[query], n_results=min(top_k, len(lesson.sections))
        )
        chunks = []
        for found_id, distance in zip(result["ids"][0], result["distances"][0]):
            section = lesson.section(found_id)
            if section and distance <= self._max_distance:
                chunks.append(
                    Chunk(section.id, section.title, section.content, section.source, section.page)
                )
        return chunks
