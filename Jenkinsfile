pipeline {
    agent any

    options {
        timestamps()
        skipDefaultCheckout(true)
    }

    stages {
        stage('Checkout') {
            steps {
                bat 'if exist test-results.xml del /f /q test-results.xml'
                checkout scm
            }
        }

        stage('Setup Python') {
            steps {
                bat '"C:\\Program Files\\Python313\\python.exe" -m venv .venv'
                bat '.venv\\Scripts\\python.exe -m pip install --upgrade pip'
            }
        }

        stage('Install Dependencies') {
            steps {
                bat '.venv\\Scripts\\python.exe -m pip install -e ".[dev]"'
            }
        }

        stage('Bandit SAST') {
            steps {
                bat '.venv\\Scripts\\python.exe -m bandit -c pyproject.toml -r application'
            }
        }

        stage('Code Quality') {
            steps {
                bat '.venv\\Scripts\\python.exe -m ruff check .'
            }
        }

        stage('Run Tests') {
            steps {
                bat '.venv\\Scripts\\python.exe -m pytest --junitxml=test-results.xml'
            }
        }
    }

    post {
        always {
            junit allowEmptyResults: true, testResults: 'test-results.xml'
        }
    }
}
