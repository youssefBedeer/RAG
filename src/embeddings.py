from src.custome_exception import logger, CustomException
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_huggingface import HuggingFaceEmbeddings
from typing import List, Any

class DocumentsEmbeddings:
    """
    A utility class for chunking documents and generating vector embeddings.

    This class handles the full pipeline of:
    1. Splitting raw documents into manageable text chunks using a recursive character-based splitter.
    2. Converting those chunks into vector embeddings using a HuggingFace sentence-transformer model.
    """

    def __init__(self, documents, chunk_size:int=1000, chunk_overlap:int=100, model_name:str = r"D:\Programming\ML\End-to-End\GenAi\HuggingFace\huggingface_models\unknown\sentence-similarity\sentence-transformers_all-MiniLM-L6-v2"):
        self.documents = documents
        self.chunk_size = chunk_size 
        self.chunk_overlap = chunk_overlap
        self.model = HuggingFaceEmbeddings(model_name=model_name)
    
    def _doc_chunks(self) -> List[Any]:
        """Turn all documents from data_loader stage to chunks"""
        logger.info(f"Chunking the documents...")
        
        try:
            text_splitter = RecursiveCharacterTextSplitter(chunk_size=self.chunk_size, chunk_overlap=self.chunk_overlap)
            chunks = text_splitter.split_documents(self.documents)
            
            # validate data 
            if not chunks:
                logger.warning(f"Failed to Chunk.")
                return 
            print("TYPE OF FIRST CHUNK:", type(chunks[0]))
            print("FIRST CHUNK:", chunks[0])
            print("NUMBER OF CHUNKS:", len(chunks))

            
            logger.info(f"Finished documents chunking with length of {len(chunks)} chunk.")
            texts = [chunk.page_content for chunk in chunks]
            metadata_list = [chunk.metadata for chunk in chunks]
            print(f"{50*'+'}{metadata_list}{50*'+'}")
            return texts, metadata_list
            
        except Exception as e:
            logger.exception(f"doc_chunks method Failed.")
            raise CustomException(e)

    
    def _chunks_embedding(self, texts):
        """Embeddings (turn text to vector representation) the chunks"""
        logger.info(f"Embedding the chunks...")
        
        try:
            embeddings = self.model.embed_documents(texts)
            
            # validate the embeddings 
            if not embeddings:
                logger.warning(f"Failed to Embedding.")
                return 
            
            logger.info(f"Finished Embeddings.")
            return embeddings            
            
        except Exception as e:
            logger.exception(f"chunks_embedding method Failed.")
            raise CustomException(e)
        
            
        
    def main(self):
        texts, metadata_list = self._doc_chunks()
        embeddings = self._chunks_embedding(texts=texts)
        return embeddings
        
        
