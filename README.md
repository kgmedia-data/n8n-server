# 🤖 N8N Server

This repository manages the deployment and custom environment for the n8n instance responsible for complex data processing workflows.

## 🚀 Overview

This setup uses Docker Compose to containerize the custom n8n application, ensuring a stable environment that includes necessary Python dependencies needed for the internal data workflows.

---

## 🏗️ Project Architecture & Technologies

| Component | Technology | Purpose |
| :--- | :--- | :--- |
| **Workflow Engine** | n8n (Custom Docker Image) | Main workflow automation and execution platform. |
| **Custom Code** | Python 3.12 & its Dependencies | Scripts for data automation. |
| **Containerization** | Docker Compose | Defines and manages the n8n service, volumes, and environment. |
| **Environment** | Alpine Linux Base | Base OS for the custom n8n image. |
| **Configuration** | `.env` file | Stores sensitive variables (GCP credentials, proxy, passwords). |
| **CI/CD** | GitHub Actions | Handles secure deployment to the EC2 server. |

---

## 🛠️ Local Setup and Development

To run this n8n instance locally for development or testing:

### 1. Create Local Environment File

Create a local `.env` file containing all necessary environment variables. This file is **ignored** by Git.

```bash
touch .env
```
### 2. Build the Custom Image
This step executes the Dockerfile to create the n8n image with all Python dependencies.

```bash
docker-compose build
```
### 3. Start the Container
Start the service in detached mode (-d). This maps port 5678 and mounts the necessary volumes.

```bash
docker-compose up -d
```