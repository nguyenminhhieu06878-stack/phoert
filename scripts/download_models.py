#!/usr/bin/env python3
"""
Script to download PhoBERT and other NLP models
"""
import os
from transformers import AutoTokenizer, AutoModel

def download_phobert():
    """Download PhoBERT model"""
    print("📥 Downloading PhoBERT model...")
    
    model_name = "vinai/phobert-base"
    save_path = "./nlp_models/phobert"
    
    try:
        # Download tokenizer
        print("  - Downloading tokenizer...")
        tokenizer = AutoTokenizer.from_pretrained(model_name)
        tokenizer.save_pretrained(save_path)
        
        # Download model
        print("  - Downloading model...")
        model = AutoModel.from_pretrained(model_name)
        model.save_pretrained(save_path)
        
        print("✅ PhoBERT downloaded successfully!")
        return True
    except Exception as e:
        print(f"❌ Error downloading PhoBERT: {e}")
        return False

def main():
    """Main function"""
    print("🚀 Vietnamese NLP Model Downloader")
    print("=" * 50)
    
    # Create directories
    os.makedirs("./nlp_models/phobert", exist_ok=True)
    os.makedirs("./nlp_models/ner", exist_ok=True)
    os.makedirs("./nlp_models/re", exist_ok=True)
    
    # Download PhoBERT
    success = download_phobert()
    
    if success:
        print("\n✅ All models downloaded successfully!")
        print("\nNote: For NER and RE models, you'll need to:")
        print("  1. Fine-tune PhoBERT on your labeled dataset")
        print("  2. Save the fine-tuned models to nlp_models/ner and nlp_models/re")
        print("  3. Or use the rule-based fallback methods")
    else:
        print("\n❌ Some models failed to download")
        print("Please check your internet connection and try again")

if __name__ == "__main__":
    main()
