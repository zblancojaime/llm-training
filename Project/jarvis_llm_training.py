# Run this in Google Colab with T4 GPU (free tier)

!pip install unsloth[colab-new]
!pip install --no-deps xformers trl peft accelerate bitsandbytes

from unsloth import FastLanguageModel
from datasets import Dataset
import torch
import json

# Model configuration
max_seq_length = 2048
dtype = None  # Auto detection
load_in_4bit = True  # Use 4bit quantization to reduce memory

# Load Gemma2-2B model
model, tokenizer = FastLanguageModel.from_pretrained(
    model_name="unsloth/gemma-2-2b-it-bnb-4bit",  # Gemma2-2B instruct model
    max_seq_length=max_seq_length,
    dtype=dtype,
    load_in_4bit=load_in_4bit,
)

# Add LoRA adapters
model = FastLanguageModel.get_peft_model(
    model,
    r=16,  # LoRA rank
    target_modules=["q_proj", "k_proj", "v_proj", "o_proj",
                    "gate_proj", "up_proj", "down_proj"],
    lora_alpha=16,
    lora_dropout=0,
    bias="none",
    use_gradient_checkpointing="unsloth",
    random_state=3407,
    use_rslora=False,
    loftq_config=None,
)

# Prepare the dataset
def preprocess_jarvis_dataset():
    conversations = []
    
    # Your dataset content (paste from dataset.json)
    dataset_content = '''
{"messages": [{"role": "system", "content": "You are a helpful assistant for Jarvis CD, a continuous deployment system for HPC applications. Provide accurate, practical guidance based on the documentation."}, {"role": "user", "content": "How do I create my first Jarvis pipeline? I'm new to the system."}, {"role": "assistant", "content": "Here's a step-by-step guide to create your first Jarvis pipeline:\\n\\n**1. Create a workspace directory:**\\n```bash\\nmkdir my_jarvis_workspace\\ncd my_jarvis_workspace\\n```\\n\\n**2. Initialize Jarvis environment:**\\n```bash\\njarvis env create development\\n```\\n\\n**3. Create a simple pipeline:**\\n```bash\\njarvis ppl create hello_world\\n```\\n\\n**4. Add packages to pipeline:**\\n```bash\\njarvis ppl append echo_service\\njarvis ppl append simple_app\\n```\\n\\n**5. Configure packages interactively:**\\n```bash\\njarvis ppl configure\\n```\\nThis will prompt you for configuration options for each package.\\n\\n**6. Run the pipeline:**\\n```bash\\njarvis ppl run\\n```\\n\\n**Alternative: Using a configuration file:**\\nYou can also create a YAML configuration file for your pipeline:\\n\\n```yaml\\n# hello_world.yaml\\nname: hello_world_pipeline\\nenv: development\\n\\npkgs:\\n  - pkg_type: echo_service\\n    pkg_name: echo_server\\n    message: \\"Hello from Jarvis!\\"\\n    \\n  - pkg_type: simple_client\\n    pkg_name: client_app\\n    num_requests: 10\\n```\\n\\nThen run it with:\\n```bash\\njarvis ppl run hello_world.yaml\\n```\\n\\nThis creates a basic pipeline with an echo service that demonstrates the core Jarvis workflow of environment setup, package management, and execution."}]}
{"messages": [{"role": "system", "content": "You are a helpful assistant for Jarvis CD, a continuous deployment system for HPC applications. Provide accurate, practical guidance based on the documentation."}, {"role": "user", "content": "How do I add packages to my Jarvis pipeline?"}, {"role": "assistant", "content": "Here are the different ways to add packages to your Jarvis pipeline:\\n\\n**Method 1: Interactive Addition (Most Common)**\\n```bash\\n# First create a pipeline if you haven't already\\njarvis ppl create my_pipeline\\n\\n# Add packages one by one\\njarvis ppl append hermes\\njarvis ppl append ior\\njarvis ppl append orangefs\\n```\\n\\n**Method 2: Add Multiple Packages at Once**\\n```bash\\n# Add several packages in sequence\\njarvis ppl append hermes ior orangefs\\n```\\n\\n**Method 3: Through YAML Configuration**\\nCreate or edit your pipeline YAML file:\\n\\n```yaml\\n# my_pipeline.yaml\\nname: my_pipeline\\nenv: development\\n\\npkgs:\\n  - pkg_type: hermes\\n    pkg_name: storage_service\\n    port: 8080\\n    \\n  - pkg_type: ior\\n    pkg_name: benchmark\\n    api: 'posix'\\n    nprocs: 16\\n    \\n  - pkg_type: orangefs\\n    pkg_name: file_system\\n    mount_point: '/mnt/orangefs'\\n```\\n\\n**Discover Available Packages:**\\n```bash\\n# List all available packages\\njarvis repo list\\n\\n# Search for specific types\\njarvis repo search storage\\njarvis repo search benchmark\\n\\n# Get detailed package information\\njarvis pkg info hermes\\njarvis pkg info ior\\n```\\n\\n**Package Types:**\\n- **Services**: Long-running background processes (hermes, orangefs)\\n- **Applications**: Programs that execute and complete (ior, mdtest)\\n- **Interceptors**: Modify I/O behavior (hermes_posix)\\n\\n**Example Workflow:**\\n```bash\\n# 1. Create pipeline\\njarvis ppl create storage_benchmark\\n\\n# 2. Add storage service\\njarvis ppl append hermes\\n\\n# 3. Add I/O interceptor\\njarvis ppl append hermes_posix\\n\\n# 4. Add benchmark application\\njarvis ppl append ior\\n\\n# 5. Configure all packages\\njarvis ppl configure\\n\\n# 6. Run the pipeline\\njarvis ppl run\\n```\\n\\n**Tips:**\\n- Add packages in logical order (services first, then applications)\\n- Use `jarvis ppl list` to see current packages in your pipeline\\n- Remove packages with `jarvis ppl remove <package_name>`\\n- Services start automatically and run in background\\n- Applications execute after all services are running\\n\\nThe order you add packages matters - services must be added before applications that depend on them!"}}]
    '''
    
    for line in dataset_content.strip().split('\n'):
        if line.strip():
            try:
                conv = json.loads(line)
                messages = conv['messages']
                
                system_msg = ""
                user_msg = ""
                assistant_msg = ""
                
                for msg in messages:
                    if msg['role'] == 'system':
                        system_msg = msg['content']
                    elif msg['role'] == 'user':
                        user_msg = msg['content']
                    elif msg['role'] == 'assistant':
                        assistant_msg = msg['content']
                
                if user_msg and assistant_msg:
                    conversations.append({
                        'instruction': f"{system_msg}\n\nUser: {user_msg}",
                        'input': "",
                        'output': assistant_msg
                    })
            except:
                continue
    
    return Dataset.from_list(conversations)

