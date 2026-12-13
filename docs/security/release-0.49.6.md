---
tipo: revisao-seguranca
contrato: 1
pedido: release-0.49.6
branch: melhoria/v049-release-0496b
commit: 4c2d09e76024e04de58cdf29183c6113e250407b
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-11
---
# Review de segurança: release-0.49.6 (E2.10, topo novo)

Escopo: a leva da 0.49.6 contra a main, `origin/main` (`ae6b35a5`) .. `4c2d09e7` (PR 1409). Base: o parecer anterior da leva (E2.4, commit `b0f4d678`, aprovado, no git). O delta sobre ele é `da7ae52b..4c2d09e7`: os merges dos PRs 1404 (`e6738ce2`) e 1405 (`b985ef1c`) e a marca `4c2d09e7`, que só junta os dois fragmentos `changelog.d/v051-*` ao `CHANGELOG.md`.

- ci: 4c2d09e76024e04de58cdf29183c6113e250407b verde

Gatilhos: bin/forge_erros.py (conferência da retro de erros), bin/forge-check (arquivar-historico: escrita no registro do pedido e linhas protegidas pelo hook conformidade)

## Delta lido
- Código do delta: `bin/forge_erros.py`, `bin/forge-check` (só `linha_protegida_do_hook` e `cmd_arquivar_historico`, com o subcomando), `bin/forge-testes` (mapa de testes). Nada em `.github/`, `.githooks/`, `hooks/` nem `hooks/hooks.json`; o diff da leva contra a main em `.claude-plugin/` é só a versão 0.49.5 para 0.49.6.
- PR 1404: o parecer `docs/security/v051-erros-le-arquivados.md` (aprovado no `a9fd9420`) vale para o código da leva: `git diff` do `bin/forge_erros.py` entre o head aprovado e `4c2d09e7` não mostra outra mudança. O `TETO` segue 1000000 (`bin/forge_erros.py:20`), como decidido pelo dono em 2026-12-11 12:30, e o arquivado passa pela mesma `ler()`. Ler arquivados só soma exigências à retro, e nenhum erro sai dela.
- PR 1405: o parecer `docs/security/v051-arquivar-historico.md` (aprovado no `ade50ef8`) cobre `cmd_arquivar_historico` (`bin/forge-check:9521`). Na leva, o código confere com esse parecer: as linhas do `LINHA_PROTEGIDA` do hook ficam no pedido, e sem o hook nada se move (falha fechada, `bin/forge-check:9509`). Também ficam as que citam etapa listada. O id passa por `pedido_para_anotar`, sem caminho e sem link. O destino é aberto com O_NOFOLLOW, e a pasta tem de ser real (`abrir_o_arquivo`). O fsync do arquivo vem antes de o pedido perder linhas. Acima do teto, nada se move.
- Interação 1404 × 1405: o arquivo que o 1405 grava (`<id>-historico-<n>.md`, com `## Histórico`) é o que o 1404 lê com a chave do pedido de origem (`DO_ARQUIVO`, `bin/forge_erros.py:34`), e o teto de escrita é o teto de leitura (`modulo_do_bin("forge_erros").TETO`). Rodei `python3 -m unittest tests.test_arquivar_historico tests.test_forge_erros` no `4c2d09e7`: 75 testes OK.
- Segredos e chamadas perigosas nas linhas adicionadas do delta (formatos de token e de chave privada, `shell=True`, `os.system`, `eval`, `exec`, `pickle`, rede): 0 ocorrências.
- CI do `4c2d09e7` (run 48846414853): suíte 1 a 10, bateria, catraca, instalação e teto de pulados terminaram em `success`. Os `skipped` são só os jobs de push na develop e a cobertura informativa. Nenhum job vermelho.

## Achados
- A1 (recomendado) tests/config.json:786 · não explorável: o A1 da rodada E2.4 segue aberto e já está nas ideias. O invariante de skills/qa-testing/comandos.md não cobre "nunca pelo texto" (frase na linha 25). Só uma edição no repositório chega a ele, sem segredo, permissão nem branch.
- A2 (recomendado) bin/forge_erros.py:68 · não explorável: o A1 do PR 1404 chega à leva como estava. Se `docs/pedidos/arquivo` for um link, o glob o segue, mas a leitura só soma chaves à retro, como já acontecia em `docs/pedidos`. Correção opcional: recusar a pasta que é link.

## Detalhe dos achados
**A1.** Estado: aberto, sem mudança no delta; nenhum dos PRs 1404, 1405 e 1409 toca `tests/config.json`. Severidade baixa. Correção mínima: acrescentar `"nunca pelo texto"` à lista de `skills/qa-testing/comandos.md` em `tests/config.json:786`. Esforço P. Dono: `qa-engineer`. Esta rodada marca o achado como não explorável, como fez o parecer do item (`docs/security/v049-agente-preso-texto.md`): para chegar a ele é preciso já ter escrita no repositório.

**A2.** Evidência e sonda: as do parecer `docs/security/v051-erros-le-arquivados.md`. Severidade informativa. Correção mínima: `Path.is_symlink()` em `docs/pedidos` e `docs/pedidos/arquivo`, com o motivo `ilegível`. Esforço P. Dono: `developer`. Do lado da escrita, `abrir_o_arquivo` já recusa a pasta que é link, então o 1405 não cria esse caminho.

## Riscos aceitos e ferramentas
Sem risco aceito e sem aceite em `docs/security/aceites/`. Ferramentas usadas: git, gh (leitura), busca de padrões nas linhas adicionadas e os 2 módulos de teste do delta. `gitleaks`, `osv-scanner`, `semgrep`, `zizmor`, `actionlint` e `trivy` não estão no PATH; é uma lacuna registrada, e a varredura de cada item ficou no portão dele e no CI. O delta não traz dependência nova nem toca workflow.

## Parecer
Aprovado. A leva da 0.49.6 no topo novo (20 itens, a marca anterior, os PRs 1404 e 1405 e a marca 1409) chega à main com parecer de segurança aprovado em cada item e sem bloqueante aberto. O teto de 1 MB não sobe, e as linhas protegidas pelo hook não saem do pedido. O CI do head está todo verde.
