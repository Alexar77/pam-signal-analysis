# PAM Signal and Power Spectral Density

A Python script that turns a sequence of bits into a PAM (pulse amplitude modulation) signal, and then studies its spectrum.

I wrote it for a signals and communications assignment at Harokopio University of Athens. The code comments, the output and the plot labels are in Greek.

## What it does

1. Splits the bits into groups and adds zeros at the end if the last group is not full.
2. Reads each group as a Gray code and finds its symbol.
3. Gives each symbol an amplitude, `A = 2m - M + 1`.
4. Builds the signal with triangular pulses at 1 Gbit/s.
5. Calculates the Fourier transform of the pulse in two ways, with an FFT and with the formula, and compares them.
6. Calculates the power spectral density of the signal.

With the default settings it uses 32 levels, so each symbol carries 5 bits.

## Results

The signal for the default bits:

![PAM signal with triangular pulses](images/pam_signal.png)

The FFT and the formula give the same curve:

![Spectrum of the pulse, FFT and formula](images/pulse_spectrum.png)

The power spectral density:

![Power spectral density](images/power_spectral_density.png)

## Run it

```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt

python pam_signal.py
```

The plots open one after the other, and are also saved in `images/`. To try other values, change `input_bits`, `P` (sets the number of levels) or `N` (samples per symbol) at the top of the script.

## Changes since the coursework version

- For some settings the time axis had one sample too many, because of decimal rounding. It now always has the right length.
- With more than 1,024 samples per symbol, the FFT cut the end of the pulse. It now covers the whole pulse.
- The frequency plots now show the part of the spectrum that matters, in GHz.
- The plots are saved as images.

I checked the script with 108 combinations of bits, levels and samples. The FFT and the formula never differed by more than 0.02% of the highest value. This check is not part of the repository.

## Author

Alex Aratos
