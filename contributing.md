# Contributing Guidelines

Thank you for your interest in contributing to RaftKV.

This project implements a simplified but correct version of the Raft consensus
algorithm for educational purposes. We welcome contributions in the following areas:

- bug fixes and reliability improvements
- performance enhancements
- correctness testing and validation
- documentation improvements

## Development Setup

1. Clone repo.
2. Open three terminals.
3. Run nodes:
   python src/node/raft_node.py 1
   python src/node/raft_node.py 2
   python src/node/raft_node.py 3

4. Start client:
   python src/client/client.py

## Pull Requests

- describe the change
- include test cases
- update docs if needed
