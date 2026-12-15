"""
Record EEG data from OpenBCI GUI app and save as CSV.

Requirements:
    pip install pylsl pandas

Steps before running:
    1. Open OpenBCI GUI and connect your Cyton board.
    2. In the GUI: Networking -> Protocol: LSL -> Stream Type: EEG -> Start LSL.
    3. Run this script.
"""

import time
import csv
import os
import threading
from pylsl import StreamInlet, resolve_byprop


# ─────────────────────────────────────────────
# CONFIG
# ─────────────────────────────────────────────
RECORD_DURATION = 60
OUTPUT_DIR = r"E:\BCI_Mental_Stability"
SESSION_LABEL = "velmurugansir2_con"
STREAM_TYPE = "EEG"
# ─────────────────────────────────────────────


def make_output_path(output_dir, label):
    os.makedirs(output_dir, exist_ok=True)
    return os.path.join(output_dir, f"{label}.csv")


def get_channel_names(inlet):
    info = inlet.info()
    ch_count = info.channel_count()
    channels = []

    try:
        ch = info.desc().child("channels").child("channel")
        for i in range(ch_count):
            label = ch.child_value("label")
            if label:
                channels.append(label)
            else:
                channels.append(f"Channel {i+1}")
            ch = ch.next_sibling()
    except Exception:
        channels = [f"Channel {i+1}" for i in range(ch_count)]

    if len(channels) != ch_count:
        channels = [f"Channel {i+1}" for i in range(ch_count)]

    return channels


def find_eeg_stream():
    print("Looking for LSL EEG stream from OpenBCI GUI...", flush=True)
    print("Make sure:", flush=True)
    print("1. Open OpenBCI GUI is running", flush=True)
    print("2. Board is connected", flush=True)
    print("3. Networking -> LSL -> Start LSL is enabled", flush=True)
    print("", flush=True)

    while True:
        streams = resolve_byprop("type", STREAM_TYPE, timeout=2)

        if streams:
            print(f"Found {len(streams)} EEG stream(s). Using the first one.\n", flush=True)
            return streams[0]

        print("No EEG stream found yet... retrying in 2 seconds", flush=True)
        time.sleep(2)


def record(duration, output_path):
    stream = find_eeg_stream()
    inlet = StreamInlet(stream)

    info = inlet.info()
    fs = info.nominal_srate()
    channel_count = info.channel_count()

    print("Connected to stream", flush=True)
    print(f"Name          : {info.name()}", flush=True)
    print(f"Type          : {info.type()}", flush=True)
    print(f"Channels      : {channel_count}", flush=True)
    print(f"Sampling Rate : {fs} Hz", flush=True)

    channel_names = get_channel_names(inlet)
    print(f"Channel Names : {channel_names}", flush=True)
    print(f"Saving to     : {output_path}", flush=True)
    print("", flush=True)

    if duration > 0:
        print(f"Recording for {duration} seconds...", flush=True)
    else:
        print("Recording until Ctrl+C...", flush=True)

    sample_count = 0
    start_time = time.time()
    stop_flag = threading.Event()

    def countdown():
        if duration > 0:
            time.sleep(duration)
            stop_flag.set()

    if duration > 0:
        threading.Thread(target=countdown, daemon=True).start()

    try:
        with open(output_path, "w", newline="") as f:
            writer = csv.writer(f)
            writer.writerow(["Timestamp"] + channel_names)

            try:
                while not stop_flag.is_set():
                    samples, timestamps = inlet.pull_chunk(timeout=1.0, max_samples=256)

                    if not samples:
                        elapsed = time.time() - start_time
                        print(f"\rWaiting for samples... {elapsed:.1f}s", end="", flush=True)
                        continue

                    for ts, sample in zip(timestamps, samples):
                        writer.writerow([f"{ts:.7f}"] + list(sample))
                        sample_count += 1

                    f.flush()

                    elapsed = time.time() - start_time
                    print(
                        f"\rElapsed: {elapsed:6.1f}s | Samples: {sample_count:6d}",
                        end="",
                        flush=True
                    )

            except KeyboardInterrupt:
                print("\nStopped by user.", flush=True)

    except PermissionError:
        print("\n\nERROR: Cannot write to file.", flush=True)
        print(f"File is locked or permission denied: {output_path}", flush=True)
        print("Close the CSV file if it is open in Excel or any other app.", flush=True)
        return

    elapsed = time.time() - start_time
    print("\n", flush=True)
    print("Recording complete", flush=True)
    print(f"Duration : {elapsed:.1f} seconds", flush=True)
    print(f"Samples  : {sample_count}", flush=True)
    print(f"File     : {output_path}", flush=True)


if __name__ == "__main__":
    out_path = make_output_path(OUTPUT_DIR, SESSION_LABEL)
    print(f"Output file will be: {out_path}", flush=True)
    record(RECORD_DURATION, out_path)