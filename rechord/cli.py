#!/usr/bin/env python3
"""Command-line interface for the Rechord guitar tab enhancement tool."""

import glob
import sys
from pathlib import Path

import click
from dotenv import load_dotenv

from .formatter import TabFormatter
from .gemini_client import GeminiClient

load_dotenv()


@click.group()
@click.version_option(version="0.1.0")
def cli():
    """Rechord - AI-powered guitar tablature enhancement tool."""
    pass


@cli.command()
@click.argument("input_file", type=click.Path(exists=True, readable=True))
@click.option(
    "-o",
    "--output",
    type=click.Path(),
    help="Output file path (default: input_file with .md extension)",
)
@click.option(
    "--api-key",
    envvar="GEMINI_API_KEY",
    help="Google Gemini API key (or set GEMINI_API_KEY env var)",
)
@click.option(
    "--validate",
    is_flag=True,
    help="Validate the output format",
)
@click.option(
    "--dry-run",
    is_flag=True,
    help="Show what would be done without actually doing it",
)
def enhance(input_file, output, api_key, validate, dry_run):
    """Enhance a guitar tablature file using AI."""

    if not api_key:
        click.echo(
            "Error: GEMINI_API_KEY environment variable or --api-key option required",
            err=True,
        )
        sys.exit(1)

    input_path = Path(input_file)

    try:
        # Read the file first to get content for parsing metadata
        with open(input_path, encoding="utf-8") as f:
            content = f.read()

        client = GeminiClient(api_key=api_key)
        formatter = TabFormatter()

        # Enhance the content first to get metadata
        enhanced_content = client.enhance_tab(content)
        
        # Parse the enhanced content to extract metadata
        parsed = formatter.parse_tab(enhanced_content)
        
        if output:
            output_path = Path(output)
        else:
            # Use artist-song-name.md format
            artist = parsed["metadata"].get("artist", "unknown").lower().replace(" ", "-")
            title = parsed["metadata"].get("title", "untitled").lower().replace(" ", "-")
            # Clean up special characters
            artist = "".join(c if c.isalnum() or c == "-" else "" for c in artist)
            title = "".join(c if c.isalnum() or c == "-" else "" for c in title)
            output_path = input_path.parent / f"{artist}-{title}.md"

        if dry_run:
            click.echo(f"Would enhance: {input_path}")
            click.echo(f"Would save to: {output_path}")
            return

        click.echo(f"Processing: {input_path}")

        if validate:
            if not formatter.validate_format(enhanced_content):
                click.echo("Warning: Output validation failed", err=True)

        with open(output_path, "w", encoding="utf-8") as f:
            f.write(enhanced_content)

        click.echo(f"✓ Enhanced tab saved to: {output_path}")

    except Exception as e:
        click.echo(f"Error: {str(e)}", err=True)
        sys.exit(1)


@cli.command()
@click.argument("input_file", type=click.Path(exists=True, readable=True))
def validate(input_file):
    """Validate a markdown guitar tab file format."""

    input_path = Path(input_file)

    try:
        with open(input_path, encoding="utf-8") as f:
            content = f.read()

        formatter = TabFormatter()

        if formatter.validate_format(content):
            click.echo(f"✓ {input_path} is valid")
        else:
            click.echo(f"✗ {input_path} has validation errors", err=True)
            sys.exit(1)

    except Exception as e:
        click.echo(f"Error: {str(e)}", err=True)
        sys.exit(1)


@cli.command()
@click.argument("pattern")
@click.option(
    "--output-dir",
    type=click.Path(file_okay=False, dir_okay=True),
    help="Output directory for enhanced files (will be created if it doesn't exist)",
)
@click.option(
    "--api-key",
    envvar="GEMINI_API_KEY",
    help="Google Gemini API key (or set GEMINI_API_KEY env var)",
)
@click.option(
    "--validate",
    is_flag=True,
    help="Validate each output file after enhancement",
)
@click.option(
    "--recursive",
    "-r",
    is_flag=True,
    help="Enable recursive globbing with ** patterns",
)
def batch(pattern, output_dir, api_key, validate, recursive):
    """Process guitar tab files matching a glob pattern.
    
    Examples:
    
        # Process all .txt files in current directory
        rechord batch "*.txt" --output-dir ./enhanced
        
        # Process all .txt files recursively
        rechord batch "**/*.txt" --output-dir ./enhanced --recursive
        
        # Process files in specific directory
        rechord batch "tabs/*.txt" --output-dir ./enhanced
        
        # Process multiple patterns
        rechord batch "{*.txt,*.tab}" --output-dir ./enhanced
    """

    if not api_key:
        click.echo(
            "Error: GEMINI_API_KEY environment variable or --api-key option required",
            err=True,
        )
        sys.exit(1)

    # Find all matching files using glob
    input_files = glob.glob(pattern, recursive=recursive)
    
    # Filter out directories and convert to Path objects
    input_files = [Path(f) for f in input_files if Path(f).is_file()]
    
    if not input_files:
        click.echo(f"Error: No files matching '{pattern}' found", err=True)
        sys.exit(1)
    
    # Set up output directory
    if output_dir:
        output_path = Path(output_dir)
        output_path.mkdir(parents=True, exist_ok=True)
    else:
        # Default to current directory
        output_path = Path.cwd()
    
    click.echo(f"Found {len(input_files)} file(s) to process")
    
    client = GeminiClient(api_key=api_key)
    formatter = TabFormatter()

    success_count = 0
    error_count = 0

    with click.progressbar(input_files, label="Processing files") as files:
        for file_path in files:
            try:
                with open(file_path, encoding="utf-8") as f:
                    content = f.read()

                # Enhance the content
                enhanced_content = client.enhance_tab(content)
                
                # Parse to get metadata for filename
                parsed = formatter.parse_tab(enhanced_content)
                
                # Generate artist-song-name.md filename
                artist = parsed["metadata"].get("artist", "unknown").lower().replace(" ", "-")
                title = parsed["metadata"].get("title", "untitled").lower().replace(" ", "-")
                
                # Clean up special characters
                artist = "".join(c if c.isalnum() or c == "-" else "" for c in artist)
                title = "".join(c if c.isalnum() or c == "-" else "" for c in title)
                
                output_file = output_path / f"{artist}-{title}.md"
                
                # Check for duplicates and add number if needed
                counter = 1
                while output_file.exists():
                    output_file = output_path / f"{artist}-{title}-{counter}.md"
                    counter += 1
                
                # Validate if requested
                if validate and not formatter.validate_format(enhanced_content):
                    click.echo(f"\nWarning: Validation failed for {file_path.name}", err=True)

                with open(output_file, "w", encoding="utf-8") as f:
                    f.write(enhanced_content)

                success_count += 1

            except Exception as e:
                click.echo(f"\nError processing {file_path.name}: {str(e)}", err=True)
                error_count += 1

    click.echo(f"\n✓ Successfully processed: {success_count} files")
    if error_count > 0:
        click.echo(f"✗ Failed: {error_count} files", err=True)


def main():
    """Main entry point for the CLI."""
    cli()


if __name__ == "__main__":
    main()
