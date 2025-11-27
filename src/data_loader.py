from pathlib import Path
from src.custome_exception import CustomException, logger
from langchain_community.document_loaders import TextLoader,PyMuPDFLoader,UnstructuredExcelLoader,JSONLoader,Docx2txtLoader,CSVLoader,DirectoryLoader


class LoadDocuments:
    def __init__(self):
        self.data_path = Path(r"D:\Programming\ML\Agentic Ai course\RAG\data")
        self.documents = []
        
    def _generic_loader(self, pattern: str, loader_cls, file_type:str):
        """Generic Loader For All Kinds Of files"""
        
        logger.info(f"Loading {file_type} files...")
        
        try:
            loader = DirectoryLoader(
                path= self.data_path,
                glob= pattern,
                loader_cls=loader_cls
            )
            
            docs = loader.load() 
            
            # validate data 
            if not docs:
                logger.warning(f"No {file_type} files found in: {self.data_path}")
                return
                
            # log unique sources 
            seen = set() 
            for doc in docs:
                src = doc.metadata.get("source","unknown")
                if src not in seen:
                    logger.info(f"Loaded file: {src}")
                    seen.add(src)
                    
            self.documents.extend(docs)
            
            logger.info(f"Finished loading {file_type} files.")
            
        except Exception as e:
            logger.exception(f"Failed loading {file_type} files.")
            raise CustomException(e)
            
    

    def main(self):
        self._generic_loader("**/*.txt", TextLoader, "text")
        self._generic_loader("**/*.pdf", PyMuPDFLoader, "pdf")
        self._generic_loader("**/*.docx", Docx2txtLoader, "docx")
        self._generic_loader("**/*.xlsx", UnstructuredExcelLoader, "xlsx")
        self._generic_loader("**/*.csv", CSVLoader, "csv")
        self._generic_loader("**/*.json", JSONLoader, "json")
        
        return self.documents
    
if __name__ == '__main__':
    load_docs = LoadDocuments().main()
    