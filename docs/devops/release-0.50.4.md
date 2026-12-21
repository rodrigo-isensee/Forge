---
tipo: revisao-devops
contrato: 1
pedido: release-0.50.4
branch: melhoria/release-0.50.4-reval
commit: 30d71c7eea88aebf1a891e5593ae8b2d3e18b2d8
parecer: aprovado
revisor: forge:devops-engineer
data: 2026-12-21
---
# Review de devops: release-0.50.4

## Achados
- A1 (recomendado) .github/workflows/ci.yml:1 · `actionlint` e `zizmor` ausentes no PATH da estacao; sem workflow no diff nao muda o veredito, mas a estacao precisa de `scripts/preparar-estacao.sh` para o proximo parecer com workflow.

## Detalhes
Aprovado. A leva `origin/main..origin/develop` no commit da marca (195 arquivos) nao toca `.github/`, `Dockerfile*`, `compose*` nem IaC: nenhum workflow, permissao, SHA de acao, `concurrency`, segredo ou cache mudou. Revisei por devops o que toca entrega: `.githooks/pre-push` (uma linha: o plano de `afetados` tambem recusa `bin/forge_semaforo.py` como link, so endurece), `hooks/hooks.json` (liga `segundo_plano.py` no PreToolUse do `SubagentHandback`, timeout 10 s, `python3 -s -E`, falha aberta declarada e com motivo gravado), `skills/ci-cd/SKILL.md` (nova secao "Falha de CI" por anotacoes; simulacao de merge passa a apontar `skills/qa-testing/comandos.md`), `agents/devops-engineer.md` (texto enxuto, sem perda de regra) e `R-REVIEW` (o rotulo `afrouxa-regra` passa a ser lembrado). `tests/config.json` e `tests/catraca.py` sem mudanca. Sem `continue-on-error`, `[skip ci]`, check desligado ou teste pulado (`R-VERIFY`); sem custo novo (`R-CUSTO`); nenhum workflow escreve na `main` (`R-MAIN`).

CI do parecer original lido por `gh pr checks 1629` no head fe8e3508: bateria (pareceres, passos, python 3.14, verificacoes longas, suite verde falta parecer), suite 3.12 partes 1 a 10, teto de pulados, mutacao (lista e specs do diff), instalacao python 3.14, arvore ja provada na develop, catraca e catraca (conferencia): todos pass. Os `skipping` sao os jobs de push na develop. Pendente: so `bateria (espera parecer)`, que espera este parecer. Nao ha job com nome e2e na lista; a instalacao de ponta a ponta e o job `instalacao`, verde.

afrouxamento real: sim

| Regra | Item da versao | Natureza | Rotulo/decisao |
|---|---|---|---|
| R-CONFORMIDADE | hook conformidade, forma F-rc: `$?` so impresso por `echo`/`printf` depois da acao deixa de ser recusado (HOOK-CONFORMIDADE-FALSO-POSITIVO, v049 E1.3070) | afrouxa a recusa; `$?` em condicao, `exit`, `return`, argumento de acao, redirecionamento, `printf -v`, alias ou funcao segue recusado; a linha sem o `$?` e reconferida inteira | `afrouxa-regra` declarado na entrada do CHANGELOG |
| R-CONFORMIDADE | hook conformidade, E1.2975: crase ou cifrao so entre aspas simples (ou escapados), no nivel 0, nao conta mais como destino opaco | afrouxa; valor com expansao real, mesma palavra tambem fora de aspas e `bash -c`/`eval` seguem recusados | `afrouxa-regra` declarado, decisao do dono de 15/12 (opcao A) |
| R-TETO | novo hook `segundo_plano` (falha aberta, valvula de 3 recusas) | nao afrouxa regra existente; so recusa a entrega com shell vivo; toda duvida libera e grava no `erros.log` | sem rotulo necessario |
| forge-check pronto | testes verdes com so o rotulo do dono por vir sai rc 3 em vez de 1 | muda o codigo de saida de reprovado para espera; a saida 1 segue reprovando | sem rotulo necessario |

