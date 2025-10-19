def load_dataset(file_path):
    import json
    with open(file_path, 'r') as file:
        data = json.load(file)
    return data

def clean_data(data):
    # Example cleaning: remove entries with missing values
    cleaned_data = [entry for entry in data if all(value is not None for value in entry.values())]
    return cleaned_data

def transform_data(data):
    # Example transformation: convert categorical variables to numerical
    for entry in data:
        if 'category' in entry:
            entry['category'] = 1 if entry['category'] == 'A' else 0
    return data

def save_cleaned_data(cleaned_data, output_path):
    with open(output_path, 'w') as file:
        json.dump(cleaned_data, file)