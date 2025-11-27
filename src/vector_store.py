import chromadb
from chromadb.config import DEFAULT_TENANT, DEFAULT_DATABASE, Settings
import os
from src.custome_exception import logger , CustomException
from src.embeddings import DocumentsEmbeddings
from pprint import pprint


class VectorStore:
    """
    Manages storage, retrieval, and persistence of document embeddings
    """

    def __init__(
        self,
        texts,
        metadata_list,
        embedded_chunks,
        persist_path=r"data/vector_store",
        # metadata_fields=None,
        collection_name= "my_collection"
    ):
        self.texts = texts
        self.metadata_list = metadata_list
        self.embedded_chunks = embedded_chunks
        self.persist_path = persist_path
        self.collection_name= collection_name
        
        self.client = None 
        self.collection = None

    
    def _initialize_store(self):
        """Create or load the vector store."""
        try:
            
            # create persist chroma client
            os.makedirs(self.persist_path, exist_ok=True)
            self.client = chromadb.PersistentClient(
                path=self.persist_path,
                settings=Settings(),
                tenant=DEFAULT_TENANT,
                database=DEFAULT_DATABASE,
            )
            
            # get or create collection
            self.collection = self.client.get_or_create_collection(name=self.collection_name)
            
            logger.info(f"Vector store initialized. Collection: {self.collection_name}")
            logger.info(f"Existing documents in collection: {self.collection.count()}")
            
            return self.collection
            
        except Exception as e:
            logger.exception(f"Failed initializing vector store")
            raise CustomException(e)
            
            

    def add_to_store(self,  metadata_list=None):
        """Insert chunks + embeddings into the index."""
        try:
                
            if self.collection is None:
                raise CustomException("Vector store not initialized. Call _initialize_store() first.")     
            
            # Ensure metadata exists
            if metadata_list is None:
                metadata_list = [{} for _ in self.texts]
            
            # create IDs for each chunk 
            ids = [f"id_{i}" for i in range(len(self.texts))]
            
            # insert into chroma 

            self.collection.add(
                documents = self.texts,
                embeddings = self.embedded_chunks,
                ids = ids,
                metadatas=metadata_list
                
            )
            
            
            logger.info("Chunks successfully added to vector store.")
            

        except Exception as e:
            logger.exception(f"Failed initializing vector store")
            raise CustomException(e)
        
        
    def similarity_search(self, query: str, k: int = 5):
        """Search the stored vectors using text query."""
        response = self.collection.query(
            query_texts=[query], 
            n_results=k  
        )
        
        print("\n" + "="*70)
        print("🔎 TEXT SIMILARITY SEARCH RESULTS")
        print("="*70)
        print(f"Query: '{query}'")
        print(f"Top {k} Results:\n")
        
        if response and 'documents' in response:
            for i, (doc, metadata, distance) in enumerate(zip(
                response['documents'][0],
                response['metadatas'][0],
                response['distances'][0]
            ), 1):
                print(f"\n📄 Result {i}:")
                print(f"   Distance: {distance:.4f}")
                print(f"   Metadata: {metadata}")
                print(f"   Document: {doc[:200]}...")  # First 200 chars
                print("-" * 70)
        else:
            print("   No results found.")
        
        print("="*70 + "\n")
        
        logger.info(f"Similarity search for '{query}' completed with {len(response.get('ids', [[]])[0])} results")
        return response




    def search_by_vector(self, vector, k=5):
        """Search using a raw embedding vector."""
        response = self.collection.query(
            query_embeddings=[vector], 
            n_results=k
        )
        
        print("\n" + "="*50)
        print("SEARCH BY VECTOR RESULTS")
        print("="*50)
        pprint(response, indent=2, width=100)
        print("="*50 + "\n")
        
        logger.info(f"Search by vector completed with {len(response.get('ids', [[]])[0])} results")
        return response
        
        
    def main(self):
        self._initialize_store()
        self.add_to_store(metadata_list=self.metadata_list)
        
        return self


if __name__ == "__main__":
    embeddings = DocumentsEmbeddings() 
    chunks = embeddings._doc_chunks()
    embedded_chunks = embeddings._chunks_embedding(chunks=chunks)
    vector_store = VectorStore().main()
    