import os

def replace_emojis():
    print("=== Cybork Emoji Mass Replacer ===")
    old_emoji = input("Enter the OLD emoji you want to replace (e.g. <:success:1424072640829722745>): ").strip()
    new_emoji = input("Enter the NEW emoji you want to use (e.g. <:my_new_tick:999999999999999999>): ").strip()

    if not old_emoji or not new_emoji:
        print("Invalid input. Cancelling...")
        return
        
    print(f"\nReplacing '{old_emoji}' with '{new_emoji}' everywhere...")
    
    count = 0
    for root, dirs, files in os.walk("."):
        if '.git' in root or '__pycache__' in root or 'venv' in root:
            continue
            
        for file in files:
            if file.endswith('.py') or file.endswith('.json'):
                filepath = os.path.join(root, file)
                try:
                    with open(filepath, 'r', encoding='utf-8') as f:
                        content = f.read()

                    if old_emoji in content:
                        new_content = content.replace(old_emoji, new_emoji)
                        
                        with open(filepath, 'w', encoding='utf-8') as f:
                            f.write(new_content)
                        count += 1
                        print(f" -> Updated {filepath}")
                except Exception as e:
                    print(f"Failed to process {filepath}: {e}")

    print(f"\nDone! Replaced emoji in {count} files.")

if __name__ == "__main__":
    replace_emojis()
