pipeline {
    agent any

    parameters {
        booleanParam(
            name: 'RUN_SMOKE',
            defaultValue: false,
            description: 'Run docker compose up and curl /api/health (uses ports 80, 9000, 5500)'
        )
    }

    environment {
        COMPOSE_DIR = 'infra/docker'
    }

    options {
        timestamps()
        disableConcurrentBuilds()
    }

    stages {
        stage('Checkout') {
            steps {
                checkout scm
            }
        }

        stage('Docker Compose Build') {
            steps {
                dir("${env.COMPOSE_DIR}") {
                    sh 'docker compose build'
                }
            }
        }

        stage('Smoke test') {
            when {
                expression { return params.RUN_SMOKE }
            }
            steps {
                dir("${env.COMPOSE_DIR}") {
                    sh '''
                        docker compose up -d --build
                        for i in $(seq 1 40); do
                          if curl -sf http://127.0.0.1:9000/api/health; then
                            echo "API health OK"
                            break
                          fi
                          sleep 2
                        done
                        docker compose down
                    '''
                }
            }
        }
    }

    post {
        success {
            echo 'Pipeline completed successfully.'
        }
        failure {
            echo 'Pipeline failed — check the console log.'
        }
    }
}
