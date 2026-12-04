// Collaudo e rilascio di Memdoria lanciato da Jenkins (job memdoria-rilascio-officina): tutto gira su officina-build, sulle
// macchine di GitHub (Windows, Mac, server), come sempre. Jenkins lancia «Collaudo e rilascio» per il commit, lo segue e dice
// com'è andata. Non pubblica mai: si pubblica dal Mac con scripts/scarica-e-pubblica.sh <numero della corsa di GitHub>.
// Parte da solo col webhook di GitHub a ogni push su memdoria: se su main è cambiata la versione (file VERSION) fa collaudo e
// rilascio di quel commit (SOLO_COLLAUDO spento), se no esce subito. L'ultima versione lanciata così sta in ultima-versione.txt,
// nella cartella di lavoro del job; se manca, la prima corsa se la segna e basta. A mano si lancia coi parametri, come sempre;
// RIFERIMENTO vuoto si segna solo la versione di main e non lancia niente.
// Credenziali: github-ai-brain (chiave di sola lettura di memdoria, per sapere il commit) e memdoria-github-officina (token
// di GitHub con Actions in lettura e scrittura su officina-build, lo mette Giorgia).
pipeline {
    agent { label 'built-in' }
    triggers { githubPush() }
    parameters {
        string(name: 'RIFERIMENTO', defaultValue: 'main', description: 'Ramo, etichetta o commit completo di memdoria (la versione nuova). Vuoto: si segna solo la versione di main, non lancia niente')
        booleanParam(name: 'SOLO_COLLAUDO', defaultValue: true, description: 'Solo prove e collaudi: non costruisce i pacchetti da pubblicare')
        string(name: 'VERSIONI', defaultValue: '', description: 'Versioni di prima da collaudare, separate da virgole. Vuoto: quelle di versioni-in-uso.json')
    }
    options {
        timeout(time: 9, unit: 'HOURS')
        disableConcurrentBuilds()
        buildDiscarder(logRotator(numToKeepStr: '30'))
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
                    def daPush = !currentBuild.getBuildCauses('com.cloudbees.jenkins.GitHubPushCause').isEmpty()
                    env.LANCIA = 'no'
                    if (!daPush && params.RIFERIMENTO?.trim()) {
                        env.LANCIA = 'si'
                        env.RIF = params.RIFERIMENTO.trim()
                        env.SOLO = params.SOLO_COLLAUDO ? 'true' : 'false'
                    } else if (prima == '' || !daPush) {
                        writeFile file: 'ultima-versione.txt', text: versione
                        currentBuild.description = "${versione} · ${commit.take(8)} · versione segnata"
                        echo "Mi segno la versione ${versione} di main, non lancio niente"
                    } else if (prima == versione) {
                        currentBuild.description = "${versione} · ${commit.take(8)} · versione già lanciata"
                        echo "Versione ${versione} già lanciata: niente da fare"
                    } else {
                        echo "Versione nuova ${versione} (prima ${prima}): collaudo e rilascio di ${commit}"
                        writeFile file: 'ultima-versione.txt', text: versione
                        env.LANCIA = 'si'
                        env.RIF = commit
                        env.SOLO = 'false'
                    }
                    if (env.LANCIA == 'no') { currentBuild.result = 'NOT_BUILT' }
                }
            }
        }
        stage('Commit') {
            when { environment name: 'LANCIA', value: 'si' }
            steps {
                withCredentials([sshUserPrivateKey(credentialsId: 'github-ai-brain', keyFileVariable: 'K')]) {
                    script { env.COMMIT = sh(returnStdout: true, script: 'bash jenkins/commit.sh "$RIF"').trim() }
                }
                script { currentBuild.description = "${env.SOLO == 'true' ? 'Collaudo' : 'Collaudo e rilascio'} · ${env.COMMIT.take(8)}" }
            }
        }
        stage('Collaudo e rilascio su officina-build') {
            when { environment name: 'LANCIA', value: 'si' }
            steps {
                withCredentials([string(credentialsId: 'memdoria-github-officina', variable: 'GH_TOKEN')]) {
                    sh 'python3 scripts/lancia-e-aspetta.py "$COMMIT" "$SOLO" "$VERSIONI"'
                }
            }
            post { always { archiveArtifacts artifacts: 'corsa-officina.txt', allowEmptyArchive: true } }
        }
    }
}
