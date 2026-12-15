# Find-A-Time — Phase 2

This is the distributed implementation of the Find-A-Time application.
The frontend is hosted on S3, the Flask API runs on EC2 instances
behind an Application Load Balancer, and data is stored in Amazon DynamoDB.

## Description

The Find-A-Time application allows users to create events and respond
with the times they are available.

| Doc | Contents |
| --- | --- |
| [Development setup](docs/development.md) | Explains how to set up and run the application locally. |
| [Deploy](docs/deploy.md) | Explains how to deploy and tear down the application on AWS. |

## Features

- Users can create an event and set specific times that other users can choose from.
- Other users can choose the times they are available and input their name.
- The application displays the number of responses for each time and the names of the users who selected that time.

## Quick Start

- Clone the repository, create a virtual environment, and install the dependencies.
- Create the .env file using config/example.env.
- Download and start DynamoDB Local.
- Create the FindATime table.
- Launch the Flask API.
- Serve the static frontend separately.

For a complete step-by-step walkthrough, see [Development setup](docs/development.md).

For AWS deployment, see [Deploy](docs/deploy.md).

## Contributors

- Clannys Alvarez
- Finn Dempsey
- Joshua Jones
