#!/usr/bin/env python3
"""
Vector Store for RAG - stores and retrieves search results with embeddings.
Uses Chroma for local persistent vector database.
"""

import os
from datetime import datetime
from typing import Optional

import chromadb


class VectorStore:
    """Manages embeddings and retrieval of search results."""

    def __init__(self, persist_dir: str = "./vector_db"):
        """
        Initialize the vector store.

        Args:
            persist_dir: Directory to store the persistent database
        """
        self.persist_dir = persist_dir
        os.makedirs(persist_dir, exist_ok=True)

        # Initialize Chroma with persistent client (new API)
        self.client = chromadb.PersistentClient(path=persist_dir)

        # Get or create collection for search results
        self.collection = self.client.get_or_create_collection(
            name="search_results",
        )

    def store_search_result(
        self,
        query: str,
        url: str,
        content: str,
        source: str,
        result_id: Optional[str] = None,
    ) -> str:
        """
        Store a search result with embeddings.

        Args:
            query: The search query
            url: Source URL
            content: The page content
            source: Domain/source name
            result_id: Optional custom ID (auto-generated if not provided)

        Returns:
            The ID of the stored document
        """
        if not result_id:
            result_id = f"search_{datetime.now().isoformat()}_{hash(url) % 10000}"

        # Split content into chunks (Chroma will handle embedding)
        chunks = self._chunk_content(content, chunk_size=500, overlap=100)

        doc_ids = []
        for i, chunk in enumerate(chunks):
            chunk_id = f"{result_id}_{i}"
            doc_ids.append(chunk_id)

            self.collection.add(
                ids=[chunk_id],
                documents=[chunk],
                metadatas=[
                    {
                        "query": query,
                        "url": url,
                        "source": source,
                        "chunk_index": i,
                        "timestamp": datetime.now().isoformat(),
                    }
                ],
            )

        return result_id

    def retrieve_relevant_chunks(
        self, query: str, num_results: int = 5, similarity_threshold: float = 0.3
    ) -> list[dict]:
        """
        Retrieve the most relevant chunks for a query.

        Args:
            query: The query to find relevant content for
            num_results: Maximum number of results to return
            similarity_threshold: Minimum similarity score (0-1)

        Returns:
            List of dicts with content, source, url, and score
        """
        try:
            results = self.collection.query(
                query_texts=[query],
                n_results=num_results,
                include=["documents", "metadatas", "distances"],
            )

            if (
                not results
                or not results["documents"]
                or len(results["documents"]) == 0
            ):
                return []

            # Convert distances to similarity scores (1 - distance for cosine)
            chunks = []
            for doc, metadata, distance in zip(
                results["documents"][0],
                results["metadatas"][0] if results["metadatas"] else [],
                results["distances"][0] if results["distances"] else [],
            ):
                similarity = 1 - distance  # Convert distance to similarity

                if similarity >= similarity_threshold:
                    chunks.append(
                        {
                            "content": doc,
                            "source": metadata.get("source", "Unknown"),
                            "url": metadata.get("url", ""),
                            "query": metadata.get("query", ""),
                            "similarity": similarity,
                            "timestamp": metadata.get("timestamp", ""),
                        }
                    )

            return chunks

        except Exception as e:
            print(f"Error retrieving chunks: {e}")
            return []

    def get_all_sources(self) -> list[dict]:
        """Get all stored sources with their URLs."""
        try:
            results = self.collection.get(include=["metadatas"])
            unique_sources = {}

            for metadata in results["metadatas"] or []:
                key = metadata.get("url", "")
                if key and key not in unique_sources:
                    unique_sources[key] = {
                        "url": metadata.get("url", ""),
                        "source": metadata.get("source", ""),
                        "stored": metadata.get("timestamp", ""),
                    }

            return list(unique_sources.values())

        except Exception:
            return []

    def clear_old_results(self, hours: int = 24) -> int:
        """
        Remove search results older than specified hours.

        Args:
            hours: Age threshold in hours

        Returns:
            Number of documents deleted
        """
        try:
            from datetime import timedelta

            cutoff_time = datetime.now() - timedelta(hours=hours)
            cutoff_str = cutoff_time.isoformat()

            results = self.collection.get(include=["metadatas"])
            ids_to_delete = []

            for doc_id, metadata in zip(results["ids"], results["metadatas"]):
                timestamp_str = metadata.get("timestamp", "")
                if timestamp_str < cutoff_str:
                    ids_to_delete.append(doc_id)

            if ids_to_delete:
                self.collection.delete(ids=ids_to_delete)

            return len(ids_to_delete)

        except Exception as e:
            print(f"Error clearing old results: {e}")
            return 0

    def clear_all(self) -> None:
        """Clear all stored results."""
        try:
            self.client.delete_collection(name="search_results")
            self.collection = self.client.get_or_create_collection(
                name="search_results",
                metadata={"hnsw:space": "cosine"},
            )
        except Exception as e:
            print(f"Error clearing database: {e}")

    @staticmethod
    def _chunk_content(
        content: str, chunk_size: int = 500, overlap: int = 100
    ) -> list[str]:
        """
        Split content into overlapping chunks for better retrieval.

        Args:
            content: Content to chunk
            chunk_size: Size of each chunk
            overlap: Number of overlapping characters between chunks

        Returns:
            List of content chunks
        """
        if len(content) <= chunk_size:
            return [content]

        chunks = []
        start = 0

        while start < len(content):
            end = start + chunk_size
            chunk = content[start:end]

            # Try to break at a sentence boundary
            if end < len(content):
                last_period = chunk.rfind(".")
                last_newline = chunk.rfind("\n")
                break_point = max(last_period, last_newline)

                if break_point > chunk_size * 0.7:  # Only if it's reasonably close
                    end = start + break_point + 1
                    chunk = content[start:end]

            chunks.append(chunk.strip())
            start = end - overlap

        return chunks


# Global instance
_vector_store: Optional[VectorStore] = None


def get_vector_store(persist_dir: str = "./vector_db") -> VectorStore:
    """Get or create the global vector store instance."""
    global _vector_store
    if _vector_store is None:
        _vector_store = VectorStore(persist_dir)
    return _vector_store


def reset_vector_store() -> None:
    """Reset the global vector store instance."""
    global _vector_store
    _vector_store = None
