import os
import sys
from pathlib import Path
from typing import List
from ingestion_pipeline import IngestionPipeline
from retrieval_pipeline import RetrievalPipeline
from code_analyzer import CodeAnalyzer
from config import Config
import argparse

class CodeRAGApplication:
    """Main application class for Code RAG"""
    
    def __init__(self):
        self.ingestion_pipeline = None
        self.retrieval_pipeline = None
        self.code_analyzer = None
    
    def setup(self, force_reingest: bool = False):
        """Set up the application"""
        print("Setting up Code RAG Application...")
        
        # Run ingestion if needed
        if force_reingest or not Path(Config.VECTOR_STORE_PATH).exists():
            print("Running ingestion pipeline...")
            self.ingestion_pipeline = IngestionPipeline()
            self.ingestion_pipeline.run(force_recreate=force_reingest)
        else:
            print("Using existing vector store...")
        
        # Initialize retrieval pipeline
        print("Initializing retrieval pipeline...")
        self.retrieval_pipeline = RetrievalPipeline(model_name="codellama")
        self.code_analyzer = CodeAnalyzer(self.retrieval_pipeline)
        
        print("Setup complete!")
    
    def interactive_mode(self):
        """Run in interactive query mode"""
        print("\n" + "=" * 50)
        print("Code RAG - Interactive Mode")
        print("Enter your queries about the codebase")
        print("Type 'exit' to quit, 'help' for commands")
        print("=" * 50)
        
        while True:
            try:
                query = input("\nQuery: ").strip()
                
                if query.lower() == 'exit':
                    print("Goodbye!")
                    break
                elif query.lower() == 'help':
                    self._show_help()
                    continue
                elif query.lower() == 'reingest':
                    self.setup(force_reingest=True)
                    continue
                
                if query:
                    result = self.retrieval_pipeline.query(query)
                    
                    print("\n" + "-" * 50)
                    print("ANSWER:")
                    print("-" * 50)
                    print(result['answer'])
                    
                    if result.get('sources'):
                        print("\nSOURCES:")
                        print("-" * 50)
                        for i, source in enumerate(result['sources'], 1):
                            print(f"{i}. File: {source['file']}")
                            print(f"   Preview: {source['content_preview']}")
                            print()
                    
            except KeyboardInterrupt:
                print("\n\nExiting...")
                break
            except Exception as e:
                print(f"Error: {e}")

    
    def batch_query(self, queries: List[str]):
        """Run batch queries"""
        results = []
        for query in queries:
            print(f"\nProcessing: {query}")
            result = self.retrieval_pipeline.query(query)
            results.append(result)
            
            print(f"Answer: {result['answer'][:100]}...")
            print(f"Sources found: {len(result['sources'])}")
        
        return results

def main():
    parser = argparse.ArgumentParser(description="Code RAG Application")
    parser.add_argument(
        '--ingest',
        action='store_true',
        help='Run ingestion pipeline'
    )
    parser.add_argument(
        '--query',
        type=str,
        help='Run a single query'
    )
    parser.add_argument(
        '--interactive',
        action='store_true',
        help='Run in interactive mode'
    )
    parser.add_argument(
        '--code-dir',
        type=str,
        default=Config.CODE_DIR,
        help='Directory containing code files'
    )
    
    args = parser.parse_args()
    
    if args.code_dir != Config.CODE_DIR:
        Config.CODE_DIR = args.code_dir
    
    app = CodeRAGApplication()

    if args.ingest:
        app.setup(force_reingest=True)
    if args.query:
        app.setup()
        result = app.retrieval_pipeline.query(args.query)
        print("\nQuery:", args.query)
        print("\nAnswer:", result['answer'])
        if result['sources']:
            print("\nSources:")
            for source in result['sources']:
                print(f"  - {source['file']}")

    elif args.interactive:
        app.setup()
        app.interactive_mode()

    else:
        app.setup()
        app.interactive_mode()

if __name__ == "__main__":
    main()
    