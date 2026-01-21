import PyPDF2
from docx import Document
from typing import List, Dict
import asyncio
from embeddings.generator import EmbeddingGenerator

async def process_document(file) -> List[Dict]:
    """
    Process uploaded document and return chunks with embeddings
    Supports PDF and TXT files
    """
    try:
        # Read file content based on type
        content = ""
        if file.filename.lower().endswith('.pdf'):
            content = await _extract_pdf_text(file)
        elif file.filename.lower().endswith('.txt'):
            content = await _extract_txt_text(file)
        elif file.filename.lower().endswith('.docx'):
            content = await _extract_docx_text(file)
        else:
            raise ValueError(f"Unsupported file type: {file.filename}")
        
        # Split content into chunks
        chunks = _split_into_chunks(content, chunk_size=1000, overlap=100)
        
        # Generate embeddings for each chunk
        embedding_generator = EmbeddingGenerator()
        embeddings = embedding_generator.generate_embeddings_batch([chunk for chunk in chunks])
        
        # Create structured data with text and embeddings
        result = []
        for i, (chunk, embedding) in enumerate(zip(chunks, embeddings)):
            result.append({
                'text': chunk,
                'embedding': embedding,
                'chunk_id': i
            })
        
        return result
        
    except Exception as e:
        raise Exception(f"Error processing document: {str(e)}")

async def _extract_pdf_text(file) -> str:
    """
    Extract text from PDF file
    """
    try:
        # Read file as bytes
        file_bytes = await file.read()
        await file.seek(0)  # Reset file pointer
        
        # Extract text from PDF
        from io import BytesIO
        pdf_reader = PyPDF2.PdfReader(BytesIO(file_bytes))
        text = ""
        for page in pdf_reader.pages:
            text += page.extract_text() + "\n"
        
        return text
    except Exception as e:
        raise Exception(f"Error extracting PDF text: {str(e)}")

async def _extract_txt_text(file) -> str:
    """
    Extract text from TXT file
    """
    try:
        # Read file content
        content = await file.read()
        await file.seek(0)  # Reset file pointer
        
        # Decode content
        if isinstance(content, bytes):
            text = content.decode('utf-8')
        else:
            text = content
        
        return text
    except Exception as e:
        raise Exception(f"Error extracting TXT text: {str(e)}")

async def _extract_docx_text(file) -> str:
    """
    Extract text from DOCX file
    """
    try:
        # Read file as bytes
        file_bytes = await file.read()
        await file.seek(0)  # Reset file pointer
        
        # Extract text from DOCX
        from io import BytesIO
        doc = Document(BytesIO(file_bytes))
        paragraphs = [p.text for p in doc.paragraphs if p.text]
        text = "\n".join(paragraphs)
        
        return text
    except Exception as e:
        raise Exception(f"Error extracting DOCX text: {str(e)}")

def _split_into_chunks(text: str, chunk_size: int = 1000, overlap: int = 100) -> List[str]:
    """
    Split text into overlapping chunks
    """
    if len(text) <= chunk_size:
        return [text]
    
    chunks = []
    start = 0
    
    while start < len(text):
        end = start + chunk_size
        chunk = text[start:end]
        chunks.append(chunk)
        
        # Move start position by (chunk_size - overlap) to create overlapping chunks
        start = end - overlap
        
        # Handle case where remaining text is smaller than overlap
        if len(text) - end < overlap:
            break
    
    # Ensure the last part of the text is included even if it's smaller than chunk_size
    if start < len(text):
        chunk = text[start:]
        if len(chunk.strip()) > 0:  # Only add non-empty chunks
            chunks.append(chunk)
    
    return chunks