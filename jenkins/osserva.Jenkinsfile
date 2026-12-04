// Guarda main di memdoria (job memdoria-osserva-main): parte col webhook di GitHub a ogni push su memdoria (e una volta l'ora
// se un webhook si perde); se è cambiata
// la versione (file VERSION), lancia memdoria-rilascio-officina per quel commit con SOLO_COLLAUDO spento: collaudo e
// pacchetti firmati su officina-build. Un push senza versione nuova non lancia niente. La prima corsa si segna la versione
// che c'è e basta. L'ultima versione lanciata sta in ultima-versione.txt, nella cartella di lavoro del job.
pipeline {
    agent { label 'built-in' }
    triggers {
        githubPush()
        pollSCM('H * * * *')
    }
    options {
        disableConcurrentBuilds()
        buildDiscarder(logRotator(numToKeepStr: '20'))
    }
    stages {
        stage('Versione su main') {
            steps {
                checkout([$class: 'GitSCM', branches: [[name: '*/main']],
                          userRemoteConfigs: [[url: 'git@github.com:giorgialari/memdoria.git', credentialsId: 'github-ai-brain']],
                          extensions: [[$class: 'RelativeTargetDirectory', relativeTargetDir: 'memdoria'],
                                       [$class: 'CloneOption', depth: 1, shallow: true, noTags: true],
                                       [$class: 'SparseCheckoutPaths', sparseCheckoutPaths: [[path: 'VERSION']]]]])
                script {
                    def versione = readFile('memdoria/VERSION').trim()
                    def commit = sh(returnStdout: true, script: 'git -C memdoria rev-parse HEAD').trim()
                    def prima = fileExists('ultima-versione.txt') ? readFile('ultima-versione.txt').trim() : ''
                    currentBuild.description = "${versione} · ${commit.take(8)}"
                    if (prima == '') {
                        writeFile file: 'ultima-versione.txt', text: versione
                        echo "Prima corsa: mi segno la versione ${versione}, non lancio niente"
                    } else if (prima == versione) {
                        echo "Versione ${versione} già lanciata: niente da fare"
                    } else {
                        echo "Versione nuova ${versione} (prima ${prima}): lancio memdoria-rilascio-officina per ${commit}"
                        build job: 'memdoria-rilascio-officina', wait: false,
                              parameters: [string(name: 'RIFERIMENTO', value: commit), booleanParam(name: 'SOLO_COLLAUDO', value: false),
                                           string(name: 'VERSIONI', value: '')]
                        writeFile file: 'ultima-versione.txt', text: versione
                        currentBuild.description = "${versione} · ${commit.take(8)} · rilascio lanciato"
                    }
                }
            }
        }
    }
}
