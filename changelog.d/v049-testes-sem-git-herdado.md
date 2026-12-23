### Corrigido
- testes: `sem_manutencao` tira do ambiente as variáveis de repositório do git herdadas de quem roda a suíte (`GIT_DIR`, `GIT_WORK_TREE`, `GIT_INDEX_FILE` e as demais que o git lista, mais `GIT_NAMESPACE`), e o teste não grava mais no repositório real quando a suíte roda dentro de um hook; o valor que o próprio teste define continua (E1.3499)
