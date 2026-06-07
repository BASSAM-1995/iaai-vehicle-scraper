# IAAI Vehicle Auction Scraper

Scrapes vehicle auction data from IAAI (Insurance Auto Auctions) using undetected-chromedriver with anti-detection capabilities.

## Features

- **Anti-bot bypass**: Uses `undetected-chromedriver` to evade Cloudflare and security challenges
- **Cookie persistence**: Saves and reuses session cookies across runs
- **Multi-page extraction**: Navigates through paginated results with user confirmation
- **Multi-site**: Supports scraping multiple vehicle categories/URLs in one run
- **Rich data extraction**: Captures title, VIN, stock number, damage type, odometer, engine, transmission, ACV value, and more
- **Dual export**: Saves to both CSV and JSON formats

## Extracted Fields

| Field | Description |
|-------|-------------|
| Title | Vehicle name (e.g., "2020 Honda Accord") |
| Stock_Number | IAAI stock number |
| VIN | Vehicle Identification Number |
| Title_Status | Clean, Salvage, etc. |
| Primary_Damage | Front end, Rear end, etc. |
| Odometer | Mileage reading |
| Engine | Engine specifications |
| Fuel_Type | Gasoline, Diesel, Hybrid, etc. |
| Transmission | Automatic, Manual |
| Body_Style | Sedan, SUV, Coupe, etc. |
| ACV | Actual Cash Value |

## Requirements

- Python 3.8+
- Chrome browser installed

## Installation

```bash
pip install -r requirements.txt
```

## Usage

```python
from scraper import IAAIVehicleExtractor

extractor = IAAIVehicleExtractor(
    cookies_file="cookies.json",
    output_dir="output"
)
extractor.run(pages_per_url=2)
```

Or run directly:

```bash
python scraper.py
```

## Project Structure

```
iaai-vehicle-scraper/
  scraper.py          # Main extractor class
  requirements.txt    # Python dependencies
  cookies.json        # Session cookies (auto-generated)
  output/             # Exported CSV/JSON files
```
