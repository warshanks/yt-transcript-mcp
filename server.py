from mcp.server.fastmcp import FastMCP
import subprocess
import os
import glob
import tempfile
from transcript_cleaner import clean_vtt

# Initialize FastMCP
mcp = FastMCP("yt-transcript")

@mcp.tool()
def get_youtube_transcript(url: str) -> str:
    """
    Fetches and cleans the transcript for a YouTube video URL using yt-dlp.
    Attempts to get manual subtitles first, falling back to auto-generated subtitles.
    """
    with tempfile.TemporaryDirectory() as tmpdir:
        # Common options
        # we output to 'transcript' filename prefix in the temp dir
        output_tmpl = os.path.join(tmpdir, "transcript")

        # 1. Try manual subtitles
        # --write-subs: Write subtitle file
        # --skip-download: Do not download the video
        # --sub-langs "en.*": Prefer English (any variant)
        # --convert-subs vtt: Ensure we get VTT format
        cmd_manual = [
            "yt-dlp",
            "--write-subs",
            "--skip-download",
            "--sub-langs", "en",
            "--convert-subs", "vtt",
            "--output", output_tmpl,
            url
        ]

        success = False
        error_msg = ""

        try:
            subprocess.run(cmd_manual, check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
            # Check if file exists (yt-dlp might succeed but find no subs and not error if strict is off,
            # but usually it works. Let's explicitly check file presence below)
            success = True
        except subprocess.CalledProcessError as e:
            # If manual subs fail, try auto subs
            pass

        # If manual failed or didn't produce a file (we check file later, but let's try auto if we suspect failure)
        # Actually, let's check for file existence.
        # But yt-dlp might not produce file if no subs found.
        # Fallback logic:

        if not success or not glob.glob(os.path.join(tmpdir, "*.vtt")):
            # 2. Try auto subtitles
            cmd_auto = [
                "yt-dlp",
                "--write-auto-subs",
                "--skip-download",
                "--sub-langs", "en.*",
                "--convert-subs", "vtt",
                "--output", output_tmpl,
                url
            ]
            try:
                subprocess.run(cmd_auto, check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
                success = True
            except subprocess.CalledProcessError as e:
                return f"Error: Failed to fetch transcript with yt-dlp. {e.stderr.decode('utf-8', errors='ignore')}"

        # Find the resulting .vtt file
        files = glob.glob(os.path.join(tmpdir, "*.vtt"))
        if not files:
            return "Error: No transcript found (neither manual nor auto-generated subtitles available)."

        # Use the first file found
        vtt_path = files[0]

        try:
            with open(vtt_path, "r", encoding="utf-8") as f:
                content = f.read()

            cleaned_text = clean_vtt(content)
            return cleaned_text
        except Exception as e:
            return f"Error processing transcript file: {str(e)}"

if __name__ == "__main__":
    mcp.run()
