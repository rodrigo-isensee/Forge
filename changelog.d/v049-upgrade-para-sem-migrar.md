### Corrigido
- Migração 0.50.5: com o .claude/settings.json ilegível ou fora do formato (chave repetida, tipo inesperado, JSON inválido, algo que não é arquivo comum), sai com erro e o que fazer, e o `forge-upgrade` para sem gravar a versão; corrigido o arquivo, rodar de novo aplica as entradas. Quem já atualizou pela 0.50.5 confere o denyWrite à mão (E1.3465)
