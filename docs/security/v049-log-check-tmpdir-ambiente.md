---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-log-check-tmpdir-ambiente
commit: 175c16a7136fa583b1b728a2a1ce05329b5835ba
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-14
---
# Review de segurança: v049 (LOG-CHECK-TMPDIR-AMBIENTE, PR 1464)

Etapa E1.2042, brief v049-security-engineer-441, head 175c16a7, base c61cbc5a. Primeira rodada, com a lista completa.

- ci: 175c16a7136fa583b1b728a2a1ce05329b5835ba verde

## Gatilhos
Gatilhos: nenhum

O diff toca só `tests/test_fechar_log_check.py` (7 linhas) e o fragmento `changelog.d/v049-log-check-tmpdir-ambiente.md`. O teste não está em `PROTEGIDOS` de `tests/catraca.py`, nem em `tests/config.json`, nem em `hooks/conformidade.json`. Não há código de produção, `.github/`, dependência nem segredo no diff.

## Achados

## Sondas

## Detalhe dos achados
Não há achado de segurança. O que li:

- O `mktemp` falso (`tests/test_fechar_log_check.py:67-69`) fica em `self.tmp/bin`, uma pasta criada por `setUp` com `mkdtemp`, que é exclusiva do teste e apagada no `tearDown`. Ele só entra no PATH do subprocesso do teste (`tests/test_fechar.py:228`). Nada dele chega ao `bin/forge-fechar` nem ao ambiente de quem roda a suíte.
- O falso põe o TMPDIR só no próprio processo e faz `exec` do `mktemp` real. O `bin/forge-fechar` continua rodando sem a variável, e a dica sai sem o prefixo de cache (`bin/forge-fechar:665`). A propriedade de segurança do teste, que é não emitir um `XDG_CACHE_HOME` num /tmp previsível quando falta TMPDIR, continua provada. O falso só tira a dependência do /tmp do ambiente no `mktemp` do passo 1 (`bin/forge-fechar:2506`).
- A asserção nova `returncode == 1` (`tests/test_fechar_log_check.py:71`) fortalece o teste: uma falha do ambiente já não passa como a parada do check vermelho.
- Os testes vizinhos de injeção, que tratam o nome do check com `$(id)`, o link sem número válido e o TMPDIR com aspa, não mudaram.
- O A1 do review (`self.tmp` e o `which` sem aspas no falso) não é explorável: os dois valores vêm da máquina de quem roda o teste e não de entrada externa. Fica como robustez, com o review, e não vira achado de segurança aqui.

Verificação: rodei `python3 -m unittest tests.test_fechar_log_check` no head 175c16a7, dentro do sandbox, com 12 testes OK. A suíte inteira está no CI verde do mesmo sha.

## Riscos aceitos e ferramentas
Não há risco aceito. As ferramentas de varredura de segredos, SAST e workflows não estão no PATH desta estação (lacuna registrada). A leitura foi manual, sobre um diff só de teste.
