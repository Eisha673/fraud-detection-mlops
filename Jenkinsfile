pipeline {
    agent any

    environment {
        IMAGE_NAME = "fraud-detection-api"
        IMAGE_TAG  = "v1"
        K8S_NS     = "fraud-detection"
    }

    stages {
        stage('Checkout Code') {
            steps {
                git branch: 'main', url: 'https://github.com/Eisha673/fraud-detection-mlops.git'
            }
        }

        stage('Run Automated Tests') {
            steps {
                sh '''
                python3 -m venv venv || true
                . venv/bin/activate
                pip install -q fastapi uvicorn scikit-learn pandas joblib pytest httpx prometheus-fastapi-instrumentator
                pytest -v
                '''
            }
        }

        stage('Build Docker Image') {
            steps {
                sh 'docker build -t ${IMAGE_NAME}:${IMAGE_TAG} .'
            }
        }

        stage('Load Image into Minikube') {
            steps {
                sh 'minikube image load ${IMAGE_NAME}:${IMAGE_TAG}'
            }
        }

        stage('Deploy to Kubernetes') {
            steps {
                sh '''
                kubectl apply -f k8s/deployment.yaml
                kubectl apply -f k8s/service.yaml
                kubectl rollout restart deployment/fraud-detection-deployment -n ${K8S_NS}
                kubectl rollout status deployment/fraud-detection-deployment -n ${K8S_NS}
                '''
            }
        }
    }

    post {
        success {
            echo 'Fraud Detection MLOps Pipeline succeeded!'
        }
        failure {
            echo 'Pipeline failed. Check logs for details.'
        }
    }
}
