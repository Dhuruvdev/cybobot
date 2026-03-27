import os

def rename_in_directory(dir_path):
    for root, dirs, files in os.walk(dir_path):
        if '.git' in root or '__pycache__' in root or 'venv' in root:
            continue
        for file in files:
            if file.endswith('.py') or file.endswith('.md') or file.endswith('.json') or file.endswith('.yml') or file.endswith('.bat'):
                filepath = os.path.join(root, file)
                try:
                    with open(filepath, 'r', encoding='utf-8') as f:
                        content = f.read()

                    # Replacing case-sensitive pairs for class/module names vs display names
                    new_content = content.replace("Cybork", "Cybork")
                    new_content = new_content.replace("cybork", "cybork")
                    new_content = new_content.replace("CYBORK", "CYBORK")

                    if new_content != content:
                        with open(filepath, 'w', encoding='utf-8') as f:
                            f.write(new_content)
                        print(f"Updated {filepath}")
                except Exception as e:
                    print(f"Failed to process {filepath}: {e}")

rename_in_directory(r"d:\Cybork")

# Rename the core/Cybork.py file
orig_file = os.path.join(r"d:\Cybork", "core", "Cybork.py")
new_file = os.path.join(r"d:\Cybork", "core", "Cybork.py")
if os.path.exists(orig_file):
    os.rename(orig_file, new_file)
    print(f"Renamed {orig_file} to {new_file}")

# Rename cogs/cybork folder to cogs/cybork
orig_dir = os.path.join(r"d:\Cybork", "cogs", "cybork")
new_dir = os.path.join(r"d:\Cybork", "cogs", "cybork")
if os.path.exists(orig_dir):
    os.rename(orig_dir, new_dir)
    print(f"Renamed {orig_dir} to {new_dir}")
