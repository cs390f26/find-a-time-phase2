
# Find a Time — Development Setup

This document explains how to set up and run the Find a Time application in a local development environment.

## Prerequisites

Before starting, make sure the following are installed:

- Python 3
- pip
- Git
- Java

## Clone the Repository

Clone the project repository:

    git clone https://github.com/cs390f26/find-a-time-phase2.git

Move into the project directory:

    cd find-a-time-phase2

## Install the Project

Create a virtual environment: 

    python3 -m venv .venv

Run the virtual environment: 

    source .venv/bin/activate

Install the required dependencies:

    pip install -r requirements.txt

Install the project as an editable Python package:

    pip install -e .

The editable install allows changes made in the source code to be used without reinstalling the package after every edit.

## Run Tests

Run the automated tests with:

    pytest

## Application Setup

Set up the .env file 

    cp config/example.env .env

The .env file configures the application to use DynamoDB Local
during development. The deployed application instead uses Amazon
DynamoDB and obtains AWS credentials through its EC2 instance profile.

Do not commit the .env file or AWS credentials to the repository.
## DynamoDB Setup 

Make the folder for the database: 

    mkdir -p db

Install DynamoDB: 

    curl -o db/dynamodb_local_latest.zip https://s3.us-west-2.amazonaws.com/dynamodb-local/v2.x/dynamodb_local_latest.zip

Unzip the ZIP file

    unzip db/dynamodb_local_latest.zip -d db

Enter the folder: 

    cd db

Activate the database: 

    java --enable-native-access=ALL-UNNAMED -jar DynamoDBLocal.jar -sharedDb -inMemory

If you have a program running on port 8000, this will not work. 

## Create The Find A Time Table

Before doing the next steps, make sure to keep the terminal window with the database open. 
Open a second terminal window, and navigate into the find-a-time-phase2 repo.
Finally, reactivate the virtual environment with the same command as before. 

Create the table: 

    python scripts/create_table.py

Seed the data (This is optional, and just shows sample data):

    python scripts/seed_data.py

## Reset Local Data

With DynamoDB Local running, delete and recreate the table:

```bash
python scripts/delete_table.py
python scripts/create_table.py
```

Enter `y` when prompted to confirm deletion.

To reload the sample data:

```bash
python scripts/seed_data.py
```

The deletion script is restricted to DynamoDB Local.

## Activate The Application

Activate the application:

    python -m find_a_time.app

## Launch The Pages

The API listens on port 5000. In another terminal, serve the pages from the project root:

    python -m http.server 8080 --directory src/find_a_time/static

Open http://localhost:8080 in your browser.

The config.js file automatically directs requests to the local API
when the frontend is accessed through localhost or 127.0.0.1.

Keep DynamoDB Local, the Flask API, and the static file server
running in separate terminal windows.

When using the -inMemory option, local database contents are lost
when DynamoDB Local is stopped.
