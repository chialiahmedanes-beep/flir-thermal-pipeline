#!/usr/bin/env python3
"""
FLIR Thermal Inspection Pipeline Runner
Main execution script for the FLIR POC pipeline
"""

import os
import sys
import json
import shutil
from datetime import datetime

# Import our custom modules
from extract_metadata import FLIRMetadataExtractor
from generate_pdf import FLIRPDFReport

def create_directory_structure():
    """Create necessary directories if they don't exist"""
    directories = ['images', 'output']
    for directory in directories:
        if not os.path.exists(directory):
            os.makedirs(directory)
            print(f"Created directory: {directory}")

def run_pipeline():
    """Execute the complete FLIR thermal inspection pipeline"""
    print("=" * 60)
    print("FLIR Thermal Inspection Pipeline Starting...")
    print("=" * 60)
    
    # Create directory structure
    create_directory_structure()
    
    # Initialize components
    extractor = FLIRMetadataExtractor("config.json")
    pdf_generator = FLIRPDFReport("config.json")
    
    # Step 1: Extract metadata from images
    print("\nStep 1: Extracting metadata from images...")
    images_dir = "images"
    
    if not os.path.exists(images_dir):
        print(f"Error: Images directory '{images_dir}' not found!")
        print(f"Please place FLIR images in the '{images_dir}' directory")
        return False
    
    # Get all image files
    image_files = [f for f in os.listdir(images_dir) 
                  if f.lower().endswith(('.jpg', '.jpeg', '.tif', '.tiff'))]
    
    if not image_files:
        print(f"No image files found in '{images_dir}' directory!")
        print("Supported formats: .jpg, .jpeg, .tif, .tiff")
        return False
    
    print(f"Found {len(image_files)} image files to process")
    
    # Extract metadata from all images
    metadata_results = extractor.process_directory(images_dir)
    
    # Check for errors
    error_count = sum(1 for item in metadata_results if 'error' in item)
    if error_count > 0:
        print(f"Warning: {error_count} images had extraction errors")
    
    successful_results = [item for item in metadata_results if 'error' not in item]
    print(f"Successfully processed {len(successful_results)} images")
    
    # Step 2: Generate PDF report
    print("\nStep 2: Generating PDF report...")
    
    # Generate timestamp for filename
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    output_filename = f"output/FLIR_Inspection_Report_{timestamp}.pdf"
    
    try:
        pdf_path = pdf_generator.generate_report(successful_results, output_filename)
        print(f"PDF report generated: {pdf_path}")
    except Exception as e:
        print(f"Error generating PDF: {e}")
        return False
    
    # Step 3: Summary
    print("\nPipeline Summary:")
    print(f"   • Total images processed: {len(successful_results)}")
    print(f"   • Report saved as: {output_filename}")
    
    # Count critical/warning items
    critical_count = sum(1 for item in successful_results 
                       if item.get('threshold_status', {}).get('critical', False))
    warning_count = sum(1 for item in successful_results 
                       if item.get('threshold_status', {}).get('warning', False))
    
    if critical_count > 0:
        print(f"   • {critical_count} critical temperature alerts detected")
    if warning_count > 0:
        print(f"   • {warning_count} warning temperature alerts detected")
    
    if critical_count == 0 and warning_count == 0:
        print("   • All temperatures within normal range")
    
    print(f"\nPipeline completed successfully!")
    print(f"Check the 'output' directory for your PDF report")
    return True

def check_dependencies():
    """Check if required Python packages are available"""
    required_packages = ['PIL', 'reportlab']
    missing_packages = []
    
    for package in required_packages:
        try:
            if package == 'PIL':
                from PIL import Image
            elif package == 'reportlab':
                from reportlab.platypus import SimpleDocTemplate
        except ImportError:
            missing_packages.append(package)
    
    if missing_packages:
        print("Missing required packages:")
        for package in missing_packages:
            if package == 'PIL':
                print(f"   • Pillow (PIL): pip install Pillow")
            elif package == 'reportlab':
                print(f"   • ReportLab: pip install reportlab")
        print("\nInstall missing packages with:")
        print("pip install Pillow reportlab")
        return False
    
    return True

def main():
    """Main execution function"""
    print("FLIR Thermal Inspection PDF Reporting Pipeline")
    print("==========================================")
    
    # Check dependencies
    if not check_dependencies():
        return False
    
    # Run the pipeline
    success = run_pipeline()
    
    if success:
        print(f"\nAll done! Check your output directory.")
    else:
        print(f"\nPipeline failed. Check error messages above.")
        return 1

if __name__ == "__main__":
    sys.exit(main())
