pipeline {
    agent any

    options {
        timestamps()
        disableConcurrentBuilds()
    }

    stages {

	stage('Checkout Application') {
	    steps {
        	echo 'Downloading Campus Event Management Application'

	        dir('app') {
        	    deleteDir()

	            git branch: 'main',
        	        url: 'https://github.com/fw17896/campus-event-management-devops.git'
        	}
	    }
	}
        stage('Prepare Reports') {
            steps {
                sh 'mkdir -p reports'
            }
        }

        stage('Build and Run Selenium Tests') {
            steps {
                sh '''
                    docker compose -p campus-event-a3-ci \
                    -f docker-compose.ci.yml \
                    up --build --abort-on-container-exit \
                    --exit-code-from tests
                '''
            }
        }
    }

    post {
        always {
            junit(
                testResults: 'reports/junit.xml',
                allowEmptyResults: true
            )

            sh '''
                docker compose -p campus-event-a3-ci \
                -f docker-compose.ci.yml down || true
            '''
        }

        success {
            echo 'All Selenium tests passed successfully!'
        }

        failure {
            echo 'Selenium testing failed. Check the console output and test report.'
        }
    }
}

