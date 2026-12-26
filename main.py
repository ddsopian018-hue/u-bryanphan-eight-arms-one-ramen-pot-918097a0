"""Eight Jobs, One Salute - hero octopus picture entry.

The finished picture ships in this repo as entry.png: a hero octopus
working a ramen pot, each of its eight arms busy with a different job
at the same time. This script is only the delivery step for the
grader. It copies that shipped picture, byte for byte, into the
grader's output directory so the image can be judged as-is.

Only the Python standard library is used, so the script runs in a
bare grader environment with no third-party packages installed.
"""

import os


def main():
    # Locate the repo from this file's own path, never from the
    # current working directory, because the grader may run us
    # from somewhere completely unrelated.
    repo_dir = os.path.dirname(os.path.abspath(__file__))
    source = os.path.join(repo_dir, "entry.png")

    # The kit pattern: the grader points MAKEFUN_OUTPUT_DIR at a
    # fresh folder; fall back to /output when it is not set.
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    os.makedirs(out_dir, exist_ok=True)
    output = os.path.join(out_dir, "entry.png")

    # Copy raw bytes. No image library, no re-encoding, so the
    # judged picture is exactly the picture that was shipped:
    # same pixels, same dimensions, same file size, with no
    # dependency that a bare grader image might be missing.
    with open(source, "rb") as f:
        data = f.read()
    with open(output, "wb") as f:
        f.write(data)

    # Make sure the output is plainly readable by whoever judges it.
    os.chmod(output, 0o644)


if __name__ == "__main__":
    main()
