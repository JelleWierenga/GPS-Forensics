import pandas as pd
import numpy as np
from pathlib import Path


df = pd.read_csv("digital.csv")

df.columns = df.columns.str.replace(r"\s+", " ", regex=True).str.strip()

channel_0 = df[["Time [s]", "Channel 0"]].copy()
channel_1 = df[["Time [s]", "Channel 1"]].copy()

print(channel_0.head())
print(channel_1.head())

def decode_uart(df, channel, baudrate=115200):
    times = df["Time [s]"].to_numpy()
    signal = df[channel].to_numpy()

    bit_time = 1 / baudrate
    decoded = []
    next_start = -np.inf

    def get_bit(timestamp):
        idx = np.searchsorted(times, timestamp, side="right") - 1
        return int(signal[idx])

    for i in range(1, len(signal)):

        if signal[i - 1] == 1 and signal[i] == 0:
            start = times[i]

            if start < next_start:
                continue

            if start + 9.5 * bit_time > times[-1]:
                break

            if get_bit(start + 0.5 * bit_time) != 0:
                continue

            value = 0

            for bit in range(8):
                sample_time = start + (1.5 + bit) * bit_time
                value |= get_bit(sample_time) << bit

            if get_bit(start + 9.5 * bit_time) != 1:
                continue

            decoded.append({
                "Time": start,
                "Decimal": value,
                "Hex": f"{value:02X}",
                "ASCII": chr(value) if 32 <= value <= 126 else "."
            })

            next_start = start + 9.5 * bit_time

    return pd.DataFrame(
        decoded,
        columns=["Time", "Decimal", "Hex", "ASCII"]
    )


ch0 = decode_uart(df, "Channel 0", baudrate=115200)
ch1 = decode_uart(df, "Channel 1", baudrate=115200)

print("Channel 0:")
print(ch0)

print("Channel 1:")
print(ch1)

ROOT_DIR = Path(__file__).resolve().parent.parent

DATA_DIR = ROOT_DIR / "data"

DATA_DIR.mkdir(parents=True, exist_ok=True)

ch0.to_csv(DATA_DIR / "decoded_channel_0.csv", index=False)
ch1.to_csv(DATA_DIR / "decoded_channel_1.csv", index=False)