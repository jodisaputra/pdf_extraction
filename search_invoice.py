import os
import json
import argparse
import datetime
from pdf2image import convert_from_path
import pytesseract
from tqdm import tqdm

# Configure the path to the installed Tesseract OCR application
pytesseract.pytesseract.tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'

def search_invoice_in_pdf_ocr(folder_path, target_invoice):
    print(f"Searching for '{target_invoice}' using OCR in folder: {folder_path}...\n")
    print("This process will take a bit longer as the AI is reading images.")
    
    found_files = []
    
    # Check if the folder exists
    if not os.path.exists(folder_path):
        print("Folder not found. Please ensure the folder path is correct.")
        return

    total_folders = 0
    total_files_scanned = 0

    # Remove spaces and convert to lowercase for more flexible searching
    clean_target = target_invoice.replace(" ", "").replace("\n", "").replace("-", "").lower()

    # Create logs directory inside the project folder
    project_dir = os.path.dirname(os.path.abspath(__file__))
    log_dir = os.path.join(project_dir, "logs")
    os.makedirs(log_dir, exist_ok=True)

    # Open log file with timestamp to prevent overwriting
    timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    log_filename = f"ocr_log_{timestamp}.txt"
    log_file_path = os.path.join(log_dir, log_filename)
    
    print(f"📝 All successfully extracted text will be saved to: {log_file_path}\n")
    
    with open(log_file_path, "w", encoding="utf-8") as log_file:
        log_file.write(f"=== OCR TEXT EXTRACTION LOG ===\n")
        log_file.write(f"Searching for target: {target_invoice}\n\n")

        # Loop through all files and subfolders
        for root, _, files in os.walk(folder_path):
            total_folders += 1
            
            pdf_files = [f for f in files if f.lower().endswith('.pdf')]
            if pdf_files:
                print(f"📂 Scanning folder: {root} ({len(pdf_files)} PDF files)")

            for filename in tqdm(pdf_files, desc="Processing PDFs", leave=False):
                file_path = os.path.join(root, filename)
                total_files_scanned += 1
                
                try:
                    # Convert the scanned PDF into a collection of images (per page)
                    # Use 200 dpi resolution for good OCR readability without being too slow
                    images = convert_from_path(file_path, dpi=200, poppler_path=r'D:\poppler\poppler-24.08.0\Library\bin')
                    
                    for page_num, image in enumerate(images):
                        # Tesseract will "read" the image into a string/text
                        text = pytesseract.image_to_string(image)
                        
                        if text:
                            # Write the original text read by AI into the log file
                            log_file.write(f"--- File: {file_path} (Page {page_num + 1}) ---\n")
                            log_file.write(text + "\n")
                            log_file.write("-" * 50 + "\n\n")

                            # Clean the extracted text for search purposes
                            clean_text = text.replace(" ", "").replace("\n", "").replace("-", "").lower()
                            
                            # Check if the target is found within the text
                            if clean_target in clean_text:
                                print(f"✅ [FOUND] {file_path} (Page {page_num + 1})")
                                found_files.append(file_path)
                                # Not breaking here to ensure we log all pages of this PDF
                                
                except Exception as e:
                    # If the file is corrupted or not a standard PDF image, ignore it
                    log_file.write(f"❌ [ERROR] Failed to process file {file_path}: {e}\n\n")
                    
    print("-" * 40)
    print(f"Total folders scanned : {total_folders}")
    print(f"Total PDFs checked    : {total_files_scanned}")
    if not found_files:
        print(f"No PDF files containing invoice '{target_invoice}' were found.")
    else:
        print(f"Done! '{target_invoice}' found in {len(found_files)} files.")

# ==========================================
# USAGE INSTRUCTIONS
# ==========================================
if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Search for an invoice number in PDFs using OCR.")
    parser.add_argument("--pdf_folder", type=str, help="Absolute path to the directory containing PDFs")
    parser.add_argument("--invoice_number", type=str, help="The specific invoice number to search for")
    
    args = parser.parse_args()

    # 1. Load configuration from config.json as fallback
    config_path = os.path.join(os.path.dirname(__file__), 'config.json')
    try:
        with open(config_path, 'r', encoding='utf-8') as config_file:
            config = json.load(config_file)
    except FileNotFoundError:
        config = {}

    # Command line arguments take precedence over config.json
    pdf_folder = args.pdf_folder or config.get("pdf_folder", "")
    invoice_number = args.invoice_number or config.get("invoice_number", "")

    if not pdf_folder or not invoice_number:
        print("❌ Error: Missing configuration!")
        print("Please provide both pdf_folder and invoice_number either via terminal arguments or config.json")
        print("\nExample using terminal:")
        print("  python search_invoice.py --pdf_folder \"D:\\path\\to\\folder\" --invoice_number \"IN-123456\"")
    else:
        # Run the advanced search function
        search_invoice_in_pdf_ocr(pdf_folder, invoice_number)
