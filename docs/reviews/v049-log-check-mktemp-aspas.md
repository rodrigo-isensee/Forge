---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-log-check-mktemp-aspas
commit: 9eb34320301c1cb2594171dcccf7893fa88378b8
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-14
---
# Review: v049 (LOG-CHECK-MKTEMP-ASPAS, PR 1469)

Etapa E1.2069, brief v049-tech-lead-1096, head 9eb34320, base baadf75e. Primeira rodada, lista completa. A etapa do autor é E1.2067, que é o cartão G1 da triagem E1.2059 e o A1 do parecer de `melhoria/v049-log-check-tmpdir-ambiente`.

- ci: 9eb34320301c1cb2594171dcccf7893fa88378b8 verde

## Achados
- A1 (recomendado) tests/test_fechar_log_check.py:73 · o mutante que tira o shlex.quote só de `real` sobrevive (rodei: OK), porque o which aponta um caminho sem espaço. Só um mktemp numa pasta com espaço à frente no PATH o mataria. Hoje ele é equivalente; vira cartão se valer a pena.
- A2 (recomendado) tests/test_fechar_log_check.py:103 · o chmod falso interpola `registro` sem aspas no bash, que é o mesmo defeito do E1.2067. O PR já o deixa fora do cartão (1 comportamento). Vira cartão próprio, com shlex.quote.
- A3 (recomendado) tests/test_fechar_log_check.py:160 · o check-lento falso interpola `self.tmp / "check"` sem aspas no exec, que é o mesmo defeito do A2. Vai para o mesmo cartão.

## Parecer
Aprovado. O diff toca só o teste `test_tmpdir_com_espaco_e_aspa_fica_entre_aspas_simples_e_sem_tmpdir_nao_leva_o_prefixo`, que ganha o `import shlex`, e o fragmento em `changelog.d/`. O `mktemp` falso passa a montar `TMPDIR=` e o `exec` com `shlex.quote`. O `shutil.which` passa por `assertIsNotNone` antes de ir à f-string, e o TMPDIR do falso agora é a `pasta` do teste (espaço e aspa), não mais `self.tmp`. O PR faz o que o cartão E1.2067 pede, nem mais nem menos, e `bin/forge-fechar` não muda: 0 linhas de código no H1.

- Teste: no head, dentro do sandbox, rodei só o teste mudado: OK.
- Mutante à mão, no lugar da spec: rodei os dois na cópia de revisão e restaurei a árvore depois. Sem o `shlex.quote` da `pasta` (linha 73), o teste falha com `[] != ['para ler: gh run view 12 --log-failed']`, então o mutante morre. Ao trocar a pasta do falso de `self.tmp` para `pasta`, o autor fez o teste ficar vermelho sem as aspas em qualquer TMPDIR do ambiente. Sem o `shlex.quote` de `real`, o teste passa (A1).
- Julgamento sobre a falta da spec: basta. O `bin/forge-mutante` recusa arquivo de teste por desenho (M1), e a declaração em `tests/mutantes/` vale para as linhas de guarda do código de controle. Este diff não muda nenhuma: o `--cobertura --base baadf75` do autor saiu sem pendência, e o `assertIsNotNone` é asserção de teste, não guarda. O mutante que importa está descrito no PR, e eu o reproduzi.
- Falso de comando (item 12 do checklist): o falso continua com o nome exato `mktemp` e repassa `"$@"` ao real. Assim, o teste não fica mais frouxo que o script.
- Regras de leitura do `praticas.md` que alcançam o diff (nomes, duplicação, regras com ID): nada a apontar fora de A1 a A3. Há um commit só, em Conventional Commits, e o fragmento do changelog está presente. Nada de projeto de origem entra (R-NEUTRO) e nada tem custo (R-CUSTO). O PR segue em rascunho até os 3 pareceres (R-REVIEW).
- Suíte: o CI do head 9eb34320 está verde (run 49232431581); só falta `bateria (espera parecer)`, que espera os pareceres. Não rerrodei a suíte.
