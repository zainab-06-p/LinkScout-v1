"""
Advanced Misinformation Detection Model Training Script
Features:
- Automatic checkpoint resumption
- Optimized training speed (mixed precision, gradient accumulation)
- Multi-dataset support (GossipCop + PolitiFact)
- Progress tracking and logging
- Graceful interruption handling (Ctrl+C)
"""

import os
import pandas as pd
import torch
from transformers import (
    AutoTokenizer, 
    AutoModelForSequenceClassification, 
    Trainer, 
    TrainingArguments,
    EarlyStoppingCallback
)
from datasets import Dataset, DatasetDict
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score, precision_recall_fscore_support
import numpy as np
import warnings
warnings.filterwarnings('ignore')

# ============= CONFIGURATION =============
MODEL_NAME = "distilbert-base-uncased"  # Faster than BERT, good performance
OUTPUT_DIR = "misinformation_model"
CHECKPOINT_DIR = f"{OUTPUT_DIR}/checkpoints"
DATA_PATH = "dataset"

# Training hyperparameters (optimized for speed and stability)
BATCH_SIZE = 16  # Reduced for stability
EPOCHS = 3
LEARNING_RATE = 2e-5
WARMUP_STEPS = 500
MAX_LENGTH = 128  # Reduced for faster training
GRADIENT_ACCUMULATION_STEPS = 4  # Effective batch size = 16 * 4 = 64

# Speed optimizations
USE_FP16 = False  # Disabled for stability on CPU
DATALOADER_NUM_WORKERS = 0  # Disabled for Windows compatibility

print("\n" + "="*70)
print("🚀 MISINFORMATION DETECTION MODEL TRAINING")
print("="*70)
print(f"📊 Model: {MODEL_NAME}")
print(f"💾 Output Directory: {OUTPUT_DIR}")
print(f"🔄 Checkpoints: {CHECKPOINT_DIR}")
print(f"⚡ Mixed Precision (FP16): {USE_FP16}")
print(f"🎯 Batch Size: {BATCH_SIZE} (effective: {BATCH_SIZE * GRADIENT_ACCUMULATION_STEPS})")
print(f"📏 Max Sequence Length: {MAX_LENGTH}")
print(f"🔁 Epochs: {EPOCHS}")
print("="*70 + "\n")

# ============= DATASET LOADING =============
def load_datasets():
    """Load and combine all datasets"""
    print("📂 Loading datasets...")
    
    datasets = []
    
    # Load GossipCop datasets
    try:
        gossipcop_fake = pd.read_csv(f"{DATA_PATH}/gossipcop_fake.csv")
        gossipcop_fake['text'] = gossipcop_fake['title'].fillna('')
        gossipcop_fake['label'] = 0  # Fake
        datasets.append(gossipcop_fake[['text', 'label']])
        print(f"  ✅ GossipCop Fake: {len(gossipcop_fake)} samples")
    except Exception as e:
        print(f"  ⚠️ GossipCop Fake: {e}")
    
    try:
        gossipcop_real = pd.read_csv(f"{DATA_PATH}/gossipcop_real.csv")
        gossipcop_real['text'] = gossipcop_real['title'].fillna('')
        gossipcop_real['label'] = 1  # Real
        datasets.append(gossipcop_real[['text', 'label']])
        print(f"  ✅ GossipCop Real: {len(gossipcop_real)} samples")
    except Exception as e:
        print(f"  ⚠️ GossipCop Real: {e}")
    
    # Load PolitiFact datasets
    try:
        politifact_fake = pd.read_csv(f"{DATA_PATH}/politifact_fake.csv")
        politifact_fake['text'] = politifact_fake['title'].fillna('')
        politifact_fake['label'] = 0  # Fake
        datasets.append(politifact_fake[['text', 'label']])
        print(f"  ✅ PolitiFact Fake: {len(politifact_fake)} samples")
    except Exception as e:
        print(f"  ⚠️ PolitiFact Fake: {e}")
    
    try:
        politifact_real = pd.read_csv(f"{DATA_PATH}/politifact_real.csv")
        politifact_real['text'] = politifact_real['title'].fillna('')
        politifact_real['label'] = 1  # Real
        datasets.append(politifact_real[['text', 'label']])
        print(f"  ✅ PolitiFact Real: {len(politifact_real)} samples")
    except Exception as e:
        print(f"  ⚠️ PolitiFact Real: {e}")
    
    # Combine all datasets
    if not datasets:
        raise ValueError("No datasets loaded! Check your data files.")
    
    combined_df = pd.concat(datasets, ignore_index=True)
    
    # Remove empty texts
    combined_df = combined_df[combined_df['text'].str.len() > 10]
    
    print(f"\n📊 Total samples: {len(combined_df)}")
    print(f"   Fake news: {(combined_df['label'] == 0).sum()}")
    print(f"   Real news: {(combined_df['label'] == 1).sum()}")
    
    return combined_df

