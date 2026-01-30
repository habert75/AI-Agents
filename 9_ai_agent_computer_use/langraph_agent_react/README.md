# Example 1: Basic File Creation

Open notepad and write message 'Hello world'. Save it into disk C:\Users\Lukas\Documents\aaa.txt. Validate that the file was created.

```bash
uv run main.py --task "Open notepad and write message 'Hello world'. Save it into disk C:\Users\Lukas\Documents\aaa.txt. Validate that the file was created." --max-iterations 50
```

# Example 2: Calculator Operations

Open Windows Calculator and calculate 1234 \* 5678. Take a screenshot of the result.

```bash
uv run main.py --task "Open Windows Calculator and calculate 1234 * 5678. Take a screenshot of the result." --max-iterations 15
```

# Example 3: File Explorer Navigation

Navigate to Downloads folder and create a new folder named 'test_folder_2024'. Then rename it to 'my_projects'.

```bash
uv run main.py --task "Navigate to Downloads folder and create a new folder named 'test_folder_2024'. Then rename it to 'my_projects'." --max-iterations 60
```

# Example 4: Multi-Application Task

Open both Notepad and Calculator side by side. In Notepad, type "15 + 28 = " then use Calculator to compute the answer and type it in Notepad.

```bash
uv run main.py --task "Open both Notepad and Calculator side by side. In Notepad, type '15 + 28 = ' then use Calculator to compute the answer and type it in Notepad." --max-iterations 30
```

# Example 5: System Settings Access

Open Windows Settings and navigate to the Display settings. Check the current screen resolution.

```bash
uv run main.py --task "Open Windows Settings and navigate to the Display settings. Check the current screen resolution." --max-iterations 20
```

# Example 6: Web Browser Task

Open the default web browser and navigate to google.com. Search for "current weather".

```bash
uv run main.py --task "Open the default web browser and navigate to google.com. Search for 'current weather'." --max-iterations 50
```

# Example 7: Text Editing with Shortcuts

Create a new text file on Desktop with Notepad. Write a shopping list with 3 items. Use Ctrl+S to save it as 'shopping_list.txt'.

```bash
uv run main.py --task "Create a new text file on Desktop with Notepad. Write a shopping list with 3 items. Use Ctrl+S to save it as 'shopping_list.txt'." --max-iterations 20
```

# Example 8: Quick Application Switch

Open Paint, draw a simple shape, then quickly switch to Notepad and describe what you drew.

```bash
uv run main.py --task "Open Paint, draw a simple shape, then quickly switch to Notepad and describe what you drew." --max-iterations 25
```
