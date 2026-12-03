// Collaudo e rilascio di Memdoria lanciato da Jenkins (job memdoria-rilascio-officina): tutto gira su officina-build, sulle
// macchine di GitHub (Windows, Mac, server), come sempre. Jenkins lancia «Collaudo e rilascio» per il commit, lo segue e dice
// com'è andata. Non pubblica mai: si pubblica dal Mac con scripts/scarica-e-pubblica.sh <numero della corsa di GitHub>.
// Credenziali: github-ai-brain (chiave di sola lettura di memdoria, per sapere il commit) e memdoria-github-officina (token
// di GitHub con Actions in lettura e scrittura su officina-build, lo mette Giorgia).
pipeline {
    agent { label 'built-in' }
    parameters {
        string(name: 'RIFERIMENTO', defaultValue: 'main', description: 'Ramo, etichetta o commit completo di memdoria (la versione nuova)')
        booleanParam(name: 'SOLO_COLLAUDO', defaultValue: true, description: 'Solo prove e collaudi: non costruisce i pacchetti da pubblicare')
        string(name: 'VERSIONI', defaultValue: '', description: 'Versioni di prima da collaudare, separate da virgole. Vuoto: quelle di versioni-in-uso.json')
    }
    options {
        timeout(time: 9, unit: 'HOURS')
        disableConcurrentBuilds()
        buildDiscarder(logRotator(numToKeepStr: '30'))
    }
    stages {
        stage('Commit') {
            steps {
                withCredentials([sshUserPrivateKey(credentialsId: 'github-ai-brain', keyFileVariable: 'K')]) {
                    script { env.COMMIT = sh(returnStdout: true, script: 'bash jenkins/commit.sh "$RIFERIMENTO"').trim() }
                }
                script { currentBuild.description = "${params.SOLO_COLLAUDO ? 'Collaudo' : 'Collaudo e rilascio'} · ${env.COMMIT.take(8)}" }
            }
        }
        stage('Collaudo e rilascio su officina-build') {
            steps {
                withCredentials([string(credentialsId: 'memdoria-github-officina', variable: 'GH_TOKEN')]) {
                    sh 'python3 scripts/lancia-e-aspetta.py "$COMMIT" "$SOLO_COLLAUDO" "$VERSIONI"'
                }
            }
            post { always { archiveArtifacts artifacts: 'corsa-officina.txt', allowEmptyArchive: true } }
        }
    }
}