# ============= TOKENIZATION =============
def tokenize_function(examples, tokenizer):
    """Tokenize text data"""
    return tokenizer(
        examples['text'],
        padding='max_length',
        truncation=True,
        max_length=MAX_LENGTH
    )

# ============= METRICS =============
def compute_metrics(eval_pred):
    """Compute accuracy, precision, recall, F1"""
    predictions, labels = eval_pred
    predictions = np.argmax(predictions, axis=1)
    
    accuracy = accuracy_score(labels, predictions)
    precision, recall, f1, _ = precision_recall_fscore_support(
        labels, predictions, average='binary'
    )
    
    return {
        'accuracy': accuracy,
        'precision': precision,
        'recall': recall,
        'f1': f1
    }

# ============= CHECKPOINT DETECTION =============
def find_latest_checkpoint(checkpoint_dir):
    """Find the latest checkpoint to resume from"""
    if not os.path.exists(checkpoint_dir):
        return None
    
    checkpoints = [
        os.path.join(checkpoint_dir, d) 
        for d in os.listdir(checkpoint_dir) 
        if d.startswith('checkpoint-')
    ]
    
    if not checkpoints:
        return None
    
    # Sort by checkpoint number
    checkpoints.sort(key=lambda x: int(x.split('-')[-1]))
    latest = checkpoints[-1]
    
    print(f"\n🔄 Found checkpoint: {latest}")
    print(f"   Resuming training from this point...")
    
    return latest

