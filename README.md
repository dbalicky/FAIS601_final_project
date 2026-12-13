# Setup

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