Os dois primeiros itens sao os afrouxamentos reais; o tech-lead confere que o rotulo `afrouxa-regra` do dono consta nos PRs de origem e na saida de `tests/catraca.py --modo rotulados` do PR de release. Parecer de seguranca desses hooks e do `security-engineer`.

Ferramentas: `shellcheck` presente (nenhum `.sh` novo no diff); `actionlint` e `zizmor` ausentes (A1).

## Revalidacao do delta 86eba826..771fbbc3 (PRs 1630, 1632 e 1634)
Aprovado, sem achado novo. `.github/`, `.githooks/`, `hooks/`, `scripts/`, `Dockerfile*`, `compose*`, IaC e `tests/config.json` nao mudaram no delta (nem desde fe8e3508): nenhum workflow, permissao, SHA de acao, `concurrency`, segredo ou cache. No dominio do parecer mudaram `bin/forge-copia`, `bin/forge_erros.py` e `tests/catraca.py`:
- `bin/forge-copia` (1632, manifesto por fd): `abrir_regular` e o `manifesto` lidos por fd, sem seguir link e sem pendurar em FIFO, tipo estranho recusado; so endurece, sem rede, sem custo, sem efeito em CI.
- `bin/forge_erros.py` (1634): teto do pedido de 2 MB ate 10/01/2027 (UTC), depois volta a 1 MB sozinho; sem variavel que adie. E afrouxamento de `R-CONFORMIDADE` com decisao do dono de 21/12 (E3.4), vencimento por data; nao toca pipeline.
- `tests/catraca.py`: nova regra da lista fechada dos pareceres, que so diminui (nem rotulo a cala): endurece.

Tabela de afrouxamentos acima mantida, acrescida da linha do teto ampliado (`R-CONFORMIDADE`, decisao do dono de 21/12); o tech-lead a confere na saida do modo `rotulados`. Testes afetados no PC: `test_forge_erros` e `test_forge_copia_deps`, 105 testes, OK; a suite inteira vale pelo CI. Ferramentas: `shellcheck` presente; `actionlint` e `zizmor` ausentes (A1 segue valendo, sem workflow no delta).

CI do delta anterior no sha 771fbbc3081d12a2f3e942e2c5f725a0d68c2e1a: verde.

CI lido pelo run `CI` do push na develop nesse sha (`gh run list --commit`: success); o PR de pareceres so acrescenta docs.

## Revalidacao do delta af6e3fd7..30d71c7e (E3.18: PR 1633)
Aprovado, sem achado novo. O delta e o merge da develop com o PR 1633 (`bin/forge-testes`, 2 linhas, e `scripts/jarvis-forge`) mais o fragmento dele anexado a secao 0.50.4 do `CHANGELOG.md`. O PR 1633 ja entrou na develop com os tres pareceres aprovados; o `forge-check parecer delta` confere: nenhum arquivo do dominio mudou em relacao a base, so o `CHANGELOG.md`, fora do dominio. `.github/`, `Dockerfile*`, `compose*`, IaC e `tests/config.json` intocados: nenhum workflow, permissao, SHA de acao, `concurrency`, segredo ou cache. Sem `continue-on-error`, `[skip ci]` ou teste pulado (`R-VERIFY`); sem custo novo (`R-CUSTO`). O `commit:` antes apontava um commit so de parecer (d2c9346); agora grava o codigo revisado. A tabela de afrouxamentos segue a mesma. `actionlint` e `zizmor` ausentes (A1 segue valendo, sem workflow no delta).

- ci: 30d71c7eea88aebf1a891e5593ae8b2d3e18b2d8 verde via 9f35b1d5ef9cddb49807c500fc84da3ee08f1cdd

CI lido por `gh run list --commit` no descendente 9f35b1d5 (run `CI` success, `Catraca` success; `gh pr checks 1636` sem pendente nem falha); o diff dele sobre 30d71c7e esta so em docs/reviews/, docs/qa/ e docs/security/.

## Custo e rollback
Sem minutos de CI novos alem da bateria padrao do PR, sem recurso pago (`R-CUSTO`). Rollback: reverter o PR de promocao ou reimplantar a release anterior (0.50.3) pela `main`; nenhuma migracao nem estado fora do repositorio. O hook novo tem valvula e falha aberta, entao um defeito nele nao prende agentes.
