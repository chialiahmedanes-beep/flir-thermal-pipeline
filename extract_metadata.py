#!/usr/bin/env python3
"""
FLIR Metadata Extraction Module
Extracts thermal metadata from FLIR JPEG images
"""

import os
import json
import random
from PIL import Image
from PIL.ExifTags import TAGS, GPSTAGS

class FLIRMetadataExtractor:
    def __init__(self, config_path="config.json"):
        """Initialize with configuration file"""
        with open(config_path, 'r') as f:
            self.config = json.load(f)
        self.thresholds = self.config.get('thresholds', {})
        self.equipment_defaults = self.config.get('equipment_defaults', {})
    
    def extract_image_metadata(self, image_path):
        """Extract metadata from a single FLIR image"""
        try:
            # Open image
            img = Image.open(image_path)
            
            # Get basic image info
            metadata = {
                'filename': os.path.basename(image_path),
                'file_size': os.path.getsize(image_path),
                'image_size': img.size,
                'mode': img.mode
            }
            
            # Extract EXIF data
            exif_data = img._getexif()
            if exif_data:
                for tag, value in exif_data.items():
                    metadata[tag] = value
            
            # Mock FLIR-specific thermal data for POC
            # In real implementation, this would come from FLIR SDK
            metadata.update({
                'max_temp_celsius': round(random.uniform(15.0, 45.0), 2),
                'min_temp_celsius': round(random.uniform(5.0, 25.0), 2),
                'avg_temp_celsius': round(random.uniform(10.0, 35.0), 2),
                'emissivity': self.equipment_defaults.get('default_emissivity', 0.95),
                'camera_id': self.equipment_defaults.get('camera_id', 'FLIR_A325sc'),
                'lens_focal_length': self.equipment_defaults.get('lens_focal_length', 25),
                'capture_time': self._get_capture_time(exif_data),
                'equipment_id': f"EQ_{random.randint(1000, 9999)}"
            })
            
            return metadata
            
        except Exception as e:
            return {'error': str(e), 'filename': os.path.basename(image_path)}
    
    def _get_capture_time(self, exif_data):
        """Extract capture time from EXIF data"""
        if not exif_data:
            return None
            
        # Try common time tags
        time_tags = ['DateTime', 'DateTimeOriginal', 'TimeCreated']
        for tag in time_tags:
            if tag in exif_data:
                return str(exif_data[tag])
        return None
    
    def check_temperature_thresholds(self, metadata):
        """Check if temperatures exceed thresholds"""
        max_temp = metadata.get('max_temp_celsius', 0)
        
        status = {
            'critical': max_temp >= self.thresholds.get('critical_temp', 35.0),
            'warning': max_temp >= self.thresholds.get('warning_temp', 25.0),
            'normal': max_temp < self.thresholds.get('warning_temp', 25.0)
        }
        
        return status
    
    def process_directory(self, images_dir):
        """Process all images in directory"""
        results = []
        
        if not os.path.exists(images_dir):
            return {'error': f'Directory {images_dir} not found'}
        
        image_files = [f for f in os.listdir(images_dir) 
                    if f.lower().endswith(('.jpg', '.jpeg', '.tif', '.tiff'))]
        
        for image_file in image_files:
            image_path = os.path.join(images_dir, image_file)
            metadata = self.extract_image_metadata(image_path)
            metadata['threshold_status'] = self.check_temperature_thresholds(metadata)
            results.append(metadata)
        
        return results

if __name__ == "__main__":
    # Test the extractor
    extractor = FLIRMetadataExtractor()
    test_results = extractor.process_directory("images/")
    print(json.dumps(test_results, indent=2))
