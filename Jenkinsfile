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

        stage('Deploy Application') {
            steps {
                echo 'Selenium tests passed. Deploying Campus Event Management System.'
                sh '''
                    docker compose -p campus-event-a3-deploy \
                    -f docker-compose.deploy.yml \
                    up -d --build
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
            echo 'All Selenium tests passed and application deployed successfully!'

            script {
                def recipient = env.PUSHER_EMAIL?.trim()

                if (recipient && recipient ==~ /^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$/) {
                    try {
                        emailext(
                            to: recipient,
                            subject: "SUCCESS: ${env.JOB_NAME} - Build #${env.BUILD_NUMBER}",
                            mimeType: 'text/html',
                            body: """
                                <h2>Build Successful!</h2>
                                <p>Hello ${env.PUSHER_NAME ?: 'Contributor'},</p>
                                <p>Your GitHub push passed all Selenium tests.</p>
                                <p>The Campus Event Management System has been deployed.</p>
                                <p><b>Application URL:</b> http://13.63.62.12:8084</p>
                                <p><b>Build:</b> ${env.BUILD_NUMBER}</p>
                                <p><a href="${env.BUILD_URL}">View Jenkins Build</a></p>
                            """
                        )
                        echo "Success notification sent to ${recipient}"
                    } catch (Exception e) {
                        echo "Email notification failed: ${e.getMessage()}"
                    }
                } else {
                    echo 'Pusher email is unavailable or invalid. Email notification skipped.'
                }
            }
        }

        failure {
            echo 'Pipeline failed. Check the Jenkins console output and test report.'

            script {
                def recipient = env.PUSHER_EMAIL?.trim()

                if (recipient && recipient ==~ /^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$/) {
                    try {
                        emailext(
                            to: recipient,
                            subject: "FAILURE: ${env.JOB_NAME} - Build #${env.BUILD_NUMBER}",
                            mimeType: 'text/plain',
                            body: """
Hello ${env.PUSHER_NAME ?: 'Contributor'},

Your GitHub push triggered the Jenkins pipeline.

Build Status: FAILURE
Job: ${env.JOB_NAME}
Build Number: ${env.BUILD_NUMBER}
Branch: ${env.BRANCH_REF}

Please check the Jenkins console output and test report.

View the Jenkins build:
${env.BUILD_URL}

Regards,
Jenkins CI/CD Pipeline
                            """
                        )
                        echo "Failure notification sent to ${recipient}"
                    } catch (Exception e) {
                        echo "Email notification failed: ${e.getMessage()}"
                    }
                } else {
                    echo 'Pusher email is unavailable or invalid. Email notification skipped.'
                }
            }
        }
    }
}
