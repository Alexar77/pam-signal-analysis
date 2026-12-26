import os

import numpy as np
import matplotlib.pyplot as plt

# Οι εικόνες αποθηκεύονται εδώ
IMAGES_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'images')
os.makedirs(IMAGES_DIR, exist_ok=True)

# ============================
# 1. Ορισμός παραμέτρων συστήματος
# ============================
# Δεδομένα εισόδου
input_bits = '110101100011100010010011'  # Μπορεί να αλλάξει

# Αριθμός συμβόλων ανά PAM, σύμφωνα με την εκφώνηση
P = 7
if P <= 5:
    M = 2**(P + 3)
else:
    M = 2**(P - 2)
print("M =", M)  # Αναμενόμενα: 32

# Bits ανά σύμβολο (log2(M))
bits_per_symbol = int(np.log2(M))  # 5 για M=32

# Ρυθμός μετάδοσης bit: 1 Gbit/s
bit_rate = 1e9              # [bits/sec]
T_bit = 1/bit_rate          # Διάρκεια bit = 1 ns

# Διάρκεια συμβόλου: κάθε σύμβολο κωδικοποιεί bits_per_symbol bits
T_symbol = bits_per_symbol * T_bit  # για 5 bits, T_symbol = 5 ns

# Αριθμός δειγμάτων ανά σύμβολο (μπορεί να οριστεί ως παράμετρος)
N = 200  # π.χ. 200 δείγματα ανά σύμβολο

# ============================
# 2. Προετοιμασία ακολουθίας bits
# ============================
# Εξασφαλίζουμε ότι το input_bits έχει μήκος πολλαπλάσιο του bits_per_symbol
n_bits = len(input_bits)
if n_bits % bits_per_symbol != 0:
    # Αν δεν είναι, προσθέτουμε padding με '0'
    n_pad = bits_per_symbol - (n_bits % bits_per_symbol)
    input_bits += '0' * n_pad
    print(f"Προστέθηκαν {n_pad} μηδενικά για πλήρη ομαδοποίηση.")

# Ομαδοποιούμε τα bits σε ομάδες μήκους bits_per_symbol
n_symbols = len(input_bits) // bits_per_symbol
bit_groups = [input_bits[i*bits_per_symbol:(i+1)*bits_per_symbol] for i in range(n_symbols)]
print("Ομάδες bits:", bit_groups)

# ============================
# 3. Μετατροπή Gray code σε ακέραιο
# ============================
def gray_to_binary(gray_int):
    """
    Μετατρέπει έναν ακέραιο που αντιστοιχεί σε Gray κωδικοποίηση στον αντίστοιχο
    ακέραιο με δυαδική αναπαράσταση.
    Η μέθοδος είναι: b = 0; ενώ gray_int > 0, b ^= gray_int; gray_int >>= 1.
    """
    binary = 0
    while gray_int:
        binary ^= gray_int
        gray_int >>= 1
    return binary

# Για κάθε ομάδα bits, θεωρούμε ότι είναι γραμμένη σε Gray κωδικοποίηση,
# και υπολογίζουμε τον αντίστοιχο ακέραιο (ευρετήριο m)
symbol_indices = []
for bits in bit_groups:
    # Μετατροπή από δυαδική συμβολοσειρά σε ακέραιο (όμως αυτή είναι η Gray αναπαράσταση)
    gray_val = int(bits, 2)
    # Μετατροπή Gray -> binary
    m = gray_to_binary(gray_val)
    # Για έλεγχο: τα m πρέπει να είναι στο διάστημα 0 έως M-1
    if m >= M:
        print(f"Προειδοποίηση: Το ευρετήριο {m} υπερβαίνει το μέγιστο για M={M}")
    symbol_indices.append(m)
print("Ευρετήρια συμβόλων (μετά από Gray -> binary):", symbol_indices)

# ============================
# 4. Χαρτογράφηση συμβόλων σε επίπεδα PAM
# ============================
# Σύμφωνα με την εκφώνηση: A_m = β (2m - M + 1) με β=1
beta = 1
symbol_amplitudes = [beta * (2*m - M + 1) for m in symbol_indices]
print("Επίπεδα PAM:", symbol_amplitudes)

# ============================
# 5. Υπολογισμός της κυματομορφής x(t)
# ============================
# Ορίζουμε τον συνολικό χρόνο μετάδοσης
T_total = n_symbols * T_symbol

# Δημιουργούμε το time axis για το συνολικό σήμα: χρησιμοποιούμε δείγματα με βήμα T_symbol/N
dt = T_symbol / N
# Ακέραιος αριθμός δειγμάτων: το np.arange(0, T_total, dt) έδινε μερικές φορές
# ένα δείγμα παραπάνω, λόγω στρογγυλοποίησης των δεκαδικών
t = np.arange(n_symbols * N) * dt

# Δημιουργούμε ένα μηδενικό array για x(t)
x = np.zeros_like(t)

# Ορίζουμε την βασική κυματομορφή (τριγωνικός παλμός) για ένα σύμβολο
# Ορίζουμε p(t) για t στο [0, T_symbol]: ο παλμός έχει κορυφή στο T_symbol/2 και τιμή 1
t_p = np.linspace(0, T_symbol, N, endpoint=False)
# Τριγωνικός παλμός: p(t) = 1 - |(t - T_symbol/2)| / (T_symbol/2)
p = 1 - np.abs(t_p - T_symbol/2) / (T_symbol/2)

