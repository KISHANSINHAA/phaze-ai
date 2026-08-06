pipeline {
    agent any

    environment {
        APP_NAME = 'geo-auditor'
        DOCKER_IMAGE = "geo-auditor:${BUILD_NUMBER}"
        GROQ_API_KEY = credentials('GROQ_API_KEY')
    }

    stages {
        stage('Checkout') {
            steps {
                echo 'Checking out source code from repository...'
                checkout scm
            }
        }

        stage('Environment & Lint Verification') {
            steps {
                echo 'Verifying Python syntax and compiling backend/frontend modules...'
                bat '''
                    python -m py_compile backend/main.py backend/auditor.py backend/scraper.py backend/llm_client.py backend/pdf_generator.py frontend/app.py
                '''
            }
        }

        stage('Build Docker Image') {
            steps {
                echo 'Building Docker container image...'
                bat "docker build -t ${DOCKER_IMAGE} ."
                bat "docker tag ${DOCKER_IMAGE} geo-auditor:latest"
            }
        }

        stage('Docker Compose Deploy') {
            steps {
                echo 'Launching multi-container application via Docker Compose...'
                bat 'docker-compose up -d --build'
            }
        }

        stage('Health & Integration Test') {
            steps {
                echo 'Running Health Check against FastAPI backend...'
                bat '''
                    python -c "import urllib.request; resp=urllib.request.urlopen('http://localhost:8000/health'); assert resp.status==200, 'Backend Health Check Failed'"
                '''
            }
        }
    }

    post {
        always {
            echo 'Pipeline execution complete.'
        }
        success {
            echo 'GEO Auditor CI/CD Pipeline executed successfully!'
        }
        failure {
            echo 'GEO Auditor Pipeline failed. Check build logs for details.'
        }
    }
}
