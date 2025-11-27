from src.custome_exception import logging, CustomException
from src.data_loader import LoadDocuments
from src.embeddings import DocumentsEmbeddings
from src.vector_store import VectorStore




STAGE_NAME = "Data Ingestion stage"
try:
    logging.info(f"\n{'>'*20} stage {STAGE_NAME} started {'<'*20}\n")
    documents = LoadDocuments().main() 

    logging.info(f"\n{'>'*20} stage {STAGE_NAME} completed {'<'*20}\n")

except Exception as e:
    raise CustomException(e)


STAGE_NAME = "Data Embeddings stage"
try:
    logging.info(f"\n{'>'*20} stage {STAGE_NAME} started {'<'*20}\n")
    embeddings = DocumentsEmbeddings(documents=documents)
    texts, metadata_list = embeddings._doc_chunks()
    embedded_chunks = embeddings._chunks_embedding(texts=texts)

    logging.info(f"\n{'>'*20} stage {STAGE_NAME} completed {'<'*20}\n")

except Exception as e:
    raise CustomException(e)


STAGE_NAME = "Vector Store stage"
try:
    logging.info(f"\n{'>'*20} stage {STAGE_NAME} started {'<'*20}\n")
    vector_store = VectorStore(texts=texts, metadata_list=metadata_list, embedded_chunks=embedded_chunks).main()
    vector_store.similarity_search(query="Machine Learning Basics")

    logging.info(f"\n{'>'*20} stage {STAGE_NAME} completed {'<'*20}\n")

except Exception as e:
    raise CustomException(e)





