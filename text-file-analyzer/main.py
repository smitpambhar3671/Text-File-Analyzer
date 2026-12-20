"""Text File Analyzer - Version 2: object-oriented. Run:  python main.py"""
from text_analyzer.menu import MenuApp

if __name__ == "__main__":
    try:
        MenuApp().run()
    except (EOFError, KeyboardInterrupt):
        print("\nGoodbye.")
