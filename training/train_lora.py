"""Continued pretraining starter for Bishnupriya Manipuri.
Run this on a CUDA GPU after creating reviewed JSONL text data.
Example:
  python training/train_lora.py --model YOUR_MULTILINGUAL_BASE_MODEL \
    --data corpus/04_training_data/continued_pretraining.jsonl --output checkpoints/bpy-cpt-v1

This is language adaptation on raw Bishnupriya text, NOT RAG and NOT chat SFT.
Use a separate reviewed message dataset for instruction/chat fine-tuning afterwards.
"""
import argparse
from datasets import load_dataset
from transformers import AutoModelForCausalLM, AutoTokenizer, TrainingArguments
from peft import LoraConfig
from trl import SFTTrainer

p=argparse.ArgumentParser()
p.add_argument('--model', required=True, help='Compatible multilingual causal-language-model base')
p.add_argument('--data', default='corpus/04_training_data/continued_pretraining.jsonl')
p.add_argument('--output', default='checkpoints/bpy-cpt-v1')
p.add_argument('--epochs', type=float, default=1.0)
a=p.parse_args()

tokenizer=AutoTokenizer.from_pretrained(a.model, use_fast=True)
if tokenizer.pad_token is None: tokenizer.pad_token=tokenizer.eos_token
model=AutoModelForCausalLM.from_pretrained(a.model, torch_dtype='auto', device_map='auto')
data=load_dataset('json', data_files=a.data, split='train')
# Use target modules appropriate to most transformer attention architectures. Check model docs before production runs.
peft=LoraConfig(r=32, lora_alpha=64, lora_dropout=0.05, target_modules=['q_proj','k_proj','v_proj','o_proj'], task_type='CAUSAL_LM')
args=TrainingArguments(output_dir=a.output, num_train_epochs=a.epochs, learning_rate=2e-4, per_device_train_batch_size=1, gradient_accumulation_steps=16, gradient_checkpointing=True, logging_steps=10, save_strategy='steps', save_steps=250, bf16=True, report_to='none')
trainer=SFTTrainer(model=model, processing_class=tokenizer, train_dataset=data, peft_config=peft, args=args, dataset_text_field='text', max_seq_length=1024)
trainer.train()
trainer.save_model(a.output)
tokenizer.save_pretrained(a.output)
