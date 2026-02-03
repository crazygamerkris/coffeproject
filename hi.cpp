#include <iostream>
#include <string>
#include <windows.h> // For Sleep function

int main() {
    // Set console code page to UTF-8 so console can display UTF-8 characters
    SetConsoleOutputCP(CP_UTF8);
    // Disable buffering for standard output
    setvbuf(stdout, nullptr, _IONBF, 0);

    while (true) {
        std::cout << "hi" << std::endl;
        Sleep(100); // Sleep for 100 milliseconds
    }
    return 0;
}
