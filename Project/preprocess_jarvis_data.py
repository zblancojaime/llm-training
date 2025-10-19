import json
from datasets import Dataset

def preprocess_jarvis_dataset(file_path):
    """Convert Jarvis conversations to Alpaca format for instruction tuning."""
    
    conversations = []
    
    # Read the dataset
    with open(file_path, 'r') as f:
        content = f.read().strip()
        
    # Split by lines and parse each conversation
    for line in content.split('\n'):
        if line.strip():
            try:
                conv = json.loads(line)
                messages = conv['messages']
                
                # Find system, user, and assistant messages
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
                    # Create Alpaca-style instruction format
                    conversations.append({
                        'instruction': f"{system_msg}\n\nUser question: {user_msg}",
                        'input': "",
                        'output': assistant_msg
                    })
                    
            except json.JSONDecodeError:
                continue
    
    print(f"Processed {len(conversations)} conversations")
    return Dataset.from_list(conversations)

# Preprocess the data
dataset = preprocess_jarvis_dataset('dataset.json')
print(f"Dataset size: {len(dataset)}")
print("Sample:", dataset[0])