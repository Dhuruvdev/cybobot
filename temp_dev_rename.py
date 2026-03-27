import os
import re

def replace_in_dir(directory):
    count = 0
    patterns = [
        (re.compile(r'Cybork\s+Development', re.IGNORECASE), 'NothingHide Studio'),
        (re.compile(r'Olympus\s+Development', re.IGNORECASE), 'NothingHide Studio')
    ]
    
    for root, dirs, files in os.walk(directory):
        if '.git' in root or '__pycache__' in root or 'venv' in root:
            continue
        for file in files:
            if file.endswith('.py') or file.endswith('.json') or file.endswith('.md'):
                filepath = os.path.join(root, file)
                try:
                    with open(filepath, 'r', encoding='utf-8') as f:
                        content = f.read()

                    new_content = content
                    for pattern, repl in patterns:
                        new_content = pattern.sub(repl, new_content)

                    if new_content != content:
                        with open(filepath, 'w', encoding='utf-8') as f:
                            f.write(new_content)
                        count += 1
                        print(f"Updated {filepath}")
                except Exception as e:
                    print(f"Error with {filepath}: {e}")

    print(f"Done replacing Development text in {count} files.")

replace_in_dir(r'd:\Cybork')
