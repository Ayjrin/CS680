import os
import time

class Node:
    def __init__(self, char, freq):
        self.char = char
        self.freq = freq
        self.left = None
        self.right = None

class PriorityQueue:
    def __init__(self):
        self.queue = []

    def push(self, node):
        self.queue.append(node)
        self.queue.sort(key=lambda x: x.freq)

    def pop(self):
        return self.queue.pop(0)

    def __len__(self):
        return len(self.queue)

def build_huffman_tree(text_bytes):
    frequencies = {}
    for byte in text_bytes:
        if byte in frequencies:
            frequencies[byte] += 1
        else:
            frequencies[byte] = 1

    pq = PriorityQueue()
    for char, freq in frequencies.items():
        pq.push(Node(char, freq))

    if len(pq) == 0:
        return None
    if len(pq) == 1:
        node = pq.pop()
        root = Node(None, node.freq)
        root.left = node
        return root

    while len(pq) > 1:
        left = pq.pop()
        right = pq.pop()
        merged = Node(None, left.freq + right.freq)
        merged.left = left
        merged.right = right
        pq.push(merged)

    return pq.pop()

def build_codes(node, current_code, codes, reverse_codes):
    if node is None:
        return
    if node.char is not None:
        codes[node.char] = current_code
        reverse_codes[current_code] = node.char
        return
    build_codes(node.left, current_code + "0", codes, reverse_codes)
    build_codes(node.right, current_code + "1", codes, reverse_codes)

def get_encoded_text(text_bytes, codes):
    encoded_text = []
    for byte in text_bytes:
        encoded_text.append(codes[byte])
    return "".join(encoded_text)

def pad_encoded_text(encoded_text):
    extra_padding = 8 - len(encoded_text) % 8
    for i in range(extra_padding):
        encoded_text += "0"
    padded_info = "{0:08b}".format(extra_padding)
    encoded_text = padded_info + encoded_text
    return encoded_text

def get_byte_array(padded_encoded_text):
    if len(padded_encoded_text) % 8 != 0:
        print("Encoded text not padded properly")
        return bytearray()
    
    b = bytearray()
    for i in range(0, len(padded_encoded_text), 8):
        byte = padded_encoded_text[i:i+8]
        b.append(int(byte, 2))
    return b

def compress(input_path, output_path):
    with open(input_path, 'rb') as file:
        text_bytes = file.read()

    root = build_huffman_tree(text_bytes)
    codes = {}
    reverse_codes = {}
    build_codes(root, "", codes, reverse_codes)

    encoded_text = get_encoded_text(text_bytes, codes)
    padded_encoded_text = pad_encoded_text(encoded_text)
    b = get_byte_array(padded_encoded_text)

    frequencies = {}
    for byte in text_bytes:
        if byte in frequencies:
            frequencies[byte] += 1
        else:
            frequencies[byte] = 1

    with open(output_path, 'wb') as output:
        output.write(len(frequencies).to_bytes(4, byteorder='big'))
        for char, freq in frequencies.items():
            output.write(char.to_bytes(1, byteorder='big'))
            output.write(freq.to_bytes(4, byteorder='big'))
        output.write(bytes(b))

def remove_padding(padded_encoded_text):
    padded_info = padded_encoded_text[:8]
    extra_padding = int(padded_info, 2)
    padded_encoded_text = padded_encoded_text[8:]
    encoded_text = padded_encoded_text[:-extra_padding]
    return encoded_text

def decode_text(encoded_text, root):
    decoded_bytes = bytearray()
    current_node = root
    for bit in encoded_text:
        if bit == '0':
            current_node = current_node.left
        else:
            current_node = current_node.right
            
        if current_node.char is not None:
            decoded_bytes.append(current_node.char)
            current_node = root
            
    return decoded_bytes

def decompress(input_path, output_path):
    with open(input_path, 'rb') as file:
        num_keys_bytes = file.read(4)
        if not num_keys_bytes:
            return
        num_keys = int.from_bytes(num_keys_bytes, byteorder='big')
        frequencies = {}
        for _ in range(num_keys):
            char = int.from_bytes(file.read(1), byteorder='big')
            freq = int.from_bytes(file.read(4), byteorder='big')
            frequencies[char] = freq
            
        bit_string = ""
        byte = file.read(1)
        while len(byte) > 0:
            byte_val = ord(byte)
            bits = bin(byte_val)[2:].rjust(8, '0')
            bit_string += bits
            byte = file.read(1)

    pq = PriorityQueue()
    for char, freq in frequencies.items():
        pq.push(Node(char, freq))

    if len(pq) == 1:
        node = pq.pop()
        root = Node(None, node.freq)
        root.left = node
    else:
        while len(pq) > 1:
            left = pq.pop()
            right = pq.pop()
            merged = Node(None, left.freq + right.freq)
            merged.left = left
            merged.right = right
            pq.push(merged)
        root = pq.pop()

    encoded_text = remove_padding(bit_string)
    decoded_bytes = decode_text(encoded_text, root)

    with open(output_path, 'wb') as output:
        output.write(decoded_bytes)

def main():
    directory = "Project Data Sets"
    files = [os.path.join(directory, f) for f in os.listdir(directory) if f.endswith(".csv")]
    
    if not files:
        print("No CSV files found.")
        return

    test_file = files[0]
    compressed_file = test_file + ".huff"
    uncompressed_file = test_file + ".uncompressed.csv"

    print("Processing file:", test_file)

    start = time.time()
    with open(test_file, 'rb') as f:
        data = f.read()
    read_orig_time = time.time() - start
    print("Performance of reading the original data set: {:.4f} seconds".format(read_orig_time))

    start = time.time()
    compress(test_file, compressed_file)
    write_comp_time = time.time() - start
    print("Performance of writing the compressed data set: {:.4f} seconds".format(write_comp_time))

    start = time.time()
    with open(compressed_file, 'rb') as f:
        comp_data = f.read()
    read_comp_time = time.time() - start
    print("Performance of reading the compressed data set: {:.4f} seconds".format(read_comp_time))

    start = time.time()
    decompress(compressed_file, uncompressed_file)
    write_uncomp_time = time.time() - start
    print("Performance of writing the uncompressed data set: {:.4f} seconds".format(write_uncomp_time))

    orig_size = os.path.getsize(test_file)
    comp_size = os.path.getsize(compressed_file)
    print(f"Original Size: {orig_size} bytes")
    print(f"Compressed Size: {comp_size} bytes")
    print(f"Compression Ratio: {comp_size/orig_size:.2%}")

    with open(test_file, 'rb') as f1, open(uncompressed_file, 'rb') as f2:
        orig = f1.read()
        uncomp = f2.read()
        if orig == uncomp:
            print("Comparison of the uncompressed data set to the original data set: MATCHES EXACTLY")
        else:
            print("Comparison of the uncompressed data set to the original data set: DOES NOT MATCH")

if __name__ == "__main__":
    main()
