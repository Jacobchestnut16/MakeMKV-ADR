from flask import Flask, render_template, Response, redirect, url_for
from utils.makemkv_util import ReadDisk
from formatter.DiskTitles import output_formatter
import pythoncom, wmi, platform, subprocess, json, time, os, re
from utils.disc_data_store import load_drive, save_drive

app = Flask(__name__)
results_cache = {}

def get_optical_drives():
    system = platform.system().lower()
    drives = []
    if system == "windows":
        pythoncom.CoInitialize()
        try:
            c = wmi.WMI()
            for d in c.Win32_CDROMDrive():
                if d.Drive:
                    drives.append(d.Drive + "\\")
        finally:
            pythoncom.CoUninitialize()
    elif system == "linux":
        drives = [f"/dev/{d}" for d in os.listdir("/dev") if d.startswith("sr")]
    elif system == "darwin":
        drives = [os.path.join("/Volumes", d) for d in os.listdir("/Volumes")]
    return drives


@app.route("/")
def index():
    drives = get_optical_drives()
    return render_template("index.html", drives=drives)


@app.route("/read/<path:drive>")
def read_disc(drive):
    def generate():
        process = subprocess.Popen(
            ["pymakemkv", "info", "-j", "--input", drive],
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            bufsize=1
        )

        json_lines = []
        inside_json = False
        brace_balance = 0

        for raw_line in process.stdout:
            line = raw_line.rstrip("\n")
            yield f"data: {line}\n\n"

            if not inside_json and line.strip().startswith("{"):
                inside_json = True
                brace_balance = line.count("{") - line.count("}")
                json_lines.append(line)
            elif inside_json:
                json_lines.append(line)
                brace_balance += line.count("{") - line.count("}")
                if brace_balance == 0:
                    inside_json = False

        process.wait()

        if json_lines:
            joined = "\n".join(json_lines)
            joined = joined.encode('utf-8', 'replace').decode('utf-8')
            joined = re.sub(r'[\x00-\x1F\x7F]', '', joined)
            try:
                parsed = json.loads(joined)
                formatted = output_formatter(parsed)
                results_cache[drive] = formatted  # store for table view
                if formatted:
                    save_drive(drive, formatted)
                    yield f"data: [COMPLETE]\n\n"
                else:
                    yield f"data: No JSON output detected from pymakemkv. Is the disc Corrupt/Dirty/Un-Readable? Failed to parse any data from disc.\n\n"
            except Exception as e:
                yield f"data: Error parsing JSON: {e}\n\n"
        else:
            yield f"data: No JSON output detected from pymakemkv.\n\n"

    return Response(generate(), mimetype="text/event-stream")


@app.route("/disc/<path:drive>")
def show_disc(drive):
    formatted = load_drive(drive)
    if not formatted:
        return redirect(url_for("index"))
    return render_template(
        "disc.html",
        drive=drive,
        results=formatted,
        drives=get_optical_drives()
    )


if __name__ == "__main__":
    app.run(debug=True, threaded=True)
