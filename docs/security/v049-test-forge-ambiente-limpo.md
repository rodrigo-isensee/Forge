---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-test-forge-ambiente-limpo
commit: 3cf49d6242c5bedb1aaacb1bd41e1dde00257170
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-23
---
# Review de segurança: v049-test-forge-ambiente-limpo (PR 1695, E1.3534)

Escopo: `git diff d019399acbbfcab740b38b198d5b1241c8bda379...3cf49d6242c5bedb1aaacb1bd41e1dde00257170`: `tests/test_forge.py` e o fragmento em `changelog.d/`. Nenhuma linha de produção.

**Afrouxamento real: não.**

## Gatilhos
Gatilhos: nenhum (nada em `hooks/`, `.github/`, `.githooks/`, `docs/regras/`, `tests/config.json` nem em `PROTEGIDOS`, `tests/catraca.py:48`); parecer pedido pelo brief.

## Achados
- A1 (recomendado) tests/test_forge.py:9376 · não explorável: a leitura só acusa a cópia escrita como `os.environ` ou `com_gh_falso()`; `os.environ.copy()`, `os.environ | {...}`, `sem_manutencao()` e `env=com_gh_falso()` direto passam. Nenhuma forma dessas existe hoje no arquivo. Correção: acusá-las também.
- A2 (recomendado) tests/test_forge.py:2518 · não explorável: anterior ao PR: os 2 `git ls-files` isentos (2518 e 2595) herdam `GIT_DIR`; com o de outro repositório a lista vem vazia e as duas guardas passam sem conferir nada. Correção: `env=ambiente_limpo()` nas duas chamadas.

## Sondas

## Detalhe dos achados
**Algum teste de guarda ficou mais fraco? Não.**
- As linhas trocadas em testes existentes só mudam o `env=`; a única asserção reescrita (`test_migracao_repetida_nao_muda_nada`) mantém a comparação do código de saída. Nenhum teste saiu, nenhum `skip` entrou.
- `ambiente_limpo` (`tests/test_forge.py:739`, sem mudança) tira `GIT_*`, `FORGE_*` e `CLAUDE_PROJECT_DIR`: a ferramenta testada deixa de receber variável que muda o seu comportamento, o que torna a guarda mais previsível. O que cada chamada define (`HOME`, `PATH`, `TMPDIR`, `SAIDA`, `RC`) segue aplicado por cima.

**A isca com `GIT_DIR` não recebe nada? Certo, nos testes exercitados.**
- `FerramentaSemGitHerdado` rodada aqui: 3 testes OK. Ela confere o ambiente de cada `subprocess.run` e compara a isca byte a byte; cobre os testes das chamadas que não tinham `env=`.
- Sonda própria, por fora da espia: 11 classes tocadas, com `GIT_DIR` de um repositório isca exportado no processo inteiro: 98 testes OK, e o sha256 dos 25 arquivos da isca ficou igual. Inclui classes que copiavam o `os.environ`, que o teste da isca do PR não roda. As demais classes tocadas (entre elas `PrepararEstacao`, `ForgeCheck` e `Transcricoes`) não entraram nesta sonda.

**A1** · severidade informativa · esforço P · dono: autor do PR. Prova: `herdeiras` chamada com cada forma devolve lista vazia. Sem caminho de ataque: é a rede contra regressão de teste futuro, e quem a contornaria é o próprio autor do teste, sujeito a review.

**A2** · severidade informativa · esforço P · dono: autor do PR. Prova: `git ls-files` na raiz devolve 10812 arquivos; com o `GIT_DIR` da isca, 0; `SandboxDoBash` passou nessa condição. No hook deste repositório o `GIT_DIR` é o dele mesmo, e o CI não o exporta: a guarda vale onde decide o merge. O PR declara a isenção em "Limites".

**Segredos:** nenhum no diff, por leitura.

**CI do head:** execuções 51439027604 e 51439027713 com sucesso no `3cf49d6242c5bedb1aaacb1bd41e1dde00257170`, com as 10 partes da suíte e a instalação; só a `bateria` espera os pareceres.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Usados: leitura do diff, a classe de teste nova e as sondas acima. A suíte inteira e a mutação ficaram com o CI; nenhuma varredura automática de segredos foi rodada aqui.
