pipeline {
    agent any

    options {
        timestamps()
        disableConcurrentBuilds()
    }
    triggers {
        GenericTrigger(
            genericVariables: [
                [key: 'PUSHER_NAME', value: '$.pusher.name'],
                [key: 'PUSHER_EMAIL', value: '$.pusher.email'],
                [key: 'BRANCH_REF', value: '$.ref'],
                [key: 'REPOSITORY_NAME', value: '$.repository.full_name']
            ],
            causeString: 'GitHub push by $PUSHER_NAME',
            tokenCredentialId: 'github-webhook-token',
            printContributedVariables: true,
            printPostContent: false,
            regexpFilterText: '$BRANCH_REF:$REPOSITORY_NAME',
            regexpFilterExpression: '^refs/heads/main:fw17896/campus-event-management-devops$'
        )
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

