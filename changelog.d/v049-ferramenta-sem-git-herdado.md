### Corrigido
- testes: nenhum teste recebe mais o repositório do git de quem roda a suíte (GIT_DIR, GIT_WORK_TREE, GIT_INDEX_FILE e afins): a carga do ambiente_git os tira do processo, também no modo dirigido (tests/__init__.py), e o módulo que ficar com eles reprova (TESTE-HERDA-GIT-DO-AMBIENTE, v049 E1.4171)
