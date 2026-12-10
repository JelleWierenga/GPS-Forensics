# GPS-Forensics
A collection of the stuff i made for GPS Forensics. The specific GPS tracker will NOT be disclosed due to ongoing investigations



# Code

## uart_decoder
The UART decoder converts raw digital signals captured using a Saleae Logic Pro 16 logic analyzer into readable byte-level data.

### input
The script takes a .csv file exported from Saleae logic 2 as input. The original .sal file format is currently not supported, hence the use of a CSV export.

The CSV file contains three columns:

|       Column |                                                         Desciption |
|-------------:|-------------------------------------------------------------------:|
| **Time [s]** | Relative timestamps in seconds since the start of the acquisition. |
|  **Channel 0** |                                     Digital signal state (0 or 1). |
|    **Channel 1** |                                     Digital signal state (0 or 1). |

During the acquisition, only two channels were used. Both channels are decoded independently.

### Decoding process
The decoder detects falling edges in the digital signal to identify potential UART start bits. using the configured baud rate, the script calculates the duration of a single bit andd samples the signal at the middlepoint of each bit.

The start and stop bits are validated before the eight data bits are converted into a byte.

The following UART configuration is currently used:

|   Parameter | Value |
|------------:|---:|
| **Baud rate** | 115200 |
|   **Data bits** | 8 |
|      **Parity** | None |
|   **Stop bits** | 1 |
|   **Bit order** | LSB first |
|  **Idle state** | HIGH |

The baud rate can be adjusted when calling the decoding function.

### Output
The decoded data is exported to two seperate CSV files in the data/ directory:
* decoded_channel_0.csv
* decoded_channel_1.csv

Each output file contains the following columns:

| Column | Description |
|---:|---:|
| **Time** | Relative timestamp of the detected start bite |
| **Decimal** | Decimal representation of the decoded byte. |
| **Hex** | Hexadecimal representation of the decoded byte. |
| **ASCII** | ASCII representation of the decoded byte. Not-printable characters are represented by a period. |

The decoder is protocol-independent and does not interpret the contents of the decoded communication. Further interpretation, such as the extraction of NMEA messages, is handled by a seperate module.
