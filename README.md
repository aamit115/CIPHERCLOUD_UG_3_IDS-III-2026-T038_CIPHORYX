# CIPHERCLOUD

A private cloud file storage system that lets multiple users store and
manage files through a central server.

## Overview

CIPHERCLOUD provides a web-based interface for users to register, log
in, and manage their files. Each user has a separate storage folder on
the server. An admin dashboard provides an overview of users, stored
files, file metadata, and storage usage.

The project was developed as a learning project to apply Python
programming, C Data Structures, database management, file handling, and
computer networking.

## Features

-   User registration and login
-   File upload, viewing, downloading, and deletion
-   Separate storage folders for users
-   Admin dashboard for storage and file metadata monitoring
-   SQLite database for user records and file metadata
-   TCP socket communication between the web gateway and server
-   C source modules for file operations and Data Structures

## Technology Stack

  Component                Technology
  --------------------  -----------------------------
  Frontend                 HTML, CSS, JavaScript
  Web gateway              Python, Flask
  Server                   Python socket programming
  Communication            TCP sockets
  Database                 SQLite
  Data Structure modules   C
  Development tools        Visual Studio Code, GCC

## Architecture

1.  Users interact with CIPHERCLOUD through the web interface.
2.  The Flask web gateway receives browser requests.
3.  The gateway communicates with the Python socket server over TCP.
4.  The server processes authentication and file-management requests.
5.  SQLite stores user information and file metadata. Actual files are
    stored in user-specific folders.
6.  The project also contains C source modules for file operations and
    Data Structures.

**Note:** The active request-processing server is written in Python. The
C modules are included as project components; do not assume they are
called directly by the running Python server.

## Data Structures Included

The C source modules cover:

-   Arrays
-   Linked Lists
-   Stacks
-   Queues
-   Hashing
-   Trees

## Getting Started

### Requirements

-   Python 3.10 or later recommended
-   pip
-   A C compiler such as GCC, if you want to compile or work with the C
    source modules

### Installation

1.  Clone the repository:

    ``` bash
    git clone https://github.com/aamit115/CIPHERCLOUD_UG_3_IDS-III-2026-T038_CIPHORYX.git
    cd ciphercloud
    ```

2.  Create and activate a virtual environment (recommended):

    **Windows**

    ``` bash
    python -m venv .venv
    .venv\Scripts\activate
    ```

    **Linux / macOS**

    ``` bash
    python3 -m venv .venv
    source .venv/bin/activate
    ```

3.  Install the dependencies:

    ``` bash
    pip install -r requirement.txt
    ```

4.  Start the application:

    ``` bash
    python run_server.py
    ```

5.  Open the application in your browser:

    ``` text
    http://127.0.0.1:5050
    ```

The launcher starts the Python socket server and Flask web gateway. The
socket server uses port `5050`, and the web interface uses port `5050`.
Make sure these ports are available.

## Project Structure

``` text
ciphercloud/
├── c_backend/
│   ├── dsa_module.c
│   ├── dsa_module.h
│   └── file_ops.c
├── client/
│   ├── gui_client.py
│   └── network_client.py
├── database/
│   └── db_module.py
├── frontend/
│   └── web_mobile_gateway.py
├── server/
│   └── server.py
├── storage/
├── requirement.txt
└── run_server.py
```

## Demo Accounts

The project launcher lists these demo accounts:

  Role    Username   Password
  ------- ---------- ----------
  Admin   `admin`    `admin`
  User    `user1`    `user1`
  User    `user2`    `user2`
  User    `user3`    `user3`

These are demonstration credentials. Change or remove them before
deploying the application or exposing it to a network.

## Current Status

The project's main application features and deliverables have been
completed. Future updates may improve the interface, add features, and
extend testing.

## Team

**Team CIPHORYX**\
Graphic Era (Deemed to be University), Dehradun

-   Amit Singh
-   Harsh Rawat
-   Sarthak Singh
-   Krishna Uniyal


