// C++ program to implement huffman coding

#include <iostream>
#include <fstream>
#include <sstream>
#include <unordered_map>
#include <vector>
using namespace std;

// A Huffman tree node
struct Node {
    char ch;
    int freq;
    Node* left;
    Node* right;
    Node(char ch, int freq)
        : ch(ch)
        , freq(freq)
        , left(nullptr)
        , right(nullptr)
    {
    }
    Node(char ch, int freq, Node* left, Node* right)
        : ch(ch)
        , freq(freq)
        , left(left)
        , right(right)
    {
    }
};

// Custom MinHeap implementation to replace std::priority_queue
class MinHeap {
private:
    vector<Node*> heap;

    void heapifyDown(int index) {
        int smallest = index;
        int left = 2 * index + 1;
        int right = 2 * index + 2;

        if (left < heap.size() && heap[left]->freq < heap[smallest]->freq) {
            smallest = left;
        }
        if (right < heap.size() && heap[right]->freq < heap[smallest]->freq) {
            smallest = right;
        }

        if (smallest != index) {
            swap(heap[index], heap[smallest]);
            heapifyDown(smallest);
        }
    }

    void heapifyUp(int index) {
        if (index == 0) return;
        int parent = (index - 1) / 2;

        if (heap[index]->freq < heap[parent]->freq) {
            swap(heap[index], heap[parent]);
            heapifyUp(parent);
        }
    }

public:
    void push(Node* node) {
        heap.push_back(node);
        heapifyUp(heap.size() - 1);
    }

    Node* pop() {
        if (heap.empty()) return nullptr;

        Node* minNode = heap.front();
        heap[0] = heap.back();
        heap.pop_back();

        if (!heap.empty()) {
            heapifyDown(0);
        }
        return minNode;
    }

    Node* top() {
        if (heap.empty()) return nullptr;
        return heap.front();
    }

    size_t size() const {
        return heap.size();
    }
};

// Function to print the Huffman Codes
void printCodes(Node* root, string str,
                unordered_map<char, string>& huffmanCode)
{
    if (root == nullptr)
        return;

    // Found a leaf node
    if (!root->left && !root->right) {
        huffmanCode[root->ch] = str;
    }

    printCodes(root->left, str + "0", huffmanCode);
    printCodes(root->right, str + "1", huffmanCode);
}

// Helper to free the tree memory
void freeTree(Node* root) {
    if (root == nullptr) return;
    freeTree(root->left);
    freeTree(root->right);
    delete root;
}

// Function to build the Huffman Tree and generate Huffman
// Codes
void buildHuffmanTree(string text)
{
    // Count frequency of appearance of each character and
    // store it in a map
    unordered_map<char, int> freq;
    for (char ch : text) {
        freq[ch]++;
    }

    // Create a custom min-heap to store live nodes of the
    // Huffman tree
    MinHeap pq;

    // Create a leaf node for each character and add it to
    // the priority queue
    for (auto pair : freq) {
        pq.push(new Node(pair.first, pair.second));
    }

    // Do till there is more than one node in the queue
    while (pq.size() != 1) {
        // Remove the two nodes of highest priority (lowest
        // frequency) from the queue
        Node* left = pq.pop();
        Node* right = pq.pop();

        // Create a new internal node with these two nodes
        // as children and with frequency equal to the sum
        // of the two nodes' frequencies
        int sum = left->freq + right->freq;
        pq.push(new Node('\0', sum, left, right));
    }

    // Root stores pointer to the root of the Huffman Tree
    Node* root = pq.top();

    // Traverse the Huffman Tree and store Huffman Codes in
    // a map
    unordered_map<char, string> huffmanCode;
    printCodes(root, "", huffmanCode);

    // Print Huffman Codes (limited to first 10 for readability)
    cout << "Huffman Codes (sample):\n";
    int count = 0;
    for (auto pair : huffmanCode) {
        if (count++ >= 10) break;
        if (pair.first == '\n') cout << "[newline] " << pair.second << "\n";
        else if (pair.first == ' ') cout << "[space] " << pair.second << "\n";
        else cout << pair.first << " " << pair.second << "\n";
    }

    // Print original string size instead of the full 13k word string
    cout << "\nOriginal string length: " << text.length() << " characters\n";

    // Print encoded string size
    string str = "";
    for (char ch : text) {
        str += huffmanCode[ch];
    }
    cout << "Encoded string length: " << str.length() << " bits\n";

    // Function to decode a given Huffman encoded string
    auto decode = [&](string str) {
        string decodedStr = "";
        Node* curr = root;
        for (char bit : str) {
            if (bit == '0') {
                curr = curr->left;
            }
            else {
                curr = curr->right;
            }

            // Reached a leaf node
            if (!curr->left && !curr->right) {
                decodedStr += curr->ch;
                curr = root;
            }
        }
        cout << "\nDecoded string matches original: " << (decodedStr == text ? "Yes" : "No") << "\n";
    };

    decode(str);

    // Clean up memory
    freeTree(root);
}

// Helper function to read file contents into a string
string readFile(const string& filename) {
    ifstream file(filename);
    if (!file.is_open()) {
        cerr << "Error: Could not open the file " << filename << endl;
        return "";
    }
    stringstream buffer;
    buffer << file.rdbuf();
    return buffer.str();
}

int main()
{
    string basePath = "Module Seven Short Paper Data Sets/Module 7 Data Set-";

    for (int i = 1; i < 5; i++) {
        string currentFilename = basePath + to_string(i) + ".csv";
        string text = readFile(currentFilename);

        if (!text.empty()) {
            buildHuffmanTree(text);
        }
    }


    return 0;
}