# Εύρεση του δείκτη εκκίνησης για κάθε σύμβολο στο array x(t)
for k, amplitude in enumerate(symbol_amplitudes):
    # Υπολογίζουμε το δείκτη στο x(t) που αντιστοιχεί στο χρόνο k*T_symbol
    start_index = int(k * N)
    end_index = start_index + N
    # Προσθέτουμε το κλιμακωμένο παλμό
    x[start_index:end_index] += amplitude * p

# ============================
# 6. Γραφική παράσταση
# ============================
plt.figure(figsize=(10, 4))
plt.plot(t * 1e9, x, label='PAM σήμα')
plt.xlabel('Χρόνος (ns)')
plt.ylabel('Πλάτος')
plt.title('Σήμα PAM με τριγωνικούς παλμούς')
plt.grid(True)
plt.legend()
plt.tight_layout()
plt.savefig(os.path.join(IMAGES_DIR, 'pam_signal.png'), dpi=130)
plt.show()


# =============================================================================
# Μέρος Β: Ανάλυση Φάσματος και Φασματική Πυκνότητα Ισχύος
# =============================================================================

# Στόχος: να υπολογίσουμε το φάσμα του τριγωνικού παλμού, P(f), τόσο αριθμητικά
# με FFT όσο και θεωρητικά, και στη συνέχεια να υπολογίσουμε την PSD:
# S_X(f) = (E{a_k^2} / T_symbol) * |P(f)|^2

# 1. Αριθμητικός υπολογισμός του P(f) μέσω FFT του παλμού p(t)
fft_points = max(1024, 4 * N)  # Αριθμός σημείων για την FFT (να μην κόβεται ο παλμός)
# Σημείωση: Πολλαπλασιάζουμε με το dt για σωστή κλίμακα (προσέγγιση του ολοκληρώματος)
P_f_fft = np.fft.fft(p, n=fft_points) * dt  
P_f_fft = np.fft.fftshift(P_f_fft)

# Δημιουργία άξονα συχνοτήτων
# Η διάταξη της fftfreq δίνεται από: Δf = 1/(n_points*dt)
df = 1.0 / (fft_points * dt)
f_axis = np.linspace(-1/(2*dt), 1/(2*dt) - df, fft_points)

# 2. Θεωρητικός υπολογισμός του P(f)
# Για τον τριγωνικό παλμό στο [0, T_symbol]:
# p(t) = 1 - |t - T_symbol/2|/(T_symbol/2)
# Μετά από κατάλληλες αλλαγές μεταβλητής, προκύπτει:
# P(f) = (T_symbol/2) * exp(-j*pi*f*T_symbol) * [sinc(f*T_symbol/2)]^2
def P_theoretical(f):
    # np.sinc(x) ορίζει sinc(x) = sin(pi*x)/(pi*x)
    return (T_symbol/2) * np.exp(-1j*np.pi*f*T_symbol) * (np.sinc(f * T_symbol/2))**2

P_f_th = P_theoretical(f_axis)
abs_P_f_fft = np.abs(P_f_fft)
abs_P_f_th = np.abs(P_f_th)

plt.figure(figsize=(10, 5))
plt.plot(f_axis / 1e9, abs_P_f_fft, 'b', label='Αριθμητικό |P(f)| (FFT)')
plt.plot(f_axis / 1e9, abs_P_f_th, 'r--', label='Θεωρητικό |P(f)|')
plt.xlabel('Συχνότητα (GHz)')
plt.xlim(-5 / T_symbol / 1e9, 5 / T_symbol / 1e9)  # κύριος λοβός και πρώτοι πλευρικοί
plt.ylabel('|P(f)|')
plt.title('Σύγκριση θεωρητικού και αριθμητικού P(f)')
plt.grid(True)
plt.legend()
plt.tight_layout()
plt.savefig(os.path.join(IMAGES_DIR, 'pulse_spectrum.png'), dpi=130)
plt.show()

# 3. Υπολογισμός της φασματικής πυκνότητας ισχύος Sₓ(f)
# Η σχέση είναι: Sₓ(f) = (E{aₖ²} / T_symbol) * |P(f)|².
# Για το σύστημα του Μέρους Α, όπου τα επίπεδα είναι Aₘ = 2m - 31 για m = 0, 1, ..., 31,
# η μέση τιμή E{aₖ²} υπολογίζεται ως:
#   E{aₖ²} = (1/M) * sum((2*m - (M-1))², m=0...M-1)
# Ας υπολογίσουμε το E{aₖ²} χρησιμοποιώντας το M:
m_values = np.arange(M)  # m = 0, 1, ..., M-1
E_ak2 = np.mean((2 * m_values - (M - 1))**2)
print("E{aₖ²} =", E_ak2)  # Αναμενόμενο αποτέλεσμα: 341
# Χρησιμοποιούμε την θεωρητική έκφραση του |P(f)| για τον υπολογισμό της PSD
S_X = (E_ak2 / T_symbol) * (abs_P_f_th)**2

plt.figure(figsize=(10, 5))
plt.plot(f_axis / 1e9, S_X, 'm', label='Φασματική πυκνότητα ισχύος S_X(f)')
plt.xlabel('Συχνότητα (GHz)')
plt.xlim(-5 / T_symbol / 1e9, 5 / T_symbol / 1e9)  # κύριος λοβός και πρώτοι πλευρικοί
plt.ylabel('S_X(f)')
plt.title('Φασματική πυκνότητα ισχύος του PAM σήματος')
plt.grid(True)
plt.legend()
plt.tight_layout()
plt.savefig(os.path.join(IMAGES_DIR, 'power_spectral_density.png'), dpi=130)
plt.show()
