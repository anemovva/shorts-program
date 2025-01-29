# Shorts Program

This project is designed to automate the creation of short videos using Reddit posts and parkour videos. The scripts `script.py` and `scriptlong.py` handle the process of generating audio from text, taking screenshots of Reddit posts, and overlaying text on video clips.

## Prerequisites

Make sure you have the following programs installed
- [ffmpeg](https://www.ffmpeg.org/)
- [uv](https://github.com/astral-sh/uv)

## Installation

1. Clone the repository:
    ```sh
    git clone https://github.com/yourusername/shorts-program.git
    cd shorts-program
    ```

2. Install the required Python packages:
    ```sh
    uv sync
    ```

    ## Directory Structure

    To run the scripts successfully, ensure you have the following directory structure in your project:

    ```
    shorts-program/
    ├── audiofiles/
    ├── parkourvids/
    ├── textfiles/
    │   └── long.txt
    ├── done/
    ├── usedvids/
    ├── script.py
    ├── scriptlong.py
    └── README.md
    ```

    - `audiofiles/`: This directory will store the generated audio files.
    - `parkourvids/`: Place your parkour video clips in this directory. The script will randomly select videos from here.
    - `textfiles/`: This directory should contain your `long.txt` file, which includes the Reddit stories to be processed into long videos, as well as your `todolist.txt` file which is the same for shorts.
    - `done/`: The final generated videos will be saved in this directory.
    - `usedvids/`: This directory can be used to store video clips that have already been used.

    Ensure these directories are created before running the scripts to avoid any errors.

## Running `script.py`

`script.py` processes a single Reddit post and generates a short video.

1. Prepare your `todolist.txt` file with the format:
    ```
    TITLE:<filename>
    <redditlink>
    <post title>
    <post text>
    ...
    ```

2. Run the script:
    ```sh
    uv run script.py
    ```

## Running `scriptlong.py`

`scriptlong.py` processes multiple Reddit posts and concatenates them into a longer video.

1. Prepare your `textfiles/long.txt` file with the format:
    ```
    PART<n>
    <story title>
    <reddit link>
    <story text>
    ...
    FINALE
    <end message>
    ```

2. Run the script:
    ```sh
    uv run scriptlong.py
    ```