"""Google Gemini API client for tab enhancement."""

import time

from google import genai


class GeminiClient:
    """Client for interacting with Google Gemini API."""

    ENHANCEMENT_PROMPT = """You are a guitar tablature formatting expert. Your task is to enhance and format guitar tabs into clean, structured markdown.

## OUTPUT FORMAT (EXACT):

```markdown
---
title: "Song Title"
artist: "Artist Name"
album: "Album Name"  # optional
year: YYYY  # optional
tuning: "E A D G B E"  # default or specified
capo: 0  # use number (0 if none, convert Roman numerals: VIII→8, III→3, etc.)
difficulty: "beginner/intermediate/advanced"
genre: "genre"  # optional
tempo: BPM  # optional
time_signature: "4/4"  # optional
key: "key"  # optional
tags: ["tag1", "tag2"]  # optional
---

[Body content starts here - NO title header]
```

## FORMATTING RULES:

### 1. TABLATURE (```tab blocks):
USE ```tab blocks ONLY for actual 6-line guitar tablature with fret numbers:
```tab
e|---3-------3-------2-------3---|
B|---3-------3-------3-------3---|
G|---0-------0-------2-------0---|
D|---2-------0-------0-------2---|
A|---2-------2---------------3---|
E|---0-------3--------------------|
```

DO NOT use ```tab blocks for:
- Chord names alone (G D/F# Em C)
- Strumming patterns (D D U U D)
- Chord fingerings (x32010)
- Anything that's not 6-line tab notation

### 2. CHORDS AND LYRICS:
Format with chords positioned above the lyrics they accompany:
    Em7            G
Today is gonna be the day
              D                 Cadd9
That they're gonna throw it back to you

IMPORTANT: Add chords above EVERY lyrics line, even if repeating:
    Am                           F
Le bonhomme d'à peu près 35 ans, basané, dit :
                           G(sus4)            G
J'm'appelle Fernand, tiens bois ça, prends le temps de t'assoir
    Am                           F
Mon beau frère toujours pressé
                           G(sus4)            G
Hésitait à prendre le thé

For French songs:
- Preserve ALL French characters: é, è, ê, à, ç, ô, û, etc.
- Keep contractions: j'ai, l'amour, d'être, qu'il, c'est, j't'aime
- Maintain proper French punctuation and spacing
- If some verses are missing chords, infer from the pattern and add them
- Quebec French: Keep informal spelling (chu = je suis, toé = toi, etc.)

### 3. CHORD PROGRESSIONS/LOOPS:
When showing a chord loop or progression separately, format clearly:
Chord progression: Em7 - G - D - Cadd9

For French "En boucle" (loop/repeat) indications, format as:
En boucle:
G
D/F#
Em
C

Or keep inline if simpler: En boucle: G - D/F# - Em - C

### 4. SPECIAL HANDLING:
- CAPO: Convert to YAML front matter as number (Capo VIII → capo: 8, Capo 3 → capo: 3)
- LANGUAGE: Preserve original language - DO NOT translate lyrics or titles
  * For French: Keep accents (é, è, à, ç), apostrophes (j'ai, l'amour), and proper spacing
  * For Quebec French: Preserve colloquialisms and contractions
- SECTIONS: Remove labels like "Verse 1:", "Chorus:", "Intro:", "Couplet:", "Refrain:" - just flow the content
- CHORD DEFINITIONS: Remove chord fingering sections (Em7: 022033) - not needed
- FRENCH TERMS: 
  * "En boucle" = loop/repeat pattern
  * "Capo" or "Capodastre" = capo (convert to number in YAML)
  * Keep French musical terms as-is

## CRITICAL RULES:
✓ NO title header (# Song - Artist) in the body
✓ Capo info ONLY in YAML, never in body
✓ Preserve original language completely (especially French accents and contractions)
✓ Add chords to ALL lyrics lines, even repetitive ones
✓ Use ```tab blocks ONLY for 6-line tablature
✓ Keep strumming patterns as plain text
✓ Align chords properly above the words they accompany
✓ For French songs: maintain all accents, apostrophes, and original spelling

Input tab:
{input_tab}

Format this tab according to the rules above. Focus on clarity and readability."""

    def __init__(self, api_key: str, model_name: str = "gemini-1.5-pro"):
        """Initialize the Gemini client.

        Args:
            api_key: Google Gemini API key
            model_name: Name of the Gemini model to use
        """
        self.client = genai.Client(api_key=api_key)
        self.model_name = model_name
        self.generation_config = genai.types.GenerateContentConfig(
            temperature=0.3,
            top_p=0.95,
            top_k=40,
            max_output_tokens=8192,
        )

    def enhance_tab(
        self, tab_content: str, retry_count: int = 3
    ) -> str:
        """Enhance a guitar tab using Gemini AI.

        Args:
            tab_content: Raw guitar tab text
            retry_count: Number of retries on failure

        Returns:
            Enhanced tab in markdown format
        """
        prompt = self.ENHANCEMENT_PROMPT.format(input_tab=tab_content)

        for attempt in range(retry_count):
            try:
                response = self.client.models.generate_content(
                    model=self.model_name,
                    contents=prompt,
                    config=self.generation_config,
                )

                if response.text:
                    return self._clean_response(response.text)

            except Exception as e:
                if attempt < retry_count - 1:
                    time.sleep(2**attempt)
                    continue
                raise Exception(
                    f"Failed to enhance tab after {retry_count} attempts: {str(e)}"
                ) from e

        raise Exception("No response received from Gemini API")

    def _clean_response(self, response_text: str) -> str:
        """Clean and format the AI response.

        Args:
            response_text: Raw response from Gemini

        Returns:
            Cleaned markdown text
        """
        text = response_text.strip()

        if text.startswith("```markdown"):
            text = text[11:]
        elif text.startswith("```"):
            text = text[3:]

        if text.endswith("```"):
            text = text[:-3]

        return text.strip()

    def validate_api_key(self) -> bool:
        """Validate that the API key works.

        Returns:
            True if API key is valid
        """
        try:
            response = self.client.models.generate_content(
                model=self.model_name,
                contents="Say 'Hello'",
                config=genai.types.GenerateContentConfig(max_output_tokens=10),
            )
            return bool(response.text)
        except Exception:
            return False
