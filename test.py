
import os

import tempfile
from pypdf import PdfReader
from quivr_core import Brain
from rich.console import Console
from rich.panel import Panel
from rich.prompt import Prompt
from quivr_core.rag.entities.config import RetrievalConfig
import csv
import os.path

# Import optional dependencies with fallbacks
try:
    import pandas as pd
    PANDAS_AVAILABLE = True
except ImportError:
    PANDAS_AVAILABLE = False
    print("Warning: pandas not installed. Excel file support will be limited.")

try:
    import docx2txt
    DOCX2TXT_AVAILABLE = True
except ImportError:
    DOCX2TXT_AVAILABLE = False
    print("Warning: docx2txt not installed. DOCX file support will be limited.")

# Function to extract text from PDF
def extract_text_from_pdf(file_path):
    try:
        pdf_reader = PdfReader(file_path)
        text = ""
        for page in pdf_reader.pages:
            text += page.extract_text() or ""
        return text
    except Exception as e:
        return f"Error extracting text from PDF: {str(e)}"

# Function to extract text from DOCX
def extract_text_from_docx(file_path):
    if DOCX2TXT_AVAILABLE:
        try:
            return docx2txt.process(file_path)
        except Exception as e:
            return f"Error extracting text from DOCX: {str(e)}"
    else:
        return "DOCX support requires docx2txt package. Install with: pip install docx2txt"

# Function to extract text from DOC
def extract_text_from_doc(file_path):
    # For DOC files, we'd ideally use a library like pywin32 or antiword
    return "DOC file support requires additional libraries. Convert to DOCX or TXT for better support."

# Function to extract text from CSV
def extract_text_from_csv(file_path):
    try:
        text = ""
        with open(file_path, 'r', encoding='utf-8') as file:
            csv_reader = csv.reader(file)
            for row in csv_reader:
                text += ", ".join(row) + "\n"
        return text
    except Exception as e:
        return f"Error extracting text from CSV: {str(e)}"

# Function to extract text from Excel
def extract_text_from_excel(file_path):
    if PANDAS_AVAILABLE:
        try:
            df = pd.read_excel(file_path)
            return df.to_string()
        except Exception as e:
            return f"Error extracting text from Excel: {str(e)}"
    else:
        return "Excel support requires pandas and openpyxl packages. Install with: pip install pandas openpyxl"

# Function to extract text from TXT
def extract_text_from_txt(file_path):
    try:
        with open(file_path, 'r', encoding='utf-8') as file:
            return file.read()
    except Exception as e:
        return f"Error extracting text from TXT: {str(e)}"

# Function to extract text based on file extension
def extract_text_from_file(file_path):
    _, file_extension = os.path.splitext(file_path.lower())
    
    if file_extension == '.pdf':
        return extract_text_from_pdf(file_path)
    elif file_extension == '.docx':
        return extract_text_from_docx(file_path)
    elif file_extension == '.doc':
        return extract_text_from_doc(file_path)
    elif file_extension == '.csv':
        return extract_text_from_csv(file_path)
    elif file_extension in ['.xls', '.xlsx']:
        return extract_text_from_excel(file_path)
    elif file_extension == '.txt':
        return extract_text_from_txt(file_path)
    else:
        return f"Unsupported file type: {file_extension}"

# List of files to process
files = [
    '/Users/mtt/Documents/Test/quivr/VirtualTryAll.pdf',
    # '/Users/mtt/Documents/Test/quivr/trade.pdf',
    '/Users/mtt/Documents/Test/quivr/trade.txt',
    # Add your doc, docx, csv, excel files here
]

# Process each file and create temporary text files
temp_file_paths = []
for file_path in files:
    try:
        text = extract_text_from_file(file_path)
        print(f'--------> {os.path.basename(file_path)} preview: {text[:50]}')  # Print preview of each file
        
        # Create temporary file with extracted text
        with tempfile.NamedTemporaryFile(
            mode="w", suffix=".txt", delete=False
        ) as temp_file:
            temp_file.write(text)
            temp_file.flush()
            temp_file_paths.append(temp_file.name)
    except Exception as e:
        print(f"Error processing {file_path}: {str(e)}")

# Create brain with all temporary files
brain = Brain.from_files(name = "my smart brain",
                        file_paths = temp_file_paths,
                        )

brain.print_info()

config_file_name = "./basic_rag_workflow.yaml"

retrieval_config = RetrievalConfig.from_yaml(config_file_name)

console = Console()
console.print(Panel.fit("Ask your brain !", style="bold magenta"))

while True:
    # Get user input
    question = Prompt.ask("[bold cyan]Question[/bold cyan]")

    # Check if user wants to exit
    if question.lower() == "exit":
        console.print(Panel("Goodbye!", style="bold yellow"))
        break

    answer = brain.ask(question, retrieval_config=retrieval_config)
    # Print the answer with typing effect
    console.print(f"[bold green]Quivr Assistant[/bold green]: {answer.answer}")

    console.print("-" * console.width)

brain.print_info()