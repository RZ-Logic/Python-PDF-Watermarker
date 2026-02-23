import sys
import logging
import shlex
from pathlib import Path
from pypdf import PdfReader, PdfWriter

# Clean terminal logging
logging.basicConfig(
    level=logging.INFO,
    format="%(message)s"
)

def add_watermark(input_path: Path, watermark_path: Path, output_path: Path) -> bool:
    """Applies a watermark to all pages of a PDF document."""
    try:
        reader = PdfReader(input_path)
        watermark_reader = PdfReader(watermark_path)
        writer = PdfWriter()

        watermark_page = watermark_reader.pages[0]

        for page in reader.pages:
            page.merge_page(watermark_page)
            writer.add_page(page)

        with open(output_path, "wb") as output_file:
            writer.write(output_file)

        logging.info(f"  [SUCCESS] -> {output_path.name}")
        return True
    except Exception as e:
        logging.error(f"  [ERROR] Failed to process {input_path.name}: {e}")
        return False

def get_paths_from_input(input_str: str):
    """Uses shlex to split input into individual paths, handling quotes and escapes."""
    try:
        # shlex.split handles multiple paths dropped at once
        return [Path(p.strip()) for p in shlex.split(input_str)]
    except ValueError:
        # Fallback if shlex fails on specific terminal formatting
        return [Path(input_str.strip(' "\''))]

def process_item(target_path: Path, watermark_path: Path):
    """Processes an individual file or a directory."""
    if not target_path.exists():
        logging.error(f"Path does not exist: {target_path}")
        return

    if target_path.is_file() and target_path.suffix.lower() == '.pdf':
        output_path = target_path.parent / f"watermarked_{target_path.name}"
        add_watermark(target_path, watermark_path, output_path)

    elif target_path.is_dir():
        logging.info(f"Scanning directory: {target_path}")
        output_dir = target_path / "watermarked_outputs"
        output_dir.mkdir(exist_ok=True)

        for pdf_file in target_path.glob("*.pdf"):
            if pdf_file.resolve() == watermark_path.resolve():
                continue
            add_watermark(pdf_file, watermark_path, output_dir / pdf_file.name)

def main():
    print("==================================================")
    print("           ULTIMATE PDF WATERMARKER               ")
    print("==================================================")
    print("INSTRUCTIONS:")
    print("1. Drag & Drop the WATERMARK PDF first.")
    print("2. Drag & Drop one or MANY PDFs/FOLDERS to process.")
    print("3. Type 'exit' or 'q' to quit at any time.\n")

    # Step 1: Get Watermark
    while True:
        wm_input = input("Target Watermark: ").strip()
        if wm_input.lower() in ['quit', 'exit', 'q']: sys.exit(0)
        
        paths = get_paths_from_input(wm_input)
        if paths and paths[0].suffix.lower() == '.pdf':
            watermark_path = paths[0]
            print(f"Using: {watermark_path.name}\n")
            break
        print("Please provide a valid PDF for the watermark.")

    # Step 2: Main Loop
    while True:
        target_input = input("Drop PDFs or Folders (or 'q'): ").strip()
        if target_input.lower() in ['quit', 'exit', 'q']:
            print("Goodbye!")
            break
        
        # Use shlex to handle multiple items dropped simultaneously
        targets = get_paths_from_input(target_input)
        
        for target in targets:
            process_item(target, watermark_path)
        
        print("-" * 30)

if __name__ == "__main__":
    main()