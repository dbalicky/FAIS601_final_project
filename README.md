# Project Setup

## Directory Setup

### Create directory for assignment 14

```bash
mkdir final_project

cd final_project/
```

### Clone module 14 assignment from github

```bash
git clone git@github.com:dbalicky/FAIS601_m14.git
```

## Initialization

### Delete current .git config file

```bash
rm -rf .git
```

### Open in vscode

```bash
code .
```

### Change python version to 3.11.15

```bash
pyenv local 3.11.15

#Check version
python3 --version
```   

### Create and activate virtual environment

```bash
python -m venv venv

source venv/bin/activate
```

### Initialize git repo and remote set to github

```bash
git init

git remote add origin git@github.com:dbalicky/FAIS601_final_project.git
# Check with git remote -v
```

### Initial commit and push

```bash
git add .

git commit -m 'Initial commit'

git push -u origin main
```

## Setup Docker

### Create docker repo

Create docker repo: dbal7/fais601_final_project

Generate and add docker access tokens to github secrets.

### Set docker tags in test.yml

```yml
tags: |
dbal7/fais601_final_project:latest
dbal7/fais601_final_project:${{ github.sha }}
...
cache-from: type=registry,ref=dbal7/fais601_final_project:cache
```

### Build docker images

```bash
docker compose up --build -d

# Check images
docker compose ps
```

### Tag image and push to Docker Hub

```bash
docker tag final_project-web:latest dbal7/fais601_final_project:latest

docker push dbal7/fais601_final_project:latest
```

### Install dependencies

```bash
pip install --upgrade pip

pip install -r requirements.txt
```

### Perform pytest

Test integration, e2e, and unit tests all pass after building docker container and installing dependencies.

```bash
pytest
```

**Output:**

```txt
103 passed, 1 skipped in 17.34s
```

### Commit and push changes

```bash
git add .

git commit -m 'set up docker repository and performed pytest with dependencies installed; updated documentation'

git push -u origin main
```