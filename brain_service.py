import os
import tempfile
from pypdf import PdfReader
from quivr_core import Brain
from quivr_core.rag.entities.config import RetrievalConfig


class BrainService:
    _instance = None
    _brain = None
    _retrieval_config = None
    
    @classmethod
    def get_instance(cls):
        if cls._instance is None:
            cls._instance = BrainService()
        return cls._instance
    
    def __init__(self):
        if BrainService._instance is not None:
            raise Exception("This class is a singleton!")
        else:
            self._initialize_brain()
            BrainService._instance = self
    
    def _initialize_brain(self):
        # Extract text from PDF
        pdf_path = '/Users/mtt/Documents/Test/quivr/VirtualTryAll.pdf'
        pdf_reader = PdfReader(pdf_path)
        text = ""
        for page in pdf_reader.pages:
            text += page.extract_text() or ""

        # Create temporary file with extracted text
        with tempfile.NamedTemporaryFile(
            mode="w", suffix=".txt", delete=False
        ) as temp_file:
            temp_file.write(text)
            temp_file.flush()
            temp_file_path = temp_file.name

        # Initialize brain with the file
        self._brain = Brain.from_files(name="my smart brain", file_paths=[temp_file_path])
        
        # Load retrieval config
        config_file_name = "./basic_rag_workflow.yaml"
        self._retrieval_config = RetrievalConfig.from_yaml(config_file_name)
    
    def ask_question(self, question):
        """Ask a question to the brain and return the answer"""
        if not self._brain:
            raise Exception("Brain not initialized")
        
        # Handle potential asyncio requirements by setting up a new event loop if needed
        import asyncio
        try:
            # Try to get the current event loop
            loop = asyncio.get_event_loop()
        except RuntimeError:
            # If there's no event loop in this thread, create and set a new one
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
        
        # Use the brain to get the answer
        response = self._brain.ask(question, retrieval_config=self._retrieval_config)
        return response.answer

# Initialize the singleton on module import
brain_service = BrainService.get_instance()