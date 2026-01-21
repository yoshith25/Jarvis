"""
Demo workflow for Jarvis - Personal AI Assistant
This script demonstrates the complete RAG pipeline
"""
import asyncio
from backend.rag.pipeline import RAGPipeline
from backend.utils.file_processor import process_document
from backend.vectordb.pinecone_manager import PineconeManager
import tempfile
import os

async def demo_workflow():
    """
    Demonstrate the complete Jarvis workflow:
    1. Process a document
    2. Store embeddings in vector database
    3. Query the system with questions
    """
    print("🤖 Starting Jarvis Demo Workflow")
    print("=" * 50)
    
    # Initialize components
    rag_pipeline = RAGPipeline()
    pinecone_manager = PineconeManager()
    
    # Sample document content
    sample_document = """
    # Artificial Intelligence Overview
    
    ## What is AI?
    Artificial Intelligence (AI) refers to the simulation of human intelligence in machines that are programmed to think like humans and mimic their actions. The term may also be applied to any machine that exhibits traits associated with a human mind such as learning and problem-solving.
    
    ## Types of AI
    - Narrow AI: Designed for specific tasks (e.g., facial recognition, internet searches)
    - General AI: Hypothetical AI that possesses the full range of human cognitive abilities
    - Super AI: AI that surpasses human intelligence in all aspects
    
    ## Machine Learning
    Machine Learning is a subset of AI that enables computers to learn and improve from experience without being explicitly programmed. It focuses on the development of computer programs that can access data and use it to learn for themselves.
    
    ### Supervised Learning
    Uses labeled datasets to train algorithms to classify data or predict outcomes accurately.
    
    ### Unsupervised Learning
    Uses machine learning algorithms to analyze and cluster unlabeled datasets.
    
    ## Neural Networks
    Neural networks are a series of algorithms that mimic the operations of a human brain to recognize relationships between vast amounts of data.
    """
    
    print("📝 Processing sample document...")
    
    # Create a temporary file with the sample content
    with tempfile.NamedTemporaryFile(mode='w', suffix='.txt', delete=False) as temp_file:
        temp_file.write(sample_document)
        temp_file_path = temp_file.name
    
    try:
        # Simulate file upload processing
        class MockFile:
            def __init__(self, path):
                self.filename = os.path.basename(path)
                self.path = path
                
            async def read(self):
                with open(self.path, 'r') as f:
                    return f.read()
                    
            async def seek(self, pos):
                pass  # Mock implementation
        
        mock_file = MockFile(temp_file_path)
        
        # Process the document
        chunks = await process_document(mock_file)
        print(f"✅ Document processed into {len(chunks)} chunks")
        
        # Store embeddings in Pinecone
        await pinecone_manager.store_embeddings(chunks, "sample_ai_document.txt")
        print("💾 Embeddings stored in vector database")
        
        print("\n❓ Asking questions to Jarvis...")
        print("-" * 30)
        
        # Test questions
        questions = [
            "What is artificial intelligence?",
            "What are the different types of AI?",
            "Explain machine learning",
            "What is supervised learning?"
        ]
        
        for i, question in enumerate(questions, 1):
            print(f"\nQ{i}: {question}")
            response = await rag_pipeline.process_query(question, session_id=f"demo_session_{i}")
            print(f"A{i}: {response[:200]}..." if len(response) > 200 else f"A{i}: {response}")
            print()
        
        print("🎉 Demo workflow completed successfully!")
        
    except Exception as e:
        print(f"❌ Error in demo workflow: {str(e)}")
        import traceback
        traceback.print_exc()
    
    finally:
        # Clean up temp file
        os.unlink(temp_file_path)

if __name__ == "__main__":
    asyncio.run(demo_workflow())