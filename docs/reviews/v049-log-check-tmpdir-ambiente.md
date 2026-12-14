---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-log-check-tmpdir-ambiente
commit: 175c16a7136fa583b1b728a2a1ce05329b5835ba
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-14
---
# Review: v049 (LOG-CHECK-TMPDIR-AMBIENTE, PR 1464)

Etapa E1.2040, brief v049-tech-lead-1080, head 175c16a7, base c61cbc5a. Primeira rodada. A etapa do autor é E1.2037.

- ci: 175c16a7136fa583b1b728a2a1ce05329b5835ba verde

## Achados
- A1 (recomendado) tests/test_fechar_log_check.py:68 · o mktemp falso interpola self.tmp e shutil.which("mktemp") sem aspas no bash: pasta com espaço ou which None quebram o falso. Sugestão: shlex.quote nos dois e assertIsNotNone no which.

## Parecer
Aprovado. O diff só toca o teste `test_tmpdir_com_espaco_e_aspa_fica_entre_aspas_simples_e_sem_tmpdir_nao_leva_o_prefixo` e o fragmento em `changelog.d/`. Na segunda chamada, sem TMPDIR, um `mktemp` falso em `self.tmp/bin`, que já está à frente no PATH do ambiente do teste, põe o TMPDIR só no próprio processo e chama o `mktemp` real. O `bin/forge-fechar` continua rodando sem a variável, e por isso a dica sem o prefixo `XDG_CACHE_HOME` segue provada. A nova asserção `returncode == 1` (linha 71) mostra que a parada vem do check vermelho e não de falha do ambiente. O PR faz o que o cartão pede, nem mais nem menos, sem código de produção alterado (0 linhas no H1).

- Teste: rodei `python3 -m unittest tests.test_fechar_log_check` no head, dentro do sandbox: 12 testes OK.
- Prova da causa: na cópia de revisão, tirei as 3 linhas do falso e rodei só o teste no sandbox. Ele falha com a lista de dicas vazia contra `['para ler: gh run view 12 --log-failed']`, ou seja, o `mktemp` do passo 1 cai em /tmp. A árvore foi restaurada depois.
- Guardas: o diff não muda nenhuma linha de guarda (`if`, `||`, `die`, `exit`) e por isso não há mutante a declarar. O subprocesso é `bash` com o ambiente montado pelo `setUp`, e o teste não chama Python.
- Regras de leitura do `praticas.md` que alcançam o diff (nomes, duplicação, regras com ID): nada a apontar fora do A1. O falso mantém o nome exato `mktemp` do script (item 12 do checklist). Os commits estão limpos, em Conventional Commits, e o fragmento do changelog está presente.
