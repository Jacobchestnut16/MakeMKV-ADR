import subprocess

def ReadDisk(path):
    # Run pymakemkv CLI
    process = subprocess.Popen(
        ["pymakemkv", "info", "-j", "--input", path],
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        bufsize=1
    )

    output = []
    for line in process.stdout:
        print(line.strip())  # this goes to your StreamCapture
        output.append(line)
    process.wait()

    return {"raw": "".join(output)}  # optional: return parsed info

def Copy(src, dest, titles=['all']):
    if len(titles) > 0:
        for title in titles:
            process = subprocess.Popen(
                ["pymakemkv", "mkv", "--input", src, "--output", dest, '--title',title, "--no-info"],
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                text=True,
                bufsize=1
            )
    else:
        process = subprocess.Popen(
            ["pymakemkv", "mkv", "--input", src, "--output", dest, '--title', titles[0], "--no-info"],
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            bufsize=1
        )
    pass

def Duplicate(src, dest):
    process = subprocess.Popen(
        ["pymakemkv", "backup", "--input", src, "--output", dest, '--decrypt', "--no-info"],
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        bufsize=1
    )
    pass
