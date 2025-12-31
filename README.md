This repository contains a Python project composed of two programs that must be
run in a **specific order** inside a **virtual environment**.
 Project Overview

This project consists of two Python applications that communicate over a network.

- run.py
  - Acts as the main server or core application
  - Must be executed first
  - Waits for incoming client connections

- program_1.py
  - Acts as a client
  - Connects to the main server
  - Sends and/or receives data
Clone the Repository
git clone https://github.com/sajadcheraghali/location_finder.git
cd location_finder
Create and Activate Virtual Environment (Windows)
python -m venv venv
venv\Scripts\activate
Install Dependencies
pip install -r requirements.txt
python run.py
python program_1.py
