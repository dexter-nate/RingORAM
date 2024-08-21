Simplified RingORAM Model

Project Structure

    RingBridge.py: Contains the RingBridge class, which handles the core RingORAM operations including main functionalities.
    Utils.py: Provides utility functions for generating paths and eviction lists.
    Config.py: Contains configuration constants used throughout the project.
    ServerStorage.py: Defines server-side storage structures and operations.
    ClientStorage.py: Defines client-side storage structures and operations.
    Logger.py: Implements logging functionalities for server and client activities.
    CustomRandom.py: Provides custom random number generation used in ORAM operations.

Main Functionalities

    Initialization: Set up the RingORAM structure, including buckets and position maps.
    Block Access: Read or write data blocks while updating their positions.
    Path Eviction: Evict paths periodically to maintain privacy.
    Early Reshuffling: Reshuffle buckets to ensure balance and security.

Conclusion:

This project provides a simplified model of RingORAM, showcasing essential functionalities for privacy-preserving data access. It offers a clear implementation of key ORAM operations, making it a useful tool for understanding and experimenting with RingORAM concepts.