# Create the dataset
dataset = preprocess_jarvis_dataset()
print(f"Training dataset size: {len(dataset)}")

# Format prompts for Gemma2
def formatting_prompts_func(examples):
    instructions = examples["instruction"]
    inputs = examples["input"] 
    outputs = examples["output"]
    texts = []
    
    for instruction, input_text, output in zip(instructions, inputs, outputs):
        text = f"<bos><start_of_turn>user\n{instruction}\n{input_text}<end_of_turn>\n<start_of_turn>model\n{output}<end_of_turn><eos>"
        texts.append(text)
    return {"text": texts}

# Apply formatting
dataset = dataset.map(formatting_prompts_func, batched=True)

# Training configuration
from trl import SFTTrainer
from transformers import TrainingArguments

trainer = SFTTrainer(
    model=model,
    tokenizer=tokenizer,
    train_dataset=dataset,
    dataset_text_field="text",
    max_seq_length=max_seq_length,
    dataset_num_proc=2,
    packing=False,
    args=TrainingArguments(
        per_device_train_batch_size=2,
        gradient_accumulation_steps=4,
        warmup_steps=5,
        max_steps=100,  # Small for testing
        learning_rate=2e-4,
        fp16=not torch.cuda.is_bf16_supported(),
        bf16=torch.cuda.is_bf16_supported(),
        logging_steps=1,
        optim="adamw_8bit",
        weight_decay=0.01,
        lr_scheduler_type="linear",
        seed=3407,
        output_dir="jarvis_llm_output",
        save_steps=50,
    ),
)

# Start training
print("Starting training...")
trainer_stats = trainer.train()

# Save the model
model.save_pretrained("jarvis_llm_lora")
tokenizer.save_pretrained("jarvis_llm_lora")

print("Training completed!")
print(f"Training time: {trainer_stats.metrics['train_runtime']:.2f} seconds")