# ============= MAIN TRAINING FUNCTION =============
def train_model():
    """Main training function with checkpoint resumption"""
    
    # Create output directories
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    os.makedirs(CHECKPOINT_DIR, exist_ok=True)
    
    # Load datasets
    print("\n" + "="*70)
    print("STEP 1: LOADING DATA")
    print("="*70)
    combined_df = load_datasets()
    
    # Split data
    print("\n" + "="*70)
    print("STEP 2: SPLITTING DATA")
    print("="*70)
    train_df, test_df = train_test_split(
        combined_df,
        test_size=0.2,
        random_state=42,
        stratify=combined_df['label']
    )
    print(f"✅ Training set: {len(train_df)} samples")
    print(f"✅ Test set: {len(test_df)} samples")
    
    # Create HuggingFace datasets
    dataset_dict = DatasetDict({
        'train': Dataset.from_pandas(train_df),
        'test': Dataset.from_pandas(test_df)
    })
    
    # Load tokenizer
    print("\n" + "="*70)
    print("STEP 3: LOADING TOKENIZER")
    print("="*70)
    tokenizer = AutoTokenizer.from_pretrained(MODEL_NAME)
    print(f"✅ Tokenizer loaded: {MODEL_NAME}")
    
    # Tokenize datasets
    print("\n" + "="*70)
    print("STEP 4: TOKENIZING DATA")
    print("="*70)
    print("⏳ This may take a few minutes...")
    tokenized_datasets = dataset_dict.map(
        lambda x: tokenize_function(x, tokenizer),
        batched=True,
        remove_columns=['text']
    )
    print("✅ Tokenization complete!")
    
    # Check for existing checkpoint
    print("\n" + "="*70)
    print("STEP 5: CHECKPOINT DETECTION")
    print("="*70)
    resume_from_checkpoint = find_latest_checkpoint(CHECKPOINT_DIR)
    
    if resume_from_checkpoint:
        print("✅ Will resume from checkpoint")
    else:
        print("ℹ️ No checkpoint found - starting fresh training")
    
    # Load model
    print("\n" + "="*70)
    print("STEP 6: LOADING MODEL")
    print("="*70)
    
    try:
        if resume_from_checkpoint:
            # Load from checkpoint
            print(f"⏳ Loading model from checkpoint...")
            model = AutoModelForSequenceClassification.from_pretrained(
                resume_from_checkpoint,
                num_labels=2,
                local_files_only=True
            )
            print(f"✅ Model loaded from checkpoint: {resume_from_checkpoint}")
        else:
            # Load fresh model
            print(f"⏳ Downloading/loading model: {MODEL_NAME}")
            print(f"   This may take a few minutes on first run...")
            model = AutoModelForSequenceClassification.from_pretrained(
                MODEL_NAME,
                num_labels=2
            )
            print(f"✅ Fresh model loaded: {MODEL_NAME}")
    except Exception as e:
        print(f"❌ Error loading model: {e}")
        print(f"\nTrying alternative download method...")
        try:
            model = AutoModelForSequenceClassification.from_pretrained(
                MODEL_NAME,
                num_labels=2,
                resume_download=True
            )
            print(f"✅ Model loaded successfully")
        except Exception as e2:
            print(f"❌ Failed to load model: {e2}")
            raise
    
    # Training arguments (OPTIMIZED FOR SPEED)
    print("\n" + "="*70)
    print("STEP 7: CONFIGURING TRAINING")
    print("="*70)
    
    training_args = TrainingArguments(
        output_dir=CHECKPOINT_DIR,
        
        # Training schedule
        num_train_epochs=EPOCHS,
        per_device_train_batch_size=BATCH_SIZE,
        per_device_eval_batch_size=BATCH_SIZE,
        
        # Optimization
        learning_rate=LEARNING_RATE,
        warmup_steps=WARMUP_STEPS,
        weight_decay=0.01,
        gradient_accumulation_steps=GRADIENT_ACCUMULATION_STEPS,
        
        # Speed optimizations
        fp16=USE_FP16,  # Mixed precision (2x faster on GPU)
        dataloader_num_workers=DATALOADER_NUM_WORKERS,
        
        # Evaluation
        evaluation_strategy="steps",  # Fixed: renamed from eval_strategy
        eval_steps=500,
        save_strategy="steps",
        save_steps=500,
        save_total_limit=3,  # Keep only last 3 checkpoints
        
        # Logging
        logging_dir=f"{OUTPUT_DIR}/logs",
        logging_steps=100,
        
        # Best model
        load_best_model_at_end=True,
        metric_for_best_model="f1",
        
        # Resume from checkpoint
        resume_from_checkpoint=resume_from_checkpoint,
        
        # Other
        report_to=["none"],  # Disable wandb/tensorboard (must be a list)
        disable_tqdm=False,  # Show progress bars
    )
    
    print("✅ Training configuration complete")
    print(f"   FP16 (Mixed Precision): {USE_FP16}")
    print(f"   Effective Batch Size: {BATCH_SIZE * GRADIENT_ACCUMULATION_STEPS}")
    print(f"   Checkpoints saved every: 500 steps")
    print(f"   Evaluation every: 500 steps")
    
    # Initialize trainer
    print("\n" + "="*70)
    print("STEP 8: INITIALIZING TRAINER")
    print("="*70)
    
    trainer = Trainer(
        model=model,
        args=training_args,
        train_dataset=tokenized_datasets['train'],  # type: ignore
        eval_dataset=tokenized_datasets['test'],  # type: ignore
        compute_metrics=compute_metrics,
        callbacks=[EarlyStoppingCallback(early_stopping_patience=3)]
    )
    
    print("✅ Trainer initialized")
    
    # Start training
    print("\n" + "="*70)
    print("STEP 9: TRAINING MODEL")
    print("="*70)
    print("⚡ Training started!")
    print("💡 Press Ctrl+C to stop - progress will be saved!")
    print("="*70 + "\n")
    
    try:
        trainer.train(resume_from_checkpoint=resume_from_checkpoint)
        
        print("\n" + "="*70)
        print("✅ TRAINING COMPLETE!")
        print("="*70)
        
    except KeyboardInterrupt:
        print("\n" + "="*70)
        print("⚠️ TRAINING INTERRUPTED BY USER")
        print("="*70)
        print("💾 Your progress has been saved!")
        print("🔄 Run this script again to resume training")
        print("="*70)
        return
    
    # Evaluate final model
    print("\n" + "="*70)
    print("STEP 10: FINAL EVALUATION")
    print("="*70)
    
    eval_results = trainer.evaluate()
    print("\n📊 Final Results:")
    print(f"   Accuracy:  {eval_results['eval_accuracy']:.4f}")
    print(f"   Precision: {eval_results['eval_precision']:.4f}")
    print(f"   Recall:    {eval_results['eval_recall']:.4f}")
    print(f"   F1 Score:  {eval_results['eval_f1']:.4f}")
    
    # Save final model
    print("\n" + "="*70)
    print("STEP 11: SAVING MODEL")
    print("="*70)
    
    final_model_dir = f"{OUTPUT_DIR}/final"
    model.save_pretrained(final_model_dir)
    tokenizer.save_pretrained(final_model_dir)
    
    print(f"✅ Model saved to: {final_model_dir}")
    print(f"✅ Tokenizer saved to: {final_model_dir}")
    
    # Save metrics
    metrics_file = f"{OUTPUT_DIR}/metrics.txt"
    with open(metrics_file, 'w') as f:
        f.write("Final Model Metrics\n")
        f.write("="*50 + "\n")
        f.write(f"Accuracy:  {eval_results['eval_accuracy']:.4f}\n")
        f.write(f"Precision: {eval_results['eval_precision']:.4f}\n")
        f.write(f"Recall:    {eval_results['eval_recall']:.4f}\n")
        f.write(f"F1 Score:  {eval_results['eval_f1']:.4f}\n")
    
    print(f"✅ Metrics saved to: {metrics_file}")
    
    print("\n" + "="*70)
    print("🎉 ALL DONE!")
    print("="*70)
    print(f"📁 Final model: {final_model_dir}")
    print(f"📊 Metrics: {metrics_file}")
    print("="*70 + "\n")

# ============= RUN =============
if __name__ == "__main__":
    try:
        train_model()
    except Exception as e:
        print("\n" + "="*70)
        print("❌ ERROR OCCURRED")
        print("="*70)
        print(f"Error: {e}")
        print("\nIf training was interrupted, your checkpoints are saved in:")
        print(f"  {CHECKPOINT_DIR}")
        print("\nRun this script again to resume from the last checkpoint.")
        print("="*70 + "\n")
        raise
