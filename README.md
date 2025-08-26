# Rechord - AI-Powered Guitar Tab Enhancement Tool

Rechord is a Python CLI application that uses Google's Gemini AI to enhance and format guitar tablature text files into structured markdown with YAML front matter.

## Features

- 🎸 **Smart Tab Enhancement**: Automatically identifies song metadata and structures tabs
- 📝 **Clean Formatting**: Outputs readable markdown with YAML front matter
- 🤖 **AI-Powered**: Uses Google Gemini for intelligent tab enhancement
- 🎵 **Smart Naming**: Auto-generates `artist-song-name.md` filenames
- 📊 **Batch Processing**: Process multiple tab files at once
- ✅ **Format Validation**: Validates enhanced tab format

## Installation

### Prerequisites

- Python 3.9 or higher
- Google Gemini API key ([Get one here](https://makersuite.google.com/app/apikey))

### Install from Source

```bash
# Clone the repository
git clone https://github.com/betaflag/rechord.git
cd rechord

# Create virtual environment (recommended)
python -m venv .venv
source .venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Install the package
pip install -e .
```

## Configuration

Set your Google Gemini API key as an environment variable:

```bash
export GEMINI_API_KEY="your-api-key-here"
```

Or create a `.env` file in the project directory:

```bash
cp .env.example .env
# Edit .env and add your API key
```

## Usage

### Basic Enhancement

Enhance a single guitar tab file:

```bash
rechord enhance input_tab.txt
```

This will create an enhanced version saved as `artist-song-name.md` (automatically generated from the song's metadata).

### Specify Output File

```bash
rechord enhance input_tab.txt -o enhanced_tab.md
```

### Batch Processing

Process multiple tab files using glob patterns:

```bash
# Process all .txt files in current directory
rechord batch "*.txt" --output-dir ./enhanced

# Process all .txt files recursively
rechord batch "**/*.txt" --output-dir ./enhanced --recursive

# Process files in specific directory
rechord batch "tabs/*.txt" --output-dir ./enhanced

# Process multiple file types
rechord batch "{*.txt,*.tab}" --output-dir ./enhanced

# Process with validation
rechord batch "*.txt" --output-dir ./enhanced --validate
```

Output files will be named using the `artist-song-name.md` format.

### Validate Format

Check if a markdown tab file is properly formatted:

```bash
rechord validate enhanced_tab.md
```

### Additional Options

```bash
# Dry run - see what would be done without doing it
rechord enhance tab.txt --dry-run

# Validate output after enhancement
rechord enhance tab.txt --validate

# Use API key directly (instead of environment variable)
rechord enhance tab.txt --api-key "your-api-key"
```

## Output Format

Rechord enhances tabs into a clean, readable markdown format with YAML front matter:

```markdown
---
title: "Song Title"
artist: "Artist Name"
album: "Album Name"
year: 2024
tuning: "E A D G B E"
capo: 2
difficulty: "intermediate"
genre: "rock"
tempo: 120
time_signature: "4/4"
key: "G major"
tags: ["acoustic", "fingerpicking"]
---

For actual guitar tablature (6-line notation):
```tab
e|---0---2---3---|
B|---1---3---0---|
G|---0---2---0---|
D|---2---0---0---|
A|---3-------2---|
E|-----------3---|
```

For lyrics with chords positioned above:
    C              G
First line of lyrics here
    Am             F
Second line of lyrics

      Em                    G
Another verse or section
         D              C
With chords positioned above words
```

## Examples

The `examples/` directory contains:
- `input_tab.txt` - Sample raw guitar tab
- `output_tab.md` - Enhanced version showing the expected output format

## Development

### Running Tests

```bash
# Run all tests
pytest tests/ -v

# Run with coverage
pytest tests/ --cov=rechord
```

### Code Quality

```bash
# Check linting
ruff check .

# Format code
ruff format .
```

### Project Structure

```
rechord/
├── rechord/              # Main package
│   ├── cli.py          # CLI interface
│   ├── formatter.py    # Tab formatting logic
│   ├── gemini_client.py # Gemini API client
│   └── models.py       # Data models
├── examples/           # Example files
├── tests/             # Test suite
└── README.md          # This file
```

## Troubleshooting

### API Key Issues

If you get an API key error:
1. Ensure your API key is set correctly in the environment or `.env` file
2. Check that your API key is valid and has not exceeded quotas
3. Try validating with: `export GEMINI_API_KEY="your-key" && rechord enhance --dry-run test.txt`

### Rate Limiting

If you encounter rate limiting:
- The tool automatically retries with exponential backoff
- For batch processing, consider adding delays between files
- Check your Gemini API quota limits

### Format Validation Errors

If validation fails:
- Ensure required metadata fields (title, artist) are present
- Check that the markdown structure is properly formatted
- Review the enhanced output for any malformed sections

## Contributing

Contributions are welcome! Please feel free to submit pull requests.

## License

MIT License - see LICENSE file for details

## Acknowledgments

- Built with Google's Gemini AI
- Inspired by the guitar tab community
- Uses Click for CLI interface