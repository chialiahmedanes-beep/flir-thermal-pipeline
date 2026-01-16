# FLIR Thermal Inspection PDF Pipeline

A complete Python proof-of-concept for automated FLIR thermal inspection PDF reporting.

## Features

- **Automated Metadata Extraction**: Extracts thermal data from FLIR images
- **Temperature Threshold Analysis**: Identifies critical/warning temperature ranges
- **Professional PDF Reports**: Generates detailed inspection reports with tables
- **Equipment Tracking**: Groups results by equipment ID
- **Batch Processing**: Handles multiple images in one run
- **Executive Summary**: Provides quick overview of inspection results

## Quick Start

### 1. Install Dependencies
```bash
pip install Pillow reportlab
```

### 2. Prepare Images
Place your FLIR thermal images in the `images/` directory:
```
FLIR_POC/
├── images/
│   ├── thermal_image_1.jpg
│   ├── thermal_image_2.jpeg
│   └── thermal_image_3.tif
├── output/          # Generated PDFs will appear here
└── config.json       # Configuration settings
```

### 3. Run Pipeline
```bash
python run.py
```

## Configuration

Edit `config.json` to customize:
- Temperature thresholds (critical/warning levels)
- Equipment defaults (camera ID, lens specs)
- Default emissivity values

```json
{
  "thresholds": {
    "critical_temp": 35.0,
    "warning_temp": 25.0,
    "default_emissivity": 0.95
  },
  "equipment_defaults": {
    "camera_id": "FLIR_A325sc",
    "lens_focal_length": 25,
    "detector_resolution": "640x480"
  }
}
```

## Output

The pipeline generates:
- **PDF Report**: Professional inspection report with executive summary
- **Detailed Tables**: Per-image thermal analysis
- **Equipment Sections**: Grouped by equipment ID
- **Alert Summary**: Critical/warning temperature counts

## File Structure

```
FLIR_POC/
├── run.py                    # Main pipeline runner
├── extract_metadata.py         # Metadata extraction
├── generate_pdf.py           # PDF generation
├── config.json              # Configuration
├── images/                  # Input images
├── output/                  # Generated PDFs
└── README.md                # This file
```

## Mock Data

For POC purposes, the system generates mock thermal data:
- Temperature ranges: 5-45°C (realistic for industrial inspections)
- Equipment IDs: EQ_1000-9999 format
- Random variations: Simulates different thermal scenarios

## Production Notes

For production use:
1. Replace mock data with actual FLIR SDK integration
2. Add real EXIF/thermal data extraction
3. Implement database storage for historical tracking
4. Add email notification for critical alerts
5. Include image thumbnails in PDF reports

## Troubleshooting

**Missing Images Error**: Ensure images are in `images/` directory
**PDF Generation Error**: Install required packages: `pip install Pillow reportlab`
**Permission Errors**: Ensure write access to `output/` directory

## Example Report Sections

1. **Executive Summary**: Total images, alert counts, timestamps
2. **Equipment Information**: Active cameras and their status
3. **Detailed Analysis**: Per-image temperature data and status
4. **Per-Equipment Summary**: Grouped analysis by equipment ID

This POC demonstrates a complete workflow from image processing to professional PDF reporting.
