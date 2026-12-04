# officina-build

Workflow pubblici di prove, collaudi e rilascio di Memdoria (il codice sta nel repository privato giorgialari/memdoria).
Il collaudo e rilascio si lancia dal job Jenkins memdoria-rilascio-officina (ricetta `jenkins/rilascio.Jenkinsfile`).

## Commit
- I commit in questo repository escono a nome di Claude, non di Giorgia (Giorgia, 4/12/2026). Si fanno sempre così:
  `git -c user.name=Claude -c user.email=noreply@anthropic.com commit …`
