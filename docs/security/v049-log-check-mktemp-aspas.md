---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-log-check-mktemp-aspas
commit: 9eb34320301c1cb2594171dcccf7893fa88378b8
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-14
---
# Review de segurança: v049 (LOG-CHECK-MKTEMP-ASPAS, PR 1469)

Etapa E1.2071, brief v049-security-engineer-448, head 9eb34320, base baadf75e. Primeira rodada, com a lista completa. O head remoto 937ce062 só soma os pareceres de review e QA; `tests/` e `bin/` são iguais aos do 9eb34320.

- ci: 9eb34320301c1cb2594171dcccf7893fa88378b8 verde

## Gatilhos
Gatilhos: nenhum

O diff toca só `tests/test_fechar_log_check.py` (`import shlex` e 5 linhas no teste do TMPDIR com espaço e aspa) e o fragmento `changelog.d/v049-log-check-mktemp-aspas.md`. O teste não está em `tests/catraca.py`, em `tests/config.json` nem em `hooks/conformidade.json`. Não há código de produção, `.github/`, dependência nem segredo no diff.

## Achados

## Sondas

## Detalhe dos achados
Não há achado de segurança. O que li:

- O `mktemp` falso (`tests/test_fechar_log_check.py:70-74`) passa a montar `TMPDIR=` e o `exec` com `shlex.quote`, que é a forma correta de levar um caminho a um script do shell: o valor sai como um argumento só, sem expansão nem quebra em espaço ou aspa. O `assertIsNotNone(real)` impede que um `None` vire o texto `None` dentro do script.
- Os dois valores interpolados vêm da máquina de quem roda o teste: a `pasta` fica sob o `self.tmp` do `mkdtemp` (`tests/test_fechar.py:209`), e o `real` é o `which` do PATH local. Nenhum chega de entrada externa. O falso só entra no PATH do subprocesso do teste, e o `bin/forge-fechar` não muda.
- A propriedade de segurança que o teste prova continua igual: sem TMPDIR, a dica sai sem o prefixo de cache e não aponta um `XDG_CACHE_HOME` num /tmp previsível. Os testes vizinhos de injeção (nome do check com `$(id)`, link sem número válido, TMPDIR com aspa na dica) não mudaram.
- Mutante à mão, já que o forge-mutante recusa arquivo de teste: tirei o `shlex.quote` da `pasta` (linha 73) e o teste caiu (`FAILED (failures=1)`); restaurei a árvore e conferi que ficou limpa. O mutante só sobre o `real` sobrevive, por ser equivalente enquanto o `which` devolve um caminho sem espaço. Isso é o A1 do review e do QA, sobre robustez e sem caminho de ataque.
- Os A2 e A3 do review (o chmod falso na linha 103 e o check-lento falso na linha 160 interpolam caminho sem aspas) ficam fora deste diff. Também não são exploráveis, porque os caminhos vêm do `mkdtemp` do próprio teste. Seguem como cartão de robustez do review, não como achado de segurança.

Verificação: rodei o teste mudado no head, dentro do sandbox, e ele passou (1 teste OK). A suíte inteira está no CI verde do mesmo sha (run 49232431581).

## Riscos aceitos e ferramentas
Não há risco aceito. As ferramentas de varredura de segredos, SAST e workflows não estão no PATH desta estação, o que fica registrado como lacuna. A leitura foi manual, sobre um diff só de teste